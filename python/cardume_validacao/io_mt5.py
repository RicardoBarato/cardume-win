"""Leitura dos arquivos gravados pelos EAs do Cardume.

Ficam em <pasta de dados>\\MQL5\\Files\\Cardume\\ (no tester, na pasta do
agente: Tester\\Agent-*\\MQL5\\Files\\Cardume\\), separados por ';',
codificacao ANSI (cp1252).

- otimizacao_<SIMB>_<data>_passes.csv  passe;lucro_liquido;parametros
- otimizacao_<SIMB>_<data>_diario.csv  passe;dia;resultado
- negocios_<SIMB>_<MAGIC>_<modo>.csv   diario de negocios do EA Cardume
- dados/<SIMB>/ticks_AAAAMMDD.csv      time_msc;bid;ask;last;volume;flags (Coletor)
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

TICK_FLAG_BID, TICK_FLAG_ASK, TICK_FLAG_LAST, TICK_FLAG_VOLUME = 2, 4, 8, 16
TICK_FLAG_BUY, TICK_FLAG_SELL = 32, 64

_LER = dict(sep=";", encoding="cp1252")


def ler_otimizacao(arquivo_diario: str | Path, arquivo_passes: str | Path | None = None):
    """Matriz T x N (dias x passes) de resultado diario em R$, dias sem negocio = 0.

    Retorna (matriz DataFrame, passes DataFrame ou None).
    """
    d = pd.read_csv(arquivo_diario, **_LER)
    d["dia"] = pd.to_datetime(d["dia"], format="%Y.%m.%d")
    matriz = d.pivot_table(index="dia", columns="passe", values="resultado", aggfunc="sum").fillna(0.0).sort_index()
    passes = pd.read_csv(arquivo_passes, **_LER) if arquivo_passes else None
    if passes is not None:
        # passes sem nenhum negocio nao aparecem no diario: entram como coluna de zeros
        faltando = sorted(set(passes["passe"]) - set(matriz.columns))
        for p in faltando:
            matriz[p] = 0.0
        matriz = matriz.reindex(sorted(matriz.columns), axis=1)
    return matriz, passes


def ler_diario_negocios(arquivo: str | Path) -> pd.DataFrame:
    df = pd.read_csv(arquivo, **_LER)
    df["tempo"] = pd.to_datetime(df["tempo"], format="%Y.%m.%d %H:%M:%S")
    df["liquido"] = df["resultado"] + df["comissao"] + df["swap"] + df["taxa"]
    return df


def negocios_fechados(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa o diario por posicao: direcao, preco medio de entrada/saida, contratos, resultado.

    Considera entradas IN e saidas OUT/OUT_BY. Posicoes invertidas com um unico
    negocio (INOUT) nao sao usadas pelo Cardume (ele zera e depois entra).
    """
    linhas = []
    for pos, g in df.groupby("posicao", sort=False):
        ent = g[g["entrada"] == "IN"]
        sai = g[g["entrada"].isin(["OUT", "OUT_BY"])]
        if ent.empty or sai.empty:
            continue
        direcao = 1 if ent["tipo"].iloc[0] == "BUY" else -1
        vol_e, vol_s = ent["volume"].sum(), sai["volume"].sum()
        linhas.append({
            "posicao": pos,
            "abertura": ent["tempo"].iloc[0],
            "fechamento": sai["tempo"].iloc[-1],
            "direcao": direcao,
            "contratos": vol_e,
            "preco_entrada": float((ent["preco"] * ent["volume"]).sum() / vol_e),
            "preco_saida": float((sai["preco"] * sai["volume"]).sum() / vol_s),
            "resultado_liquido": float(g["liquido"].sum()),
        })
    out = pd.DataFrame(linhas)
    if not out.empty:
        out["variacao_pontos"] = out["preco_saida"] - out["preco_entrada"]
    return out


def ler_ticks(arquivo: str | Path) -> pd.DataFrame:
    """Le ticks do Coletor e classifica o agressor com as MESMAS regras do
    TickClassifier.mqh: compra, venda, indefinido, sem_lado, nao_negocio."""
    t = pd.read_csv(arquivo, **_LER)
    t["tempo"] = pd.to_datetime(t["time_msc"], unit="ms")
    f = t["flags"].astype(int)
    compra = (f & TICK_FLAG_BUY) != 0
    venda = (f & TICK_FLAG_SELL) != 0
    negocio = ((f & (TICK_FLAG_LAST | TICK_FLAG_VOLUME)) != 0) | ((f == 0) & (t["last"] > 0) & (t["volume"] > 0))
    t["agressor"] = np.select(
        [compra & venda, compra, venda, negocio],
        ["indefinido", "compra", "venda", "sem_lado"],
        default="nao_negocio",
    )
    return t


# Linhas do log do agente do testador (Tester/Agent-*/logs/AAAAMMDD.log, UTF-16)
# que avisam que o "ticks reais" nao foi usado naquele dia.
_AVISOS_TICKS = {
    "no real ticks within a day": "sem ticks reais",
    "all the real ticks discarded within a day": "ticks reais descartados",
}


def dias_sem_ticks_reais(arquivo_log: str | Path) -> dict[str, str]:
    """Dias em que o testador NAO usou ticks reais e gerou ticks sinteticos.

    Resultado de backtest nesses dias nao vale: com ticks gerados o testador pode
    executar stop/alvo em precos que nunca existiram. Retorna {"AAAA.MM.DD": motivo}
    da ultima rodada registrada no log.
    """
    texto = Path(arquivo_log).read_bytes()
    try:
        linhas = texto.decode("utf-16").splitlines()
    except UnicodeError:
        linhas = texto.decode("cp1252", errors="replace").splitlines()
    # So a ultima rodada: a partir da ultima linha "...generating" (uma por teste).
    rodadas = [i for i, l in enumerate(linhas) if "generating" in l and "blocks set" not in l]
    inicio = max(rodadas, default=0)
    dias: dict[str, str] = {}
    if linhas and "generating" in linhas[inicio] and "based on real ticks" not in linhas[inicio]:
        return {"todos": "o ultimo teste nao usou o modelo de ticks reais"}
    # "real ticks begin from AAAA.MM.DD": antes disso o testador gerou os ticks a
    # partir das barras de 1 minuto, sem aviso por dia.
    inicio_teste = comeco_reais = None
    for l in linhas[inicio:]:
        m = re.search(r"testing of .* from (\d{4}\.\d{2}\.\d{2})", l)
        if m:
            inicio_teste = m.group(1)
        m = re.search(r"real ticks begin from (\d{4}\.\d{2}\.\d{2})", l)
        if m:
            comeco_reais = m.group(1)
    if inicio_teste and comeco_reais and comeco_reais > inicio_teste:
        for d in pd.bdate_range(inicio_teste.replace(".", "-"), comeco_reais.replace(".", "-"), inclusive="left"):
            dias[d.strftime("%Y.%m.%d")] = "antes do inicio dos ticks reais (gerados das barras)"
    for l in linhas[inicio:]:
        for chave, motivo in _AVISOS_TICKS.items():
            if chave in l:
                for parte in l.split():
                    if len(parte) == 10 and parte[4] == "." and parte[7] == ".":
                        dias[parte] = motivo
                        break
    return dias
