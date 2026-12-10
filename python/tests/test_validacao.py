"""Testes das ferramentas de validacao com dados sinteticos de comportamento conhecido."""

import numpy as np
import pandas as pd
import pytest

from cardume_validacao import benchmark, custos, io_mt5, metricas, montecarlo, pbo, walkforward

RNG = np.random.default_rng(12345)


# --- metricas -----------------------------------------------------------------

def test_sharpe_basico():
    assert metricas.sharpe([1, 1, 1]) == 0.0
    assert metricas.sharpe([1.0, 3.0]) == pytest.approx(2.0 / np.std([1.0, 3.0], ddof=1))


def test_psr_detecta_habilidade_e_ruido():
    bom = RNG.normal(0.15, 1.0, 1000)
    ruido = RNG.normal(0.0, 1.0, 1000)
    assert metricas.psr(bom) > 0.99
    assert 0.02 < metricas.psr(ruido) < 0.98


def test_sharpe_de_sorte_cresce_com_numero_de_testes():
    v = 0.01
    assert metricas.sharpe_maximo_esperado(1, v) == 0.0
    assert metricas.sharpe_maximo_esperado(10, v) < metricas.sharpe_maximo_esperado(1000, v)


def test_dsr_penaliza_muitos_testes():
    r = RNG.normal(0.08, 1.0, 750)
    assert metricas.dsr(r, 2, 0.002) > metricas.dsr(r, 500, 0.002)


def test_dsr_de_matriz_ruido_nao_passa():
    m = RNG.normal(0, 1, (500, 200))
    d = metricas.dsr_de_matriz(m)
    assert d["n_testes"] == 200
    assert d["dsr"] < 0.95          # melhor de 200 ruidos nao deve parecer habilidade


def test_min_btl():
    assert metricas.min_btl_anos(1) == 0.0
    assert metricas.min_btl_anos(100, 1.0) > metricas.min_btl_anos(10, 1.0)
    assert metricas.min_btl_anos(100, 2.0) < metricas.min_btl_anos(100, 1.0)


# --- PBO ----------------------------------------------------------------------

def test_pbo_ruido_puro_perto_de_meio():
    m = RNG.normal(0, 1, (640, 40))
    r = pbo.pbo_cscv(m, n_blocos=10)
    assert r.n_combinacoes == 252
    assert 0.2 < r.pbo < 0.8


def test_pbo_com_variante_realmente_boa_e_baixo():
    m = RNG.normal(0, 1, (640, 40))
    m[:, 7] += 0.4
    r = pbo.pbo_cscv(m, n_blocos=10)
    assert r.pbo < 0.05
    assert r.prob_perda_oos < 0.05


def test_pbo_valida_entrada():
    with pytest.raises(ValueError):
        pbo.pbo_cscv(np.zeros((100, 1)))
    with pytest.raises(ValueError):
        pbo.pbo_cscv(np.zeros((100, 5)), n_blocos=7)


def test_pbo_amostragem_de_combinacoes():
    m = RNG.normal(0, 1, (400, 10))
    r = pbo.pbo_cscv(m, n_blocos=16, max_combinacoes=300)
    assert r.n_combinacoes == 300


# --- Monte Carlo --------------------------------------------------------------

def test_rebaixamento_maximo():
    # a funcao recebe a CURVA acumulada, nao os negocios
    assert montecarlo.rebaixamento_maximo(np.cumsum([10, -5, -10, 20])) == 15.0
    assert montecarlo.rebaixamento_maximo(np.cumsum([-3, -2])) == 5.0


def test_bootstrap_resultados_positivos_nunca_dao_prejuizo():
    r = montecarlo.bootstrap_negocios([10, 20, 5], n_simulacoes=500)
    assert r.prob_prejuizo == 0.0
    assert r.rebaixamento_p99 == 0.0


def test_bootstrap_reprodutivel_e_blocos():
    x = RNG.normal(1, 10, 200)
    a = montecarlo.bootstrap_negocios(x, n_simulacoes=1000, semente=1)
    b = montecarlo.bootstrap_negocios(x, n_simulacoes=1000, semente=1)
    assert a == b
    c = montecarlo.bootstrap_negocios(x, n_simulacoes=1000, tamanho_bloco=5, limite_rebaixamento=50)
    assert 0.0 <= c.prob_rebaixamento_acima_limite <= 1.0


# --- walk-forward -------------------------------------------------------------

def test_walk_forward_rolante_sem_sobreposicao():
    js = walkforward.janelas_walk_forward(100, 40, 20)
    assert len(js) == 3
    for j in js:
        assert j.treino_fim <= j.teste_inicio
        assert j.treino_fim - j.treino_inicio == 40
    testes = np.concatenate([j.indices_teste() for j in js])
    assert len(testes) == len(set(testes))


def test_walk_forward_ancorado_e_embargo():
    js = walkforward.janelas_walk_forward(100, 40, 20, ancorada=True, embargo=5)
    assert all(j.treino_inicio == 0 for j in js)
    assert all(j.teste_inicio - j.treino_fim == 5 for j in js)


# --- custos -------------------------------------------------------------------

def test_custo_padrao_win():
    m = custos.ModeloCustosWIN()
    # 2 x R$0,25 de taxas + 2 x 1 tick (5 pts x R$0,20) de slippage = R$2,50
    assert m.custo_por_contrato_ida_volta() == pytest.approx(2.50)
    assert m.custo_em_pontos() == pytest.approx(12.5)
    assert m.aplicar([10.0, -4.0], 2).tolist() == pytest.approx([5.0, -9.0])


def test_custo_sem_slippage():
    m = custos.ModeloCustosWIN(slippage_ticks_por_lado=0)
    assert m.custo_em_pontos() == pytest.approx(2.5)


# --- benchmark ----------------------------------------------------------------

def test_benchmark_estrategia_perfeita_tem_p_valor_baixo():
    v = RNG.normal(0, 100, 200)
    r = benchmark.benchmark_direcao_aleatoria(np.sign(v), v)
    assert r.p_valor < 0.01


def test_benchmark_direcao_aleatoria_nao_e_significativa():
    v = RNG.normal(0, 100, 200)
    d = RNG.choice([-1, 1], 200)
    r = benchmark.benchmark_direcao_aleatoria(d, v, semente=3)
    assert r.p_valor > 0.01


# --- leitura dos CSVs do MT5 --------------------------------------------------

def test_ler_otimizacao(tmp_path):
    (tmp_path / "d.csv").write_text(
        "passe;dia;resultado\n1;2026.12.01;10.00\n1;2026.12.02;-5.00\n2;2026.12.02;3.00\n", encoding="cp1252")
    (tmp_path / "p.csv").write_text(
        "passe;lucro_liquido;parametros\n1;5.00;InpStopPts=300\n2;3.00;InpStopPts=400\n3;0.00;InpStopPts=500\n",
        encoding="cp1252")
    m, p = io_mt5.ler_otimizacao(tmp_path / "d.csv", tmp_path / "p.csv")
    assert m.shape == (2, 3)
    assert m.loc[pd.Timestamp("2026-12-01"), 2] == 0.0
    assert m[3].sum() == 0.0


def test_negocios_fechados(tmp_path):
    cab = "tempo;tempo_msc;negocio;ordem;posicao;entrada;tipo;volume;preco;resultado;comissao;swap;taxa;comentario\n"
    linhas = (
        "2026.12.01 10:00:00;1;11;21;100;IN;BUY;1.00;128000;0.00;-0.25;0.00;0.00;Cardume\n"
        "2026.12.01 10:30:00;2;12;22;100;OUT;SELL;1.00;128100;20.00;-0.25;0.00;0.00;Cardume\n"
        "2026.12.01 11:00:00;3;13;23;101;IN;SELL;2.00;128200;0.00;-0.50;0.00;0.00;Cardume\n"
        "2026.12.01 11:20:00;4;14;24;101;OUT;BUY;2.00;128300;-40.00;-0.50;0.00;0.00;Cardume\n"
    )
    (tmp_path / "n.csv").write_text(cab + linhas, encoding="cp1252")
    f = io_mt5.negocios_fechados(io_mt5.ler_diario_negocios(tmp_path / "n.csv"))
    assert f["direcao"].tolist() == [1, -1]
    assert f["variacao_pontos"].tolist() == [100.0, 100.0]
    assert f["resultado_liquido"].tolist() == pytest.approx([19.5, -41.0])


def test_ler_ticks_classifica_igual_ao_mql5(tmp_path):
    (tmp_path / "t.csv").write_text(
        "time_msc;bid;ask;last;volume;flags\n"
        "1765281600000;128000;128005;128005;2.00;56\n"   # compra (8+16+32)
        "1765281600001;128000;128005;128000;1.00;88\n"   # venda (8+16+64)
        "1765281600002;128000;128005;128000;5.00;0\n"    # sem lado (flag 0 com volume)
        "1765281600003;128000;128005;128000;3.00;96\n"   # indefinido
        "1765281600004;128005;128010;0;0.00;6\n",         # so bid/ask
        encoding="cp1252")
    t = io_mt5.ler_ticks(tmp_path / "t.csv")
    assert t["agressor"].tolist() == ["compra", "venda", "sem_lado", "indefinido", "nao_negocio"]


def test_dias_sem_ticks_reais(tmp_path):
    from cardume_validacao import io_mt5
    log = tmp_path / "20261209.log"
    linhas = [
        "XX\t0\t17:00\tWINZ26 : 2026.11.30 23:59 - no real ticks within a day",  # rodada antiga
        "XX\t0\t20:50\tWINZ26,M5 (Corretora): generating based on real ticks",
        "XX\t0\t20:50\tWINZ26 : 2026.12.03 23:59 - no real ticks within a day",
        "XX\t0\t20:50\tWINZ26 : 2026.12.04 23:59 - all the real ticks discarded within a day",
        "XX\t0\t20:50\tWINZ26 : 2026.12.04 23:59 - 1774239 tick prices mismatch for 562 minute bars",
        "XX\t0\t20:50\tWINZ26 : real ticks begin from 2026.12.03 00:00:00",
        "XX\t0\t20:50\tWINZ26,M5: testing of Experts\\Cardume\\Cardume.ex5 from 2026.11.30 00:00 to 2026.12.08 00:00 started",
    ]
    log.write_bytes("\r\n".join(linhas).encode("utf-16"))
    gerado = "antes do inicio dos ticks reais (gerados das barras)"
    assert io_mt5.dias_sem_ticks_reais(log) == {
        "2026.11.30": gerado,
        "2026.12.01": gerado,
        "2026.12.02": gerado,
        "2026.12.03": "sem ticks reais",
        "2026.12.04": "ticks reais descartados",
    }


def _dia_sintetico(pasta, dia, rng, forca):
    """Pregao sintetico: o delta de cada barra empurra o preco da barra seguinte."""
    import pandas as pd
    inicio = pd.Timestamp(f"{dia[:4]}-{dia[4:6]}-{dia[6:]} 09:00")
    preco, linhas, empurrao = 120000.0, [], 0.0
    for b in range(110):                       # 110 barras de 5 min
        delta = rng.uniform(-1, 1)
        preco += empurrao + rng.normal(0, 20)
        for k in range(60):
            lado = 1 if rng.random() < (1 + delta) / 2 else -1
            t = inicio + pd.Timedelta(minutes=5 * b, seconds=5 * k)
            vol = float(rng.choice([1, 1, 2, 5, 50]))
            linhas.append(f"{int(t.value // 10**6)};0;0;{round(preco / 5) * 5:.0f};{vol:.2f};{56 if lado > 0 else 88}")
        empurrao = forca * delta
    (pasta / f"ticks_{dia}.csv").write_text("time_msc;bid;ask;last;volume;flags\n" + "\n".join(linhas))


def test_fluxo_acha_sinal_plantado_e_nao_inventa(tmp_path):
    import numpy as np
    from cardume_validacao import fluxo
    dias = [f"202610{d:02d}" for d in range(1, 21)]
    for forca, nome in ((60.0, "com"), (0.0, "sem")):
        pasta = tmp_path / nome
        pasta.mkdir()
        rng = np.random.default_rng(1)
        for d in dias:
            _dia_sintetico(pasta, d, rng, forca)
        prep, _ = fluxo.preparar(sorted(pasta.glob("ticks_*.csv")), inicio="20261006", min_negocios=100)
        assert len(prep) == 15
        res = fluxo.estudo(prep, n_placebo=20).set_index(["medida", "alvo"])
        if forca:
            assert res.loc[("F1", "R1"), "rho"] > 0.2 and res.loc[("F1", "R1"), "p_holm"] < 0.05
        else:
            assert (res["p_holm"] > 0.05).all()


def test_regra_do_tick_e_vencimentos():
    import numpy as np
    from cardume_validacao import fluxo
    assert fluxo.regra_do_tick(np.array([100, 100, 105, 105, 100, 100, 110])).tolist() == [0, 0, 1, 1, -1, -1, 1]
    v = [d.strftime("%Y-%m-%d") for d in fluxo.vencimentos_win(2026)]
    assert v == ["2026-02-18", "2026-04-15", "2026-06-17", "2026-08-12", "2026-10-14", "2026-12-16"]


# --- momentum de fim de dia (Fase 1) -------------------------------------------

def _barras_momentum(n_dias: int, efeito: float, semente: int) -> pd.DataFrame:
    """Passeio aleatorio de 1 min; na ultima meia hora soma efeito x retorno do dia."""
    rng = np.random.default_rng(semente)
    dias = pd.bdate_range("2022-01-03", periods=n_dias)
    partes, preco = [], 120000.0
    for i, d in enumerate(dias):
        fim = 18 * 60 + 25 if d.month in (11, 12, 1, 2) else 17 * 60 + 55
        inicio = 13 * 60 if i == 40 else 9 * 60          # um pregao de Cinzas
        minutos = np.arange(inicio, fim)
        passos = rng.normal(0, 15, minutos.size)
        preco_ant = preco
        preco += rng.normal(0, 150)                       # overnight
        caminho = preco + np.cumsum(passos)
        k = np.searchsorted(minutos, fim - 30)
        rod = caminho[k - 1] - preco_ant
        caminho[k:] += efeito * rod * np.arange(1, minutos.size - k + 1) / (minutos.size - k)
        preco = caminho[-1]
        t = ((d + pd.to_timedelta(minutos, unit="min")) - pd.Timestamp("1970-01-01")) // pd.Timedelta(seconds=1)
        partes.append(pd.DataFrame({"time": t, "open": caminho, "close": caminho}))
    df = pd.concat(partes, ignore_index=True)
    df["t"] = pd.to_datetime(df["time"], unit="s")
    return df[["t", "open", "close"]]


def test_momentum_estrutura_e_exclusoes():
    from cardume_validacao import momentum
    tab, excl = momentum.tabela_diaria(_barras_momentum(120, 0.0, 1))
    assert any("09:10" in e for e in excl)                       # Cinzas
    assert any("rolagem" in e for e in excl)                     # fev e abr/2022
    assert {"20220216: vencimento ou rolagem", "20220217: vencimento ou rolagem"} <= set(excl)
    assert set(tab["t_fim"].dt.strftime("%H:%M")) == {"18:25", "17:55"}
    assert tab["p_fim_ant"].notna().all()


@pytest.mark.parametrize("efeito,deve_passar", [(0.15, True), (0.0, False)])
def test_momentum_acha_efeito_plantado_e_nao_inventa(efeito, deve_passar):
    from cardume_validacao import momentum
    tab, _ = momentum.tabela_diaria(_barras_momentum(1300, efeito, 7))
    r = momentum.estudo(momentum.operacoes(tab))["resultado"].set_index("variante")
    if deve_passar:
        assert bool(r.loc["ROD_F", "passa"])
        assert r.loc["ROD_F", "bruto"] > 20
    else:
        assert not r["passa"].any()
        assert (r["liquido"] < 0).all()


# --- noise area + VWAP (Fase 1) -------------------------------------------------

def _barras_tendencia(n_dias: int, tendencia: float, semente: int) -> pd.DataFrame:
    """Passeio aleatorio de 1 min; cada dia tem uma deriva sorteada (dias de tendencia)."""
    rng = np.random.default_rng(semente)
    dias = pd.bdate_range("2022-01-03", periods=n_dias)
    partes, preco = [], 120000.0
    for d in dias:
        fim = 18 * 60 + 25 if d.month in (11, 12, 1, 2) else 17 * 60 + 55
        minutos = np.arange(9 * 60, fim)
        preco += rng.normal(0, 150)
        deriva = rng.normal(0, tendencia)
        caminho = preco + np.cumsum(rng.normal(deriva, 15, minutos.size))
        preco = caminho[-1]
        t = ((d + pd.to_timedelta(minutos, unit="min")) - pd.Timestamp("1970-01-01")) // pd.Timedelta(seconds=1)
        partes.append(pd.DataFrame({"time": t, "open": caminho, "high": caminho + 5, "low": caminho - 5,
                                    "close": caminho, "tick_volume": 100, "real_volume": 1000}))
    df = pd.concat(partes, ignore_index=True)
    df["t"] = pd.to_datetime(df["time"], unit="s")
    return df.drop(columns="time")


@pytest.mark.parametrize("tendencia,deve_passar", [(1.5, True), (0.0, False)])
def test_noise_area_acha_tendencia_e_nao_inventa(tendencia, deve_passar):
    from cardume_validacao import noise
    dias, excl = noise.preparar(_barras_tendencia(1300, tendencia, 3))
    assert sum("faixa" in e for e in excl) == noise.LOOKBACK
    r = noise.estudo(dias)["resultado"].set_index("variante")
    if deve_passar:
        assert r["passa"].any()
        assert r.loc["NAV", "acerto"] > 0 and r.loc["NAV", "payoff"] > 1
    else:
        assert not r["passa"].any()
        assert (r["liquido_op"] < 0).all()


def test_noise_area_simulacao_basica():
    from cardume_validacao import noise
    dia = {"precos": np.array([100.0, 112.0, 108.0, 90.0, 95.0]), "vwap": np.array([100.0, 104.0, 109.0, 100.0, 99.0]),
           "teto": np.full(5, 110.0), "piso": np.full(5, 92.0), "p_fim": 97.0}
    # NA: compra a 112 e segura ate o fim
    assert noise.simular(dia, "NA") == [(1, 112.0, 97.0)]
    # NAV: compra a 112, sai a 108 (abaixo do teto), nao reentra no mesmo horario,
    # vende a 90 no seguinte e sai a 95 (acima do VWAP 99? nao: 95 < 99, mas acima do piso 92)
    assert noise.simular(dia, "NAV") == [(1, 112.0, 108.0), (-1, 90.0, 95.0)]


# --- acompanhamento a frente ----------------------------------------------------

def test_acompanhamento_execucao_e_marcos(tmp_path):
    from cardume_validacao import acompanhamento as ac
    pasta = tmp_path / "dados" / "WINZ26"
    pasta.mkdir(parents=True)
    ms = lambda h: (pd.Timestamp(h) - pd.Timestamp("1970-01-01")) // pd.Timedelta(milliseconds=1)
    pd.DataFrame({"time_msc": [ms("2026-12-11 10:59:50"), ms("2026-12-11 11:29:55")],
                  "bid": [100.0, 120.0], "ask": [105.0, 125.0], "last": [105.0, 120.0],
                  "volume": [1, 1], "flags": [0, 0]}).to_csv(pasta / "ticks_20261211.csv", sep=";", index=False)
    cot = ac.Cotacoes(tmp_path / "dados")
    ops = pd.DataFrame([
        # compra a 100 pela barra; o ask era 105 (+5). Sai a 120 no bid 120 (0): extra 5
        {"dia": pd.Timestamp("2026-12-11"), "dir": 1, "h_ent": pd.Timestamp("2026-12-11 11:00"),
         "h_sai": pd.Timestamp("2026-12-11 11:30"), "ent": 100.0, "sai": 120.0, "saida_leilao": False},
        # vende a 100 pela barra; bid 100 (0); sai no leilao: extra 0
        {"dia": pd.Timestamp("2026-12-11"), "dir": -1, "h_ent": pd.Timestamp("2026-12-11 11:00"),
         "h_sai": pd.Timestamp("2026-12-11 18:25"), "ent": 100.0, "sai": 90.0, "saida_leilao": True},
        # dia sem cotacao gravada: nan
        {"dia": pd.Timestamp("2026-12-14"), "dir": 1, "h_ent": pd.Timestamp("2026-12-14 11:00"),
         "h_sai": pd.Timestamp("2026-12-14 18:25"), "ent": 100.0, "sai": 90.0, "saida_leilao": True},
    ])
    extra = ac.custo_execucao(ops, cot)
    assert extra.iloc[0] == 5.0 and extra.iloc[1] == 0.0 and np.isnan(extra.iloc[2])

    dias = list(pd.bdate_range("2026-12-11", periods=60))
    perdas = pd.DataFrame({"dia": dias, "dir": 1, "h_ent": dias, "h_sai": dias, "ent": 200.0, "sai": 100.0,
                           "saida_leilao": True})
    r = ac.resumo("ROD_F", perdas, dias)
    assert r["marcos"][60][0] == "DESCARTAR" and r["marcos"][120][0] == "pendente"
    assert r["acerto"] == 0.0
    ganhos = perdas.assign(sai=300.0)
    assert ac.resumo("ROD_F", ganhos, dias)["marcos"][60][0] == "segue"


def test_stop_de_catastrofe(monkeypatch):
    from cardume_validacao import acompanhamento as ac
    barras = _barras_tendencia(90, 1.0, 5)
    inicio = pd.Timestamp("2022-03-01")
    # stop enorme: igual a regra pura
    monkeypatch.setitem(ac.K_STOP, "NAV", 100.0)
    monkeypatch.setitem(ac.K_STOP, "ROD_F", 100.0)
    pura, _ = ac.operacoes_nav(barras, inicio)
    com, _ = ac.nav_com_stop(barras, inicio)
    assert len(pura) > 10 and not com["stopado"].any()
    assert np.allclose(pura[["dir", "ent", "sai"]].to_numpy(float), com[["dir", "ent", "sai"]].to_numpy(float))
    rp, _ = ac.operacoes_rod(barras, inicio)
    rc, _ = ac.rod_com_stop(barras, inicio)
    assert np.allclose(rp[["ent", "sai"]].to_numpy(float), rc[["ent", "sai"]].to_numpy(float))
    # stop curto: dispara, perda limitada a stop (+ gap de abertura do minuto, aqui pequeno)
    monkeypatch.setitem(ac.K_STOP, "NAV", 0.02)
    com, _ = ac.nav_com_stop(barras, inicio)
    st = com[com["stopado"]]
    assert len(st) > 0
    perda = -(st["dir"] * (st["sai"] - st["ent"]))
    assert (perda <= st["stop"] + 30).all() and (perda >= st["stop"] - 1e-9).all()
    assert (st["h_sai"] > st["h_ent"]).all()
