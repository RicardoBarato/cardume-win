"""Motor comum do estudo em lote (docs/pesquisa/2026-12-preregistro-lote.md).

Cada estrategia e uma funcao `f(dia: Dia) -> list[dict]` registrada com @estrategia.
O motor monta os pregoes validos, oferece precos, VWAP, barras de 5 min e a simulacao
de saida (stop, alvo, horario limite, leilao de fechamento), e avalia todas com as
mesmas metricas e o mesmo criterio.

Convencoes (iguais as dos estudos anteriores):
- P(h) = fechamento da ultima barra de 1 min que comeca antes de h (ate 10 min antes).
- A ultima barra do dia inclui o leilao de fechamento: sair "no fim do dia" e sair
  no leilao, pelo preco P(T_fim). Stops e alvos so valem no pregao continuo.
- Stop e alvo checados minuto a minuto; se os dois cabem na mesma barra, conta o stop.
- Entrada por rompimento de nivel (ordem stop): preco = nivel, ou a abertura da barra
  se ela ja abriu alem do nivel; na barra da entrada so o stop e checado.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import pandas as pd
from scipy import stats

from . import benchmark, metricas
from .fluxo import holm
from .momentum import INICIO_MAX, _dias_de_rolagem, fim_sessao

UM_MIN = pd.Timedelta(minutes=1)


@dataclass(frozen=True)
class Mercado:
    nome: str
    tick: float
    valor_ponto: float          # R$ por ponto, 1 contrato
    custo_pts: float            # ida e volta: taxas + 1 tick de escorregamento por lado
    fim_sessao: Callable = fim_sessao
    rolagem: Callable = _dias_de_rolagem


WIN = Mercado("WIN", tick=5.0, valor_ponto=0.20, custo_pts=12.5)


def fim_sessao_wdo(dia: pd.Timestamp, tempos: pd.Series) -> pd.Timestamp:
    """WDO: ultima barra 18:29 (fim 18:30) ou 17:59 (fim 18:00, horario de verao americano ate 2023)."""
    hm = tempos - dia
    if ((hm >= pd.Timedelta(hours=18)) & (hm < pd.Timedelta(hours=18, minutes=30))).any():
        return dia + pd.Timedelta(hours=18, minutes=30)
    if ((hm >= pd.Timedelta(hours=17, minutes=30)) & (hm < pd.Timedelta(hours=18))).any():
        return dia + pd.Timedelta(hours=18)
    return pd.NaT


def rolagem_wdo(dias: list[pd.Timestamp]) -> set:
    """WDO vence no primeiro dia util do mes: exclui o primeiro pregao de cada mes e o seguinte."""
    idx = pd.DatetimeIndex(sorted(dias))
    fora = set()
    for _, g in pd.Series(idx, index=idx).groupby(idx.to_period("M")):
        fora.add(g.iloc[0])
        k = idx.get_loc(g.iloc[0])
        if k + 1 < len(idx):
            fora.add(idx[k + 1])
    return fora


# tick 0,5 pt = R$ 5 -> R$ 10 por ponto; custo 2,5 ticks = 1,25 pt por ida e volta
WDO = Mercado("WDO", tick=0.5, valor_ponto=10.0, custo_pts=1.25, fim_sessao=fim_sessao_wdo, rolagem=rolagem_wdo)
MERCADOS = {"WIN": WIN, "WDO": WDO}

ESTRATEGIAS: dict[str, Callable] = {}


def estrategia(nome: str):
    def reg(f):
        ESTRATEGIAS[nome] = f
        return f
    return reg


@dataclass
class Dia:
    dia: pd.Timestamp
    t_fim: pd.Timestamp
    barras: pd.DataFrame            # 1 min do dia ate o leilao (inclusive), colunas t/open/high/low/close/volume
    fech_ant: float                 # P(T_fim) do pregao anterior (preco do leilao)
    max_ant: float
    min_ant: float
    amp20: float                    # amplitude media dos 20 pregoes anteriores (sem rolagem)
    mercado: Mercado = WIN
    _t: np.ndarray = field(init=False, repr=False)

    def __post_init__(self):
        self._t = self.barras["t"].to_numpy()

    # --- precos -------------------------------------------------------------------
    @property
    def abertura(self) -> float:
        return float(self.barras["open"].iloc[0])

    def h(self, hhmm: str) -> pd.Timestamp:
        return self.dia + pd.Timedelta(hours=int(hhmm[:2]), minutes=int(hhmm[3:]))

    def _i_antes(self, h: pd.Timestamp) -> int:
        i = int(np.searchsorted(self._t, h.to_datetime64(), side="left")) - 1
        if i < 0 or self._t[i] < (h - pd.Timedelta(minutes=10)).to_datetime64():
            return -1
        return i

    def preco(self, h: pd.Timestamp) -> float:
        i = self._i_antes(h)
        return np.nan if i < 0 else float(self.barras["close"].iloc[i])

    @property
    def p_fim(self) -> float:
        return self.preco(self.t_fim)

    def vwap(self, h: pd.Timestamp) -> float:
        i = self._i_antes(h)
        if i < 0:
            return np.nan
        b = self.barras.iloc[: i + 1]
        tip = (b["high"] + b["low"] + b["close"]) / 3.0
        v = b["volume"].to_numpy(float)
        return float((tip * v).sum() / v.sum()) if v.sum() > 0 else np.nan

    def entre(self, de: pd.Timestamp, ate: pd.Timestamp) -> pd.DataFrame:
        """Barras de 1 min que comecam em [de, ate)."""
        return self.barras[(self.barras["t"] >= de) & (self.barras["t"] < ate)]

    def maxima(self, de, ate) -> float:
        return float(self.entre(de, ate)["high"].max())

    def minima(self, de, ate) -> float:
        return float(self.entre(de, ate)["low"].min())

    def m5(self) -> pd.DataFrame:
        """Barras de 5 min do pregao continuo (sem a barra do leilao). Indice = inicio da barra."""
        b = self.entre(self.dia, self.t_fim - UM_MIN).set_index("t")
        return b.resample("5min").agg({"open": "first", "high": "max", "low": "min", "close": "last",
                                       "volume": "sum"}).dropna()

    # --- execucao -----------------------------------------------------------------
    def entrada_stop(self, nivel: float, lado: int, de: pd.Timestamp, ate: pd.Timestamp):
        """Primeiro toque no nivel (lado +1: maxima >= nivel; -1: minima <= nivel) em barras que
        comecam em [de, ate). Devolve (inicio da barra, preco) ou None."""
        b = self.entre(de, min(ate, self.t_fim - UM_MIN))
        if b.empty:
            return None
        bate = (b["high"].to_numpy() >= nivel) if lado > 0 else (b["low"].to_numpy() <= nivel)
        if not bate.any():
            return None
        i = int(np.argmax(bate))
        ab = float(b["open"].iloc[i])
        preco = max(nivel, ab) if lado > 0 else min(nivel, ab)
        return b["t"].iloc[i], preco

    def sair(self, direcao: int, t_barra: pd.Timestamp, entrada: float, stop: float | None = None,
             alvo: float | None = None, limite: pd.Timestamp | None = None, entrada_na_barra: bool = False):
        """Saida de uma posicao aberta. Varre barras que comecam em [t_barra, fim):
        fim = limite (sai a P(limite)) ou o leilao (sai a P(T_fim)).
        entrada_na_barra: a entrada aconteceu dentro de t_barra (ordem stop) -> nessa barra
        so o stop e checado. Devolve dict com h_sai, sai, motivo, saida_leilao."""
        fim = self.t_fim - UM_MIN if limite is None or limite >= self.t_fim else limite
        b = self.entre(t_barra, fim)
        for k, r in enumerate(b.itertuples(index=False)):
            if stop is not None:
                if (direcao > 0 and r.low <= stop) or (direcao < 0 and r.high >= stop):
                    px = min(stop, r.open) if direcao > 0 else max(stop, r.open)
                    if k == 0 and entrada_na_barra:
                        px = stop
                    return {"h_sai": r.t + UM_MIN, "sai": px, "motivo": "stop", "saida_leilao": False}
            if alvo is not None and not (k == 0 and entrada_na_barra):
                if (direcao > 0 and r.high >= alvo) or (direcao < 0 and r.low <= alvo):
                    px = max(alvo, r.open) if direcao > 0 else min(alvo, r.open)
                    return {"h_sai": r.t + UM_MIN, "sai": px, "motivo": "alvo", "saida_leilao": False}
        if limite is not None and limite < self.t_fim:
            return {"h_sai": limite, "sai": self.preco(limite), "motivo": "horario", "saida_leilao": False}
        return {"h_sai": self.t_fim, "sai": self.p_fim, "motivo": "fim do dia", "saida_leilao": True}

    def operacao(self, direcao: int, h_ent: pd.Timestamp, ent: float, saida: dict) -> dict:
        return {"dia": self.dia, "dir": int(direcao), "h_ent": h_ent, "ent": float(ent), **saida}


# --- montagem dos pregoes -------------------------------------------------------------

def preparar(barras: pd.DataFrame, mercado: Mercado = WIN) -> tuple[list[Dia], list[str]]:
    """Pregoes validos (mesmas exclusoes dos estudos anteriores) com o contexto de cada um."""
    if "volume" not in barras:
        vol = barras.get("real_volume", pd.Series(0, index=barras.index)).astype(float)
        if "tick_volume" in barras:
            vol = vol.where(vol > 0, barras["tick_volume"].astype(float))
        barras = barras.assign(volume=vol)
    grupos = list(barras.groupby(barras["t"].dt.normalize()))
    todos = [g[0] for g in grupos]
    rolagem = mercado.rolagem(todos)
    resumo = []
    for dia, g in grupos:
        t_fim = mercado.fim_sessao(dia, g["t"])
        g = g[g["t"] < t_fim] if pd.notna(t_fim) else g
        resumo.append({"dia": dia, "t_fim": t_fim, "g": g, "h": g["high"].max(), "l": g["low"].min(),
                       "inicio_ok": len(g) > 0 and (g["t"].iloc[0] - dia) <= INICIO_MAX})
    amp = pd.Series([r["h"] - r["l"] for r in resumo], index=todos)
    amp_ok = amp[~amp.index.isin(rolagem)]
    amp20 = amp_ok.rolling(20).mean().shift(1).reindex(amp.index).ffill()

    dias, excluidos, ant = [], [], None
    for r in resumo:
        motivo = ""
        if r["dia"] in rolagem:
            motivo = "vencimento ou rolagem"
        elif pd.isna(r["t_fim"]):
            motivo = "sem fim de sessao reconhecivel"
        elif not r["inicio_ok"]:
            motivo = "pregao comeca depois das 09:10"
        elif ant is None or not np.isfinite(amp20.get(r["dia"], np.nan)):
            motivo = "sem historico (pregao anterior ou 20 pregoes de amplitude)"
        if not motivo:
            d = Dia(r["dia"], r["t_fim"], r["g"].reset_index(drop=True)[["t", "open", "high", "low", "close", "volume"]],
                    ant["fech"], ant["h"], ant["l"], float(amp20[r["dia"]]), mercado)
            if not np.isfinite(d.p_fim) or not np.isfinite(d.fech_ant):
                motivo = "falta barra perto de um horario usado"
            else:
                dias.append(d)
        if motivo:
            excluidos.append(f"{r['dia']:%Y%m%d}: {motivo}")
        if pd.notna(r["t_fim"]) and len(r["g"]):
            t = r["g"]["t"].to_numpy()
            i = int(np.searchsorted(t, r["t_fim"].to_datetime64(), side="left")) - 1
            ant = {"fech": float(r["g"]["close"].iloc[i]) if i >= 0 else np.nan, "h": r["h"], "l": r["l"]}
    return dias, excluidos


# --- avaliacao -------------------------------------------------------------------------

def rodar(dias: list[Dia], nomes: list[str] | None = None) -> dict[str, pd.DataFrame]:
    out = {}
    for nome in nomes or list(ESTRATEGIAS):
        linhas = []
        for d in dias:
            linhas.extend(ESTRATEGIAS[nome](d) or [])
        out[nome] = pd.DataFrame(linhas, columns=["dia", "dir", "h_ent", "ent", "h_sai", "sai", "motivo", "saida_leilao"])
    return out


def _metricas(liq: np.ndarray) -> dict:
    g, p = liq[liq > 0], liq[liq < 0]
    curva = np.cumsum(liq)
    seq = max((sum(1 for _ in grp) for perde, grp in itertools.groupby(liq < 0) if perde), default=0)
    return {
        "acerto": float(g.size / liq.size) if liq.size else np.nan,
        "ganho_medio": float(g.mean()) if g.size else np.nan,
        "perda_media": float(p.mean()) if p.size else np.nan,
        "payoff": float(g.mean() / -p.mean()) if g.size and p.size else np.nan,
        "fator_lucro": float(g.sum() / -p.sum()) if p.size else np.nan,
        "max_rebaixamento_pts": float((curva - np.maximum.accumulate(np.maximum(curva, 0))).min()) if liq.size else 0.0,
        "maior_seq_perdas": int(seq),
    }


def avaliar(ops: dict[str, pd.DataFrame], dias: list[Dia], mercado: Mercado, n_testes: int,
            dias_proprios: dict[str, list] | None = None) -> pd.DataFrame:
    """dias_proprios: pregoes validos de estrategias que nao usam o motor (E12 usa os da NAV)."""
    linhas = []
    for nome, o in ops.items():
        datas = pd.DatetimeIndex((dias_proprios or {}).get(nome) or [d.dia for d in dias])
        anos = np.where(datas.year < 2022, 2022, datas.year)
        o = o.copy()
        o["bruto"] = o["dir"] * (o["sai"] - o["ent"])
        o["liq"] = o["bruto"] - mercado.custo_pts
        por_dia = o.groupby("dia")["liq"].sum().reindex(datas, fill_value=0.0).to_numpy()
        if len(o) >= 2 and np.std(por_dia) > 0:
            t, p = stats.ttest_1samp(por_dia, 0.0, alternative="greater")
            p_alea = benchmark.benchmark_direcao_aleatoria(o["dir"], o["sai"] - o["ent"], valor_ponto=1.0).p_valor
            dsr = metricas.dsr(por_dia, n_testes, 1.0 / (len(datas) - 1))
        else:
            t, p, p_alea, dsr = np.nan, 1.0, 1.0, 0.0
        por_ano = pd.Series(por_dia).groupby(anos).sum()
        linhas.append({
            "estrategia": nome, "pregoes": len(datas), "n_ops": len(o),
            "bruto_op": float(o["bruto"].mean()) if len(o) else np.nan,
            "liquido_op": float(o["liq"].mean()) if len(o) else np.nan,
            "liquido_pregao": float(por_dia.mean()), "t": float(t), "p": float(p), "p_vs_aleatorio": float(p_alea),
            **_metricas(o["liq"].to_numpy()),
            "total_reais": float(o["liq"].sum() * mercado.valor_ponto),
            "anos_positivos": int((por_ano > 0).sum()), "n_anos": int(por_ano.size),
            **{f"liq_{a}": float(x) for a, x in por_ano.items()},
            "sharpe_anual": metricas.sharpe_anualizado(por_dia), "dsr": float(dsr),
            "stops": int((o["motivo"] == "stop").sum()), "alvos": int((o["motivo"] == "alvo").sum()),
        })
    res = pd.DataFrame(linhas)
    res["p_holm"] = res["estrategia"].map(holm(dict(zip(res["estrategia"], res["p"]))))
    return res
