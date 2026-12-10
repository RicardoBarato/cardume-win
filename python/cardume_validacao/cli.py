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
import os
import sys

import numpy as np
import pandas as pd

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


def _cmd_fluxo(a) -> int:
    from pathlib import Path

    import pandas as pd

    from . import fluxo
    arquivos = sorted(Path(a.pasta).glob("ticks_*.csv"))
    dias, excluidos = fluxo.preparar(arquivos, a.inicio, a.fim, inferir_lado=a.regra_do_tick,
                                     excluir_rolagem=a.excluir_rolagem)
    if a.regra_do_tick:
        print("Lado agressor INFERIDO pela regra do tick (serie sem agressor).")
    print(f"Pregoes no estudo: {len(dias)} ({dias[0].dia} a {dias[-1].dia})" if dias else "Nenhum pregao valido.")
    for e in excluidos:
        print("  excluido", e)
    if len(dias) < 6:
        return 1
    res = fluxo.estudo(dias, n_placebo=a.placebo)
    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 30)
    print()
    print(res.round(4).to_string(index=False))
    if a.saida:
        res.to_csv(a.saida, sep=";", index=False)
        print()
        print("Tabela gravada em", a.saida)
    print()
    print("Passam para o holdout:", ", ".join(f"{r.medida}/{r.alvo}" for r in res[res.passa].itertuples()) or "nenhuma")
    return 0


def _cmd_momentum(a) -> int:
    from . import momentum
    tab, excluidos = momentum.tabela_diaria(momentum.ler_barras(a.arquivo))
    print(f"Pregoes no estudo: {len(tab)} ({tab['dia'].min():%Y%m%d} a {tab['dia'].max():%Y%m%d}); "
          f"excluidos: {len(excluidos)}")
    for e in excluidos:
        print("  excluido", e)
    ops = momentum.operacoes(tab)
    r = momentum.estudo(ops, custo=a.custo)
    pd = __import__("pandas")
    with pd.option_context("display.width", 250, "display.max_columns", 40):
        print()
        print("Regressoes (retorno da janela ~ sinal, HC1):")
        print(r["regressoes"].to_string(index=False))
        print()
        print(r["resultado"].round(4).to_string(index=False))
    print()
    print("DSR (dispersao observada):", {k: round(v, 4) if isinstance(v, float) else v for k, v in r["dsr"].items()})
    print(r["pbo"].resumo())
    if a.saida:
        r["resultado"].to_csv(a.saida, sep=";", index=False)
        r["matriz"].to_csv(a.saida.replace(".csv", "_diario.csv"), sep=";")
        print(f"Tabelas gravadas em {a.saida}")
    passa = r["resultado"].loc[r["resultado"]["passa"], "variante"].tolist()
    print()
    print("Candidata da Fase 1:", max(passa, key=lambda v: r["resultado"].set_index("variante").loc[v, "dsr"]) if passa else "nenhuma")
    return 0


def _cmd_noise(a) -> int:
    import pandas as pd
    from . import momentum, noise
    dias, excluidos = noise.preparar(momentum.ler_barras(a.arquivo))
    print(f"Pregoes no estudo: {len(dias)} ({dias[0]['dia']:%Y%m%d} a {dias[-1]['dia']:%Y%m%d}); excluidos: {len(excluidos)}")
    for e in excluidos:
        print("  excluido", e)
    r = noise.estudo(dias, custo=a.custo)
    with pd.option_context("display.width", 250, "display.max_columns", 60):
        print()
        print(r["resultado"].round(4).T.to_string())
    if a.saida:
        r["resultado"].to_csv(a.saida, sep=";", index=False)
        for v, o in r["operacoes"].items():
            o.to_csv(a.saida.replace(".csv", f"_operacoes_{v}.csv"), sep=";", index=False)
        print(f"Tabelas gravadas em {a.saida}")
    passa = r["resultado"].loc[r["resultado"]["passa"]]
    print()
    print("Candidata da Fase 1:", passa.sort_values("dsr").iloc[-1]["variante"] if len(passa) else "nenhuma")
    return 0


def _cmd_acompanhamento(a) -> int:
    import pandas as pd
    from . import acompanhamento as ac, momentum
    from pathlib import Path
    cache = Path(a.barras)
    if a.baixar:
        novas = ac.baixar_barras(a.simbolo, pd.Timestamp("2026-10-01"), a.terminal)
        novas["time"] = (novas["t"] - pd.Timestamp("1970-01-01")) // pd.Timedelta(seconds=1)
        novas.drop(columns="t").to_csv(cache, index=False)
        print(f"Barras de {a.simbolo} gravadas em {cache} ({len(novas)} barras, ate {novas['t'].max()})")
    barras = momentum.ler_barras(cache)
    barras = barras[barras["t"] >= pd.Timestamp("2026-10-01")]
    cot = ac.Cotacoes(a.ticks)
    print(f"Acompanhamento desde {ac.INICIO:%Y-%m-%d} | custo de referencia {ac.CUSTO} pts | 1 contrato")
    versoes = (("ROD_F", "pura", ac.operacoes_rod, ac.LIMIARES), ("ROD_F", "com stop", ac.rod_com_stop, ac.LIMIARES_STOP),
               ("NAV", "pura", ac.operacoes_nav, ac.LIMIARES), ("NAV", "com stop", ac.nav_com_stop, ac.LIMIARES_STOP))
    for nome, versao, func, limiares in versoes:
        ops, dias = func(barras)
        r = ac.resumo(nome, ops, dias, limiares=limiares)
        print()
        print(f"== {nome} ({versao}): {r['pregoes']} pregoes, {r['operacoes']} operacoes")
        if "stopado" in ops and len(ops):
            print(f"   stop medio {ops['stop'].mean():.0f} pts (R$ {ops['stop'].mean() * ac.VALOR_PONTO:.0f}); "
                  f"stopadas {int(ops['stopado'].sum())}")
            liq_op = ops["dir"] * (ops["sai"] - ops["ent"]) - ac.CUSTO
            for teto in ac.TETOS_REAIS:
                fez = ops["stop"] * ac.VALOR_PONTO <= teto
                print(f"   com teto de R$ {teto}: {int(fez.sum())} operacoes, liquido R$ {liq_op[fez].sum() * ac.VALOR_PONTO:+.2f}")
        if r["operacoes"]:
            print(f"   acerto {r['acerto']:.1%} | payoff {r['payoff']:.2f} | fator de lucro {r['fator_lucro']:.2f} | "
                  f"liquido/pregao {r['liquido_por_pregao']:+.1f} pts | total {r['total_pts']:+.0f} pts "
                  f"(R$ {r['total_reais']:+.2f}) | maior rebaixamento {r['max_rebaixamento']:.0f} pts | "
                  f"maior sequencia de perdas {r['maior_seq_perdas']}")
            extra = ac.custo_execucao(ops, cot)
            ok = extra.dropna()
            if len(ok):
                print(f"   execucao medida em {len(ok)} de {len(extra)} operacoes: {ok.mean():+.1f} pts por ida e volta "
                      f"(embutido no custo: {ac.ESCORREGAMENTO_EMBUTIDO:.0f})")
            else:
                print("   execucao: sem bid/ask do coletor para esses horarios")
            if a.saida:
                Path(a.saida).mkdir(parents=True, exist_ok=True)
                arq = f"acompanhamento_{nome}{'_stop' if versao != 'pura' else ''}.csv"
                ops.assign(extra_execucao=extra).to_csv(Path(a.saida) / arq, sep=";", index=False)
        for marco, (sit, md, lim) in r["marcos"].items():
            txt = f"media {md:+.1f} pts/pregao" if sit != "pendente" else f"faltam {marco - r['pregoes']} pregoes"
            print(f"   marco {marco}: {sit} ({txt}; limite {lim:+.1f})")
    return 0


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


def _cmd_lote(a) -> int:
    from . import estrategias, lote  # noqa: F401  (registra as estrategias)
    from .momentum import ler_barras

    mercado = lote.WIN
    barras = ler_barras(a.arquivo)
    if a.ate:
        barras = barras[barras["t"] < pd.Timestamp(a.ate)]
    dias, excl = lote.preparar(barras, mercado)
    nomes = a.estrategias.split(",") if a.estrategias else None
    print(f"{mercado.nome}: {len(dias)} pregoes validos ({dias[0].dia:%Y-%m-%d} a {dias[-1].dia:%Y-%m-%d}), "
          f"{len(excl)} excluidos; custo {mercado.custo_pts} pts por ida e volta")
    ops = lote.rodar(dias, [n for n in (nomes or list(lote.ESTRATEGIAS)) if n in lote.ESTRATEGIAS])
    proprios = {}
    if nomes is None or "NAV_SEM_ALMOCO" in nomes:
        from .estrategias.indicadores import nav_sem_almoco
        ops["NAV_SEM_ALMOCO"], proprios["NAV_SEM_ALMOCO"] = nav_sem_almoco(barras)
    res = lote.avaliar(ops, dias, mercado, a.n_testes, proprios)
    for r in res.itertuples():
        print(f"\n{r.estrategia}: {r.n_ops} operacoes; bruto {r.bruto_op:+.1f} liquido {r.liquido_op:+.1f} pts/op; "
              f"acerto {r.acerto:.1%} payoff {r.payoff:.2f} fator de lucro {r.fator_lucro:.2f}")
        print(f"   total R$ {r.total_reais:+,.0f}; rebaixamento R$ {r.max_rebaixamento_pts * mercado.valor_ponto:,.0f}; "
              f"maior sequencia de perdas {r.maior_seq_perdas}; stops {r.stops} alvos {r.alvos}")
        print(f"   p {r.p:.4f} (Holm {r.p_holm:.3f}); vs aleatorio {r.p_vs_aleatorio:.4f}; DSR {r.dsr:.2f}; "
              f"anos positivos {r.anos_positivos}/{r.n_anos}")
    if a.saida:
        os.makedirs(a.saida, exist_ok=True)
        res.to_csv(os.path.join(a.saida, f"lote_{mercado.nome}.csv"), index=False)
        for nome, o in ops.items():
            o.to_csv(os.path.join(a.saida, f"lote_{mercado.nome}_{nome}.csv"), index=False)
    return 0


def _cmd_gestao(a) -> int:
    from . import gestao, lote, noise
    from .momentum import ler_barras

    barras = ler_barras(a.arquivo)
    if a.ate:
        barras = barras[barras["t"] < pd.Timestamp(a.ate)]
    dias, excl = lote.preparar(barras, lote.WIN)
    print(f"WIN: {len(dias)} pregoes validos ({dias[0].dia:%Y-%m-%d} a {dias[-1].dia:%Y-%m-%d}), {len(excl)} excluidos")
    if a.parte in ("A", "AB"):
        diario = gestao.parte_a(dias)
        res = gestao.avaliar_a(diario)
        print("\nPARTE A - entradas aleatorias (R = distancia do stop; D = bruto real - placebo, em R)")
        for r in res.itertuples():
            print(f"{r.regra:18s} R~{r.r_pts_medio:5.0f} pts  bruto {r.bruto_r:+.4f}R placebo {r.placebo_r:+.4f}R "
                  f"D {r.D:+.4f}R p {r.p:.4f} (Holm {r.p_holm:.3f}) anos D+ {r.anos_D_pos}/{r.n_anos} "
                  f"custo {r.custo_r:.4f}R liquido {r.liq_r:+.4f}R ({r.liq_pts:+.1f} pts) acerto {r.acerto:.1%} "
                  f"payoff {r.payoff:.2f} FL {r.fator_lucro:.2f} passa {r.passa}")
        if a.saida:
            os.makedirs(a.saida, exist_ok=True)
            res.to_csv(os.path.join(a.saida, "gestao_parte_a.csv"), index=False)
            diario.to_csv(os.path.join(a.saida, "gestao_parte_a_diario.csv"), index=False)
    if a.parte in ("B", "AB"):
        dias_nav, _ = noise.preparar(barras)
        res, ops = gestao.parte_b(dias, gestao.sinais_nav(dias_nav))
        print("\nPARTE B - entradas da NAV com a gestao trocada")
        for r in res.itertuples():
            print(f"{r.regra:18s} {r.n_ops} ops bruto {r.bruto_op:+.1f} liquido {r.liquido_op:+.1f} pts/op "
                  f"({r.liq_r_op:+.3f}R) acerto {r.acerto:.1%} payoff {r.payoff:.2f} FL {r.fator_lucro:.2f} "
                  f"total R$ {r.total_reais:+,.0f} rebaixamento R$ {r.max_rebaixamento_pts * 0.2:,.0f} "
                  f"seq perdas {r.maior_seq_perdas} p {r.p:.4f} (Holm {r.p_holm:.3f}) vs aleatorio "
                  f"{r.p_vs_aleatorio:.4f} DSR {r.dsr:.2f} anos+ {r.anos_positivos}/{r.n_anos} passa {r.passa}")
        if a.saida:
            os.makedirs(a.saida, exist_ok=True)
            res.to_csv(os.path.join(a.saida, "gestao_parte_b.csv"), index=False)
            for nome, o in ops.items():
                o.to_csv(os.path.join(a.saida, f"gestao_parte_b_{nome}.csv"), index=False)
    return 0


def _cmd_varrida(a) -> int:
    from . import lote, varrida
    from .momentum import ler_barras

    barras = ler_barras(a.arquivo)
    if a.ate:
        barras = barras[barras["t"] < pd.Timestamp(a.ate)]
    dias, excl = lote.preparar(barras, lote.WIN)
    print(f"WIN: {len(dias)} pregoes validos ({dias[0].dia:%Y-%m-%d} a {dias[-1].dia:%Y-%m-%d}), {len(excl)} excluidos")
    diario, eventos = varrida.parte_1(dias)
    r1 = varrida.avaliar_1(diario)
    print("\n" + "PARTE 1 - taxa de volta (varridas / rompimentos), real contra placebo")
    for r in r1.itertuples():
        print(f"{r.nivel:9s} rompimentos/dia {r.rompimentos_dia:.2f} (placebo {r.plac_rompimentos_dia:.2f}) "
              f"varridas/dia {r.varridas_dia:.2f} taxa real {r.taxa_real:.1%} placebo {r.taxa_placebo:.1%} "
              f"dif media {r.dif_media:+.3f} p {r.p:.4f} (Holm {r.p_holm:.3f}) anos+ {r.anos_pos}/{r.n_anos} "
              f"pavio {r.pavio_pts:.0f} pts ({r.pavio_A:.3f} A) passa {r.passa}")
    r2, ops = varrida.parte_2(dias, eventos)
    print("\n" + "PARTE 2 - entrada a favor da volta")
    for r in r2.itertuples():
        print(f"{r.regra:9s} {r.n_ops} ops bruto {r.bruto_op:+.1f} liquido {r.liquido_op:+.1f} pts/op stop medio "
              f"{r.stop_medio_pts:.0f} acerto {r.acerto:.1%} payoff {r.payoff:.2f} FL {r.fator_lucro:.2f} "
              f"total R$ {r.total_reais:+,.0f} rebaixamento R$ {r.max_rebaixamento_pts * 0.2:,.0f} "
              f"seq perdas {r.maior_seq_perdas} p {r.p:.4f} (Holm {r.p_holm:.3f}) vs aleatorio "
              f"{r.p_vs_aleatorio:.4f} DSR {r.dsr:.2f} anos+ {r.anos_positivos}/{r.n_anos} passa {r.passa}")
    if a.saida:
        os.makedirs(a.saida, exist_ok=True)
        r1.to_csv(os.path.join(a.saida, "varrida_parte_1.csv"), index=False)
        diario.to_csv(os.path.join(a.saida, "varrida_parte_1_diario.csv"), index=False)
        r2.to_csv(os.path.join(a.saida, "varrida_parte_2.csv"), index=False)
        for nome, o in ops.items():
            o.to_csv(os.path.join(a.saida, f"varrida_parte_2_{nome}.csv"), index=False)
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

    mo = sub.add_parser("momentum", help="Estudo pre-registrado de momentum de fim de dia (Fase 1)")
    mo.add_argument("--arquivo", required=True, help="CSV de barras de 1 min (time,open,high,low,close,...)")
    mo.add_argument("--custo", type=float, default=12.5, help="pontos por ida e volta")
    mo.add_argument("--saida")
    mo.set_defaults(f=_cmd_momentum)

    na = sub.add_parser("noise", help="Estudo pre-registrado da noise area + VWAP (Fase 1)")
    na.add_argument("--arquivo", required=True, help="CSV de barras de 1 min (time,open,high,low,close,tick_volume,real_volume)")
    na.add_argument("--custo", type=float, default=12.5, help="pontos por ida e volta")
    na.add_argument("--saida")
    na.set_defaults(f=_cmd_noise)

    ac = sub.add_parser("acompanhamento", help="Acompanhamento a frente de ROD_F e NAV (pre-registrado)")
    ac.add_argument("--barras", required=True, help="CSV de barras de 1 min (cache; --baixar regrava)")
    ac.add_argument("--baixar", action="store_true", help="baixa as barras pelo terminal MT5 antes")
    ac.add_argument("--simbolo", default="WIN@N")
    ac.add_argument("--terminal", help="caminho do terminal64.exe (modo portatil)")
    ac.add_argument("--ticks", help="pasta dados/ do coletor (bid/ask para medir a execucao)")
    ac.add_argument("--saida", help="pasta para gravar as operacoes")
    ac.set_defaults(f=_cmd_acompanhamento)

    lo = sub.add_parser("lote", help="Estudo em lote de estrategias (pre-registrado)")
    lo.add_argument("--arquivo", required=True, help="CSV de barras de 1 min")
    lo.add_argument("--estrategias", help="nomes separados por virgula (padrao: todas)")
    lo.add_argument("--n-testes", type=int, default=20, help="N do DSR")
    lo.add_argument("--ate", help="usar barras antes desta data (AAAA-MM-DD)")
    lo.add_argument("--saida", help="pasta para gravar resumo e operacoes")
    lo.set_defaults(f=_cmd_lote)

    ge = sub.add_parser("gestao", help="Stop e alvo pela volatilidade (pre-registrado)")
    ge.add_argument("--arquivo", required=True, help="CSV de barras de 1 min")
    ge.add_argument("--ate", help="usar barras antes desta data (AAAA-MM-DD)")
    ge.add_argument("--parte", choices=["A", "B", "AB"], default="AB")
    ge.add_argument("--saida", help="pasta para gravar resumos e operacoes")
    ge.set_defaults(f=_cmd_gestao)

    va = sub.add_parser("varrida", help="Varrida de stops (pre-registrado)")
    va.add_argument("--arquivo", required=True, help="CSV de barras de 1 min")
    va.add_argument("--ate", help="usar barras antes desta data (AAAA-MM-DD)")
    va.add_argument("--saida", help="pasta para gravar resumos e operacoes")
    va.set_defaults(f=_cmd_varrida)

    fl = sub.add_parser("fluxo", help="Estudo pre-registrado de fluxo do tape (Fase 2)")
    fl.add_argument("--pasta", required=True, help="pasta com ticks_AAAAMMDD.csv")
    fl.add_argument("--inicio", default="00000000", help="AAAAMMDD")
    fl.add_argument("--fim", default="99999999", help="AAAAMMDD")
    fl.add_argument("--placebo", type=int, default=1000)
    fl.add_argument("--saida", help="grava a tabela em CSV")
    fl.add_argument("--regra-do-tick", action="store_true", help="inferir o agressor pela regra do tick")
    fl.add_argument("--excluir-rolagem", action="store_true", help="tirar vencimentos do WIN e o pregao seguinte")
    fl.set_defaults(f=_cmd_fluxo)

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
