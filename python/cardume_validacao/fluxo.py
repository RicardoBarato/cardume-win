"""Estudo de fluxo do tape (Fase 2).

Implementa o pre-registro docs/pesquisa/2026-12-preregistro-fluxo.md: barras de
5 minutos com volume agressor, as medidas F1-F4, o controle C1, os alvos e os
quatro testes. Nada aqui escolhe parametros olhando o resultado: tudo que e
numero vem do pre-registro.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

from .io_mt5 import TICK_FLAG_BUY, TICK_FLAG_LAST, TICK_FLAG_SELL, TICK_FLAG_VOLUME

BARRA = "5min"
INICIO, FIM = "09:00", "18:25"
HORIZONTES = (1, 3, 6)            # barras de 5 min: 5, 15 e 30 minutos
MEDIDAS = ("F1", "F2", "F3", "F4")
PERCENTIL_GRANDE = 99
DIAS_PERCENTIL = 5
CUSTO_PONTOS = 12.5               # ida e volta: taxas B3 + 1 tick de escorregamento por lado
EXTREMO = 0.20                    # regra do teste 4: 20% extremos
MIN_FRACAO_COM_LADO = 0.50


# --------------------------------------------------------------------------- dados

def negocios_do_dia(arquivo: str | Path) -> pd.DataFrame:
    """Le um ticks_AAAAMMDD.csv e devolve so os negocios do pregao regular.

    Colunas: tempo, preco, volume, lado (+1 compra, -1 venda, 0 indefinido).
    """
    t = pd.read_csv(arquivo, sep=";", usecols=["time_msc", "last", "volume", "flags"],
                    dtype={"time_msc": "int64", "last": "float64", "volume": "float64", "flags": "int64"})
    f = t["flags"].to_numpy()
    negocio = (f & (TICK_FLAG_LAST | TICK_FLAG_VOLUME)) != 0
    t = t[negocio & (t["last"].to_numpy() > 0) & (t["volume"].to_numpy() > 0)]
    f = t["flags"].to_numpy()
    compra, venda = (f & TICK_FLAG_BUY) != 0, (f & TICK_FLAG_SELL) != 0
    lado = np.where(compra & ~venda, 1, np.where(venda & ~compra, -1, 0)).astype(np.int8)
    out = pd.DataFrame({"tempo": pd.to_datetime(t["time_msc"].to_numpy(), unit="ms"),
                        "preco": t["last"].to_numpy(), "volume": t["volume"].to_numpy(), "lado": lado})
    hora = out["tempo"].dt.strftime("%H:%M")
    return out[(hora >= INICIO) & (hora < FIM)].reset_index(drop=True)


def regra_do_tick(preco: np.ndarray) -> np.ndarray:
    """Lado inferido pela regra do tick: +1 se o preco subiu desde o ultimo preco
    diferente, -1 se caiu, 0 antes da primeira mudanca. Para series sem o agressor
    (WIN$/WIN@). No WINZ26 de 12/2026 acertou ~79% dos negocios e o delta de 5 min
    teve correlacao 0,95 com o real (docs/pesquisa/2026-12-preregistro-fluxo.md)."""
    d = np.sign(np.diff(np.asarray(preco, float), prepend=preco[0]))
    return pd.Series(d).replace(0, np.nan).ffill().fillna(0).to_numpy().astype(np.int8)


def vencimentos_win(ano: int) -> list[pd.Timestamp]:
    """Vencimentos do WIN: quarta-feira mais proxima do dia 15 dos meses pares."""
    out = []
    for mes in range(2, 13, 2):
        dia15 = pd.Timestamp(ano, mes, 15)
        quartas = [dia15 + pd.Timedelta(days=k) for k in range(-3, 4) if (dia15 + pd.Timedelta(days=k)).weekday() == 2]
        out.append(quartas[0])
    return out


def barras(neg: pd.DataFrame, limiar_grande: float, lado: np.ndarray | None = None) -> pd.DataFrame:
    """Barras de 5 min: fechamento e volumes por lado (lado pode vir embaralhado, placebo)."""
    lado = neg["lado"].to_numpy() if lado is None else lado
    vol = neg["volume"].to_numpy()
    grande = vol >= limiar_grande
    b = neg["tempo"].dt.floor(BARRA)
    df = pd.DataFrame({
        "barra": b,
        "preco": neg["preco"].to_numpy(),
        "compra": np.where(lado > 0, vol, 0.0),
        "venda": np.where(lado < 0, vol, 0.0),
        "g_compra": np.where((lado > 0) & grande, vol, 0.0),
        "g_venda": np.where((lado < 0) & grande, vol, 0.0),
        "volume": vol,
    })
    g = df.groupby("barra", sort=True)
    out = g[["compra", "venda", "g_compra", "g_venda", "volume"]].sum()
    out["fechamento"] = g["preco"].last()
    return out


def _razao(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(b > 0, a / b, np.nan)


def medidas(bar: pd.DataFrame) -> pd.DataFrame:
    """F1-F4, controle C1 e alvos de um pregao (pre-registro)."""
    c, v = bar["compra"].to_numpy(), bar["venda"].to_numpy()
    out = pd.DataFrame(index=bar.index)
    out["F1"] = _razao(c - v, c + v)
    c3 = pd.Series(c).rolling(3, min_periods=3).sum().to_numpy()
    v3 = pd.Series(v).rolling(3, min_periods=3).sum().to_numpy()
    out["F2"] = _razao(c3 - v3, c3 + v3)
    out["F3"] = _razao(np.cumsum(c - v), np.cumsum(bar["volume"].to_numpy()))
    gc, gv = bar["g_compra"].to_numpy(), bar["g_venda"].to_numpy()
    out["F4"] = _razao(gc - gv, gc + gv)
    p = bar["fechamento"].to_numpy()
    out["C1"] = np.r_[np.nan, np.diff(p)]
    for h in HORIZONTES:
        alvo = np.full(len(p), np.nan)
        alvo[:-h] = p[h:] - p[:-h]
        out[f"R{h}"] = alvo
    return out


# --------------------------------------------------------------------------- testes

def _spearman(x, y) -> float:
    """Spearman com as regras do estudo: >= 20 pares validos e mais de 2 valores de x."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 20 or np.unique(x[ok]).size <= 2:
        return np.nan
    rx, ry = stats.rankdata(x[ok]), stats.rankdata(y[ok])
    if rx.std() == 0 or ry.std() == 0:
        return np.nan
    return float(np.corrcoef(rx, ry)[0, 1])


def _corr_por_dia(tab: pd.DataFrame, x: str, y: str) -> np.ndarray:
    r = np.array([_spearman(g[x], g[y]) for _, g in tab.groupby("dia")])
    return r[np.isfinite(r)]


def teste_correlacao(tab: pd.DataFrame, x: str, y: str) -> tuple[float, float, int]:
    """Media das correlacoes diarias, p bilateral (t sobre os dias), n dias."""
    r = _corr_por_dia(tab, x, y)
    if len(r) < 3:
        return np.nan, np.nan, len(r)
    t = stats.ttest_1samp(r, 0.0)
    return float(r.mean()), float(t.pvalue), len(r)


def holm(pvalores: dict) -> dict:
    """Ajuste de Holm; devolve p ajustado por chave."""
    chaves = sorted(pvalores, key=lambda k: pvalores[k])
    m, ajust, acum = len(chaves), {}, 0.0
    for i, k in enumerate(chaves):
        acum = max(acum, min(1.0, (m - i) * pvalores[k]))
        ajust[k] = acum
    return ajust


def regressao_cluster(tab: pd.DataFrame, x: str, y: str) -> tuple[float, float]:
    """y = a + b*x + c*C1 com erro padrao agrupado por dia. Devolve (b, p)."""
    d = tab[[x, "C1", y, "dia"]].dropna()
    X = np.column_stack([np.ones(len(d)), d[x].to_numpy(), d["C1"].to_numpy()])
    Y = d[y].to_numpy()
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ X.T @ Y
    e = Y - X @ beta
    meio = np.zeros((3, 3))
    for _, idx in d.groupby("dia").indices.items():
        s = X[idx].T @ e[idx]
        meio += np.outer(s, s)
    g = d["dia"].nunique()
    cov = XtX_inv @ meio @ XtX_inv * g / (g - 1)
    se = np.sqrt(cov[1, 1])
    p = 2 * stats.t.sf(abs(beta[1] / se), df=g - 1)
    return float(beta[1]), float(p)


def regra_extremos(tab: pd.DataFrame, x: str, y: str, dias_treino) -> dict:
    """Teste 4: limiares dos 20% extremos na primeira metade; resultado por metade."""
    treino = tab[tab["dia"].isin(dias_treino)][x].dropna()
    lo, hi = treino.quantile(EXTREMO), treino.quantile(1 - EXTREMO)
    d = tab[[x, y, "dia"]].dropna()
    direcao = np.where(d[x] >= hi, 1, np.where(d[x] <= lo, -1, 0))
    d = d[direcao != 0].assign(bruto=d[y][direcao != 0] * direcao[direcao != 0])
    res = {}
    for nome, sel in (("1a metade", d["dia"].isin(dias_treino)), ("2a metade", ~d["dia"].isin(dias_treino))):
        s = d.loc[sel, "bruto"]
        res[nome] = {"n": int(len(s)), "bruto": float(s.mean()) if len(s) else np.nan,
                     "liquido": float(s.mean() - CUSTO_PONTOS) if len(s) else np.nan}
    return res


@dataclass
class DiaPreparado:
    dia: str
    arquivo: Path
    limiar: float
    inferir_lado: bool
    tab: pd.DataFrame = field(default=None)


def _ler(arquivo: Path, inferir_lado: bool) -> pd.DataFrame:
    neg = negocios_do_dia(arquivo)
    if inferir_lado and len(neg):
        neg["lado"] = regra_do_tick(neg["preco"].to_numpy())
    return neg


def _mapa(func, itens: list, processos: int | None):
    """map em paralelo (um pregao por tarefa). processos=1 roda no proprio processo."""
    if processos == 1 or len(itens) < 2:
        return [func(i) for i in itens]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=processos) as ex:
        return list(ex.map(func, itens, chunksize=1))


def _processos_padrao() -> int:
    import os
    return max(1, min(32, (os.cpu_count() or 2) - 2))


def _resumo_dia(args):
    arquivo, inferir_lado = args
    neg = _ler(arquivo, inferir_lado)
    vol = neg["volume"].to_numpy().astype(np.int64)
    hist = np.bincount(vol) if len(vol) else np.zeros(1, np.int64)
    frac = float((neg["lado"] != 0).mean()) if len(neg) else 0.0
    return len(neg), frac, hist


def _percentil_hist(hist: np.ndarray, q: float) -> float:
    """np.percentile (interpolacao linear) de dados inteiros dados como histograma."""
    acum = np.cumsum(hist)
    n = int(acum[-1])
    pos = q / 100.0 * (n - 1)
    lo, hi = int(np.floor(pos)), int(np.ceil(pos))
    v_lo = int(np.searchsorted(acum, lo + 1))
    v_hi = int(np.searchsorted(acum, hi + 1))
    return float(v_lo + (v_hi - v_lo) * (pos - lo))


def _medidas_dia(args):
    arquivo, inferir_lado, limiar, dia = args
    return medidas(barras(_ler(arquivo, inferir_lado), limiar)).assign(dia=dia)


def preparar(arquivos: list[Path], inicio: str = "00000000", fim: str = "99999999",
             min_negocios: int = 1000, inferir_lado: bool = False,
             excluir_rolagem: bool = False, processos: int | None = None) -> tuple[list[DiaPreparado], list[str]]:
    """Le os dias, aplica as exclusoes do pre-registro e calcula as medidas.

    Dias antes de `inicio` (AAAAMMDD) so servem para o percentil de lote grande
    (5 pregoes anteriores, sem olhar o futuro). Dias com menos de `min_negocios`
    contam como "sem ticks reais". Os pregoes sao lidos em paralelo.
    """
    processos = processos or _processos_padrao()
    excluidos = []
    rolagem = set()
    if excluir_rolagem:
        for ano in range(2015, 2031):
            for v in vencimentos_win(ano):
                rolagem.add(v.strftime("%Y%m%d"))
                rolagem.add((v + pd.offsets.BDay(1)).strftime("%Y%m%d"))
    candidatos = []
    for arq in sorted(arquivos):
        dia = arq.stem.split("_")[-1]
        if dia > fim:
            continue
        if dia in rolagem:
            excluidos.append(f"{dia}: vencimento ou rolagem")
            continue
        candidatos.append((dia, arq))

    resumos = _mapa(_resumo_dia, [(arq, inferir_lado) for _, arq in candidatos], processos)
    historico, tarefas = [], []
    for (dia, arq), (n, frac, hist) in zip(candidatos, resumos):
        if n < min_negocios:
            excluidos.append(f"{dia}: sem ticks reais ({n} negocios)")
            continue
        if frac < MIN_FRACAO_COM_LADO:
            excluidos.append(f"{dia}: menos de {MIN_FRACAO_COM_LADO:.0%} dos negocios com lado")
            continue
        anteriores = historico[-DIAS_PERCENTIL:]
        historico.append(hist)
        if dia < inicio:
            continue
        if len(anteriores) < DIAS_PERCENTIL:
            excluidos.append(f"{dia}: menos de {DIAS_PERCENTIL} pregoes anteriores para o percentil")
            continue
        tam = max(len(h) for h in anteriores)
        soma = np.sum([np.pad(h, (0, tam - len(h))) for h in anteriores], axis=0)
        tarefas.append(DiaPreparado(dia, arq, _percentil_hist(soma, PERCENTIL_GRANDE), inferir_lado))

    tabs = _mapa(_medidas_dia, [(d.arquivo, d.inferir_lado, d.limiar, d.dia) for d in tarefas], processos)
    for d, t in zip(tarefas, tabs):
        d.tab = t
    return tarefas, excluidos


PARES = [(x, f"R{h}") for x in MEDIDAS for h in HORIZONTES]


def _placebo_dia(args):
    """n embaralhamentos do lado agressor num pregao; devolve matriz n x len(PARES)."""
    arquivo, inferir_lado, limiar, n, semente = args
    neg = _ler(arquivo, inferir_lado)
    base = barras(neg, limiar)
    codigos = np.searchsorted(base.index.values, neg["tempo"].dt.floor(BARRA).values)
    nb = len(base)
    vol = neg["volume"].to_numpy()
    grande = vol >= limiar
    lado0 = neg["lado"].to_numpy()
    rng = np.random.default_rng(semente)
    out = np.full((n, len(PARES)), np.nan)
    bar = base.copy()
    for i in range(n):
        lado = rng.permutation(lado0)
        c, v = lado > 0, lado < 0
        bar["compra"] = np.bincount(codigos, weights=vol * c, minlength=nb)
        bar["venda"] = np.bincount(codigos, weights=vol * v, minlength=nb)
        bar["g_compra"] = np.bincount(codigos, weights=vol * (c & grande), minlength=nb)
        bar["g_venda"] = np.bincount(codigos, weights=vol * (v & grande), minlength=nb)
        m = medidas(bar)
        for k, (x, y) in enumerate(PARES):
            out[i, k] = _spearman(m[x].to_numpy(), m[y].to_numpy())
    return out


def placebo(dias: list[DiaPreparado], n: int = 1000, semente: int = 7,
            processos: int | None = None) -> dict:
    """Teste 3: embaralha o lado agressor dentro de cada pregao e refaz o teste 1.

    A estatistica do teste 1 e a media das correlacoes diarias, entao cada pregao
    pode ser embaralhado em paralelo; a semente de cada pregao e semente + indice.
    """
    processos = processos or _processos_padrao()
    partes = _mapa(_placebo_dia, [(d.arquivo, d.inferir_lado, d.limiar, n, semente + i)
                                  for i, d in enumerate(dias)], processos)
    cubo = np.stack(partes)                      # dias x n x pares
    with np.errstate(all="ignore"):
        media = np.nanmean(cubo, axis=0)         # n x pares
    return {par: media[:, k] for k, par in enumerate(PARES)}


def estudo(dias: list[DiaPreparado], n_placebo: int = 1000, processos: int | None = None) -> pd.DataFrame:
    tab = pd.concat([d.tab for d in dias])
    nomes = [d.dia for d in dias]
    treino = nomes[: len(nomes) // 2]
    linhas, pval = [], {}
    for x in MEDIDAS:
        for h in HORIZONTES:
            y = f"R{h}"
            rho, p, nd = teste_correlacao(tab, x, y)
            rho1 = teste_correlacao(tab[tab["dia"].isin(treino)], x, y)[0]
            rho2 = teste_correlacao(tab[~tab["dia"].isin(treino)], x, y)[0]
            b, pb = regressao_cluster(tab, x, y)
            r4 = regra_extremos(tab, x, y, treino)
            pval[(x, y)] = p
            linhas.append({"medida": x, "alvo": y, "rho": rho, "p": p, "dias": nd,
                           "rho_1a": rho1, "rho_2a": rho2, "b": b, "p_b": pb,
                           "n_ops_2a": r4["2a metade"]["n"], "bruto_2a": r4["2a metade"]["bruto"],
                           "liquido_2a": r4["2a metade"]["liquido"], "liquido_1a": r4["1a metade"]["liquido"]})
    res = pd.DataFrame(linhas)
    aj = holm(pval)
    res["p_holm"] = [aj[(r.medida, r.alvo)] for r in res.itertuples()]
    if n_placebo:
        dist = placebo(dias, n_placebo, processos=processos)
        res["placebo_p95"] = [np.nanpercentile(np.abs(dist[(r.medida, r.alvo)]), 95) for r in res.itertuples()]
        res["fora_placebo"] = res["rho"].abs() > res["placebo_p95"]
    else:
        res["placebo_p95"], res["fora_placebo"] = np.nan, False
    res["passa"] = ((res["p_holm"] < 0.05) & (np.sign(res["b"]) == np.sign(res["rho"])) & (res["p_b"] < 0.05)
                    & res["fora_placebo"] & (np.sign(res["rho_1a"]) == np.sign(res["rho_2a"]))
                    & (res["liquido_2a"] > 0))
    return res
