# Protocolo de validação

> Um backtest bonito é a coisa mais fácil de fabricar no mercado.
> Este protocolo existe para que o Cardume **não se engane**.

Toda estratégia (e todo filtro) precisa passar por estas etapas, **nesta ordem**, antes
de rodar com dinheiro real. O relatório de cada etapa vai no pull request.

## 0. Pré-registro

Antes de olhar resultado, escreva no PR/issue: a regra exata, os parâmetros e as faixas
que serão testadas, o período de treino e o período de **holdout final** (que ninguém
toca até a etapa 6). Tudo que for testado depois disso **conta** no número de testes.

## 1. Dados corretos

- Strategy Tester em **"Cada tick baseado em ticks reais"** sempre que houver ticks.
- **Contrato a contrato** (ex.: WINQ26, depois WINV26…) quando a corretora oferecer os
  contratos vencidos. A série contínua emenda contratos com saltos na rolagem e
  **perde o lado agressor** (todo negócio vem como compra, ver [DIAGNOSTICO.md](DIAGNOSTICO.md)).
- Conta de teste em modo **netting/bolsa** (a conta hedge também funciona: testado em
  2026-12-09 com a `Aleatoria`).
- **Confira o log do agente** depois de cada teste. Em dias sem ticks reais, o testador
  gera ticks sintéticos sem aviso na tela, e o resultado desses dias não vale (ver abaixo):

```powershell
cardume-validacao log-tester --arquivo "<pasta de dados>\Tester\Agent-127.0.0.1-3000\logs\AAAAMMDD.log"
cardume-validacao negocios --arquivo negocios_WINZ26_26120900_tester.csv --excluir-dias 2026.12.03,2026.12.04
```

### O que a Clear entrega (medido em 2026-12-09)

| Dado | Disponível |
|---|---|
| Contratos vencidos (WINV26, WINQ26…) | **não**: só o vigente e os futuros |
| Barras do contrato vigente | desde a listagem (WINZ26: 2026-05-12) |
| Ticks reais com agressor | só do contrato vigente, e só a partir de **2026-12-03** (cerca de uma semana) |
| Ticks das séries contínuas | desde **2026-01-02**: só preço e tamanho; sem bid/ask e sem agressor |
| Séries contínuas `WIN$`, `WIN@` (e `N`, `D`) | barras de 1 min desde **2021-12-09** (~5 anos), sem agressor |

Consequência: estratégias de **preço e volume** (Fase 1) podem ser testadas em `WIN$N` ou
`WIN@N` com "OHLC de 1 minuto", cerca de 5 anos. Estratégias de **fluxo** (Fase 2) só têm
o agressor real da última semana e o acervo do [coletor](COLETOR.md); para 2026 dá para
inferir o agressor pela regra do tick nas séries contínuas
([pré-registro, adendo 1](pesquisa/2026-12-preregistro-fluxo.md)).

O testador **não avisa na tela** quando os ticks reais só começam no meio do período:
antes disso ele gera ticks das barras. `cardume-validacao log-tester` mostra esses dias.

### Armadilha: ticks sintéticos no testador

Quando os ticks de um dia não batem com as barras de 1 minuto, o testador **descarta os
ticks reais e gera ticks sintéticos**. Nesses ticks o "último preço" vem zerado, e o
testador, que dispara stop e alvo de contratos de bolsa pelo último preço, fecha a posição
no mesmo segundo da entrada. Visto em 03, 04 e 07/12/2026 no WINZ26. O Cardume calcula o
resultado aberto pelo bid/ask (e não pelo número do terminal) para que isso não dispare a
perda máxima do dia por engano, mas os negócios desses dias continuam sem valor.

### Armadilha: o leilão de fechamento está na última barra

Nas séries da corretora, a barra de 1 min das 18:24 (ou 17:54) inclui o **leilão de
fechamento**, um negócio de 20 a 25 mil contratos por volta das 18:31. O "fechamento do
dia" das barras é o preço do leilão, em média 74 pontos longe do último preço do pregão
contínuo. Toda regra que sai "no fechamento" precisa sair **no leilão** para ser
executável como foi testada. A alternativa é usar como saída o preço de uma barra
anterior. Medido em 2026-12-10, ver
[acompanhamento](pesquisa/2026-12-preregistro-acompanhamento.md#adendo-1--2026-12-10-antes-do-primeiro-pregão-acompanhado).

### Rodar o testador sem abrir a tela

O MT5 aceita um arquivo de configuração na linha de comando. Exemplo em
[`config-tester/aleatoria_WINZ26.ini`](../config-tester/aleatoria_WINZ26.ini). Copie para a pasta do
terminal, **feche o MT5** e rode:

```powershell
& "<pasta do MT5>\terminal64.exe" /portable /config:"<pasta do MT5>\aleatoria_WINZ26.ini"
```

O terminal abre, roda o teste, grava o relatório e fecha sozinho (`ShutdownTerminal=1`).
Tire o `/portable` se o seu MT5 não for portátil.

## 2. Custos realistas

- Taxas B3 + corretagem por lado (veja [CONTRATO-WIN.md](CONTRATO-WIN.md)).
- **Slippage modelado à parte** (o tester não simula): 1 tick por lado, 2–3 em notícia.

```powershell
cardume-validacao custos --slippage 1
```

## 3. Otimização com exportação

Rode a otimização normalmente com o EA `Cardume`. Ele grava o resultado **diário de
todos os passes** em `MQL5\Files\Cardume\otimizacao_*_diario.csv` (pasta de dados do terminal) e
`otimizacao_*_passes.csv`. Guarde também as otimizações descartadas: elas contam.

## 4. Overfitting: DSR e PBO

```powershell
cardume-validacao otimizacao --diario <..._diario.csv> --passes <..._passes.csv>
```

| Métrica | O que é | Critério |
|---|---|---|
| **DSR** (Sharpe deflacionado) | Probabilidade de o Sharpe da melhor variante ser real, descontando o "Sharpe de sorte" esperado com N testes | **> 0,95** |
| **PBO** (CSCV) | Probabilidade de a melhor variante dentro da amostra ficar abaixo da mediana fora dela | **< 0,20** (ideal < 0,10) |
| Platô de parâmetros | Vizinhos da melhor variante também funcionam? | sem "pico isolado" |
| MinBTL | Anos mínimos de dados para o número de testes feito | dados ≥ MinBTL |

Referências: Bailey & López de Prado (2014, DSR); Bailey, Borwein, López de Prado & Zhu
(2014/2017, PBO e MinBTL); Harvey, Liu & Zhu (2016, t > 3).

## 5. Walk-forward

Re-otimize em janelas rolantes (ex.: 12 meses de treino, 3 de teste) e avalie **só a
concatenação dos trechos de teste**. Use `cardume_validacao.walkforward.janelas_walk_forward`
para gerar as datas. Eficiência (teste/treino) < 0,5 é sinal de alerta.

## 6. Holdout final

Rode **uma única vez** no período reservado na etapa 0. Se falhar, a estratégia volta
para a prancheta — não se ajusta e roda de novo (isso transformaria o holdout em treino).

## 7. Robustez dos negócios

```powershell
cardume-validacao negocios --arquivo <negocios_..._tester.csv> --limite-rebaixamento 600
```

- **Monte Carlo:** rebaixamento p95/p99 cabe no seu risco? Probabilidade de prejuízo?
- **Contra direção aleatória:** p-valor < 0,05 com custos.
- Compare também com o EA rodando a estratégia `Aleatoria` (várias sementes) no mesmo
  período, mesmo stop/alvo/horário.

## 8. Incubação

1 a 3 meses em **conta demo** (ou 1 contrato), com o coletor ligado. Compare o resultado
ao vivo com o tester nos mesmos dias. Divergência grande = problema de execução ou de dados.

---

Só depois disso faz sentido considerar conta real — e a decisão é sempre de quem opera.
