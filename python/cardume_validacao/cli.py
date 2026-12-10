"""Linha de comando.

Exemplos:
    cardume-validacao otimizacao --diario otimizacao_WINZ26_..._diario.csv --passes otimizacao_..._passes.csv
    cardume-validacao negocios --arquivo negocios_WINZ26_26120900_tester.csv --limite-rebaixamento 600
    cardume-validacao custos --slippage 2
    cardume-validacao log-tester --arquivo Tester/Agent-127.0.0.1-3000/logs/20261209.log
    cardume-validacao minbtl --testes 200 --sharpe-alvo 1.0
"""

from __future__ import annotations

import argparse
import sys

import numpy as np

from . import benchmark, custos, io_mt5, metricas, montecarlo, pbo


def _cmd_otimizacao(a) -> int:
    matriz, passes = io_mt5.ler_otimizacao(a.diario, a.passes)
    t, n = matriz.shape
    print(f"Matriz: {t} dias x {n} variantes")
    d = metricas.dsr_de_matriz(matriz.values)
    passe = matriz.columns[d["melhor_coluna"]]
    print(f"Melhor variante: passe {passe} | Sharpe diario {d['sharpe_melhor']:.4f} "
          f"(anualizado {d['sharpe_melhor'] * np.sqrt(252):.2f})")
    print(f"Sharpe 'de sorte' esperado com {n} testes: {d['sharpe_sorte']:.4f} (diario)")
    print(f"PSR = {d['psr']:.3f} | DSR = {d['dsr']:.3f}  (DSR > 0.95 = evidencia apos descontar a selecao)")
    if passes is not None:
        linha = passes[passes["passe"] == passe]
        if not linha.empty:
            print("Parametros:", linha["parametros"].iloc[0])
    blocos = a.blocos
    while blocos > 2 and t < blocos * 20:
        blocos -= 2
    if n >= 2 and t >= blocos * 2:
        print()
        print(pbo.pbo_cscv(matriz.values, n_blocos=blocos).resumo())
    else:
        print("PBO: dados insuficientes (precisa de >= 2 variantes e dias suficientes).")
    return 0


def _cmd_log_tester(a) -> int:
    dias = io_mt5.dias_sem_ticks_reais(a.arquivo)
    if not dias:
        print("OK: todos os dias do teste usaram ticks reais.")
        return 0
    print(f"ATENCAO: {len(dias)} dia(s) sem ticks reais (o testador gerou ticks sinteticos):")
    for d, motivo in sorted(dias.items()):
        print(f"  {d}  {motivo}")
    print("Exclua esses dias da analise (cardume-validacao negocios --excluir-dias ...).")
    return 1


def _cmd_negocios(a) -> int:
    df = io_mt5.ler_diario_negocios(a.arquivo)
    if a.excluir_dias:
        excluir = {d.strip() for d in a.excluir_dias.split(",") if d.strip()}
        antes = df["posicao"].nunique()
        df = df[~df["posicao"].isin(df.loc[df["tempo"].dt.strftime("%Y.%m.%d").isin(excluir), "posicao"])]
        print(f"Excluidas {antes - df['posicao'].nunique()} posicoes de {len(excluir)} dia(s).")
    fech = io_mt5.negocios_fechados(df)
    if fech.empty:
        print("Nenhum negocio fechado no arquivo.")
        return 1
    r = fech["resultado_liquido"].values
    print(f"Negocios: {len(r)} | resultado R$ {r.sum():.2f} | media R$ {r.mean():.2f} | "
          f"acerto {np.mean(r > 0):.1%}")
    print()
    print(montecarlo.bootstrap_negocios(r, limite_rebaixamento=a.limite_rebaixamento).resumo())
    print()
    modelo = custos.ModeloCustosWIN(slippage_ticks_por_lado=a.slippage)
    b = benchmark.benchmark_direcao_aleatoria(fech["direcao"].values, fech["variacao_pontos"].values,
                                              fech["contratos"].values,
                                              custo_por_negocio=modelo.custo_por_contrato_ida_volta())
    print("Contra direcao aleatoria (com custos do modelo):")
    print(b.resumo())
    return 0


def _cmd_custos(a) -> int:
    m = custos.ModeloCustosWIN(taxa_b3_por_lado=a.taxa, corretagem_por_lado=a.corretagem,
                               slippage_ticks_por_lado=a.slippage)
    print(f"Custo ida e volta por contrato: R$ {m.custo_por_contrato_ida_volta():.2f} "
          f"= {m.custo_em_pontos():.1f} pontos")
    return 0


def _cmd_minbtl(a) -> int:
    anos = metricas.min_btl_anos(a.testes, a.sharpe_alvo)
    print(f"Testando {a.testes} variantes, o backtest precisa de pelo menos {anos:.2f} anos "
          f"para que um Sharpe anual {a.sharpe_alvo} nao seja explicavel por sorte.")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="cardume-validacao", description="Validacao estatistica do Cardume")
    sub = p.add_subparsers(dest="cmd", required=True)

    o = sub.add_parser("otimizacao", help="DSR e PBO de uma otimizacao exportada pelo EA")
    o.add_argument("--diario", required=True)
    o.add_argument("--passes")
    o.add_argument("--blocos", type=int, default=16)
    o.set_defaults(f=_cmd_otimizacao)

    n = sub.add_parser("negocios", help="Monte Carlo e benchmark aleatorio do diario de negocios")
    n.add_argument("--arquivo", required=True)
    n.add_argument("--limite-rebaixamento", type=float, default=None)
    n.add_argument("--slippage", type=float, default=1.0, help="ticks por lado")
    n.add_argument("--excluir-dias", default="", help="AAAA.MM.DD separados por virgula")
    n.set_defaults(f=_cmd_negocios)

    lt = sub.add_parser("log-tester", help="Dias em que o testador nao usou ticks reais")
    lt.add_argument("--arquivo", required=True, help="log do agente (Tester/Agent-*/logs/AAAAMMDD.log)")
    lt.set_defaults(f=_cmd_log_tester)

    c = sub.add_parser("custos", help="Custo por contrato no WIN")
    c.add_argument("--taxa", type=float, default=0.25, help="taxas B3 por lado (R$)")
    c.add_argument("--corretagem", type=float, default=0.0, help="por lado (R$)")
    c.add_argument("--slippage", type=float, default=1.0, help="ticks por lado")
    c.set_defaults(f=_cmd_custos)

    m = sub.add_parser("minbtl", help="Comprimento minimo de backtest")
    m.add_argument("--testes", type=int, required=True)
    m.add_argument("--sharpe-alvo", type=float, default=1.0)
    m.set_defaults(f=_cmd_minbtl)

    a = p.parse_args(argv)
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
