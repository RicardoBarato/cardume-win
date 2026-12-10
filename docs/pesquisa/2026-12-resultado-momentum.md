# Resultado — momentum de fim de dia no WIN (Fase 1)

*Rodado em 2026-12-10, exatamente como o [pré-registro](2026-12-preregistro-momentum.md)
com o adendo 1. Tabela completa: [dados/momentum_resultado_WINaN.csv](dados/momentum_resultado_WINaN.csv).*

## Resumo

**Nenhuma variante passou no critério.** A mais forte, **ROD na janela do futuro**
(sinal = retorno desde o fechamento anterior até 30 min antes do fim; opera os últimos
30 min), chegou perto:

- bruto de +28,5 pontos por operação e líquido de +16,0, positivo nos 5 anos;
- bem acima do "sempre comprado" (+5,1) e da direção aleatória (p = 0,0002).

Mas não passou na correção por 6 variantes (Holm p = 0,086; DSR = 0,81). E o ganho
**encolheu ano a ano**: de +34 pontos líquidos em 2022 para +1,5 em 2025 e +3,6 em 2026.

## Dados

- `WIN@N`, barras de 1 min de 2021-12-09 a 2026-12-08: 1.247 pregões. Ficaram 1.179;
  saíram 62 de vencimento ou rolagem, 4 que abrem depois das 09:10 e 2 sem barra perto de
  um horário usado.
- Comando: `cardume-validacao momentum --arquivo <barras M1 WIN@N>`

## Resultado das 6 variantes (pontos por operação, custo de 12,5)

| Variante | Ops | Bruto | Líquido | t | Holm | DSR | Anos + | 2022 | 2023 | 2024 | 2025 | 2026 | Sempre comprado |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **ROD_F** | 1.176 | **+28,5** | **+16,0** | 2,19 | 0,086 | 0,81 | 5/5 | +34,0 | +22,5 | +16,8 | +1,5 | +3,6 | +5,1 |
| PMH_F | 1.173 | +6,6 | −5,9 | −0,81 | 1 | 0,02 | 2/5 | +4,3 | −6,4 | −11,4 | +0,3 | −17,5 | +5,2 |
| CONC_F | 770 | +26,0 | +13,5 | 1,42 | 0,39 | 0,55 | 4/5 | +34,8 | +16,0 | +11,3 | +9,3 | −4,6 | 0,0 |
| ROD_V | 1.177 | +6,8 | −5,7 | −1,01 | 1 | 0,01 | 3/5 | −25,7 | +1,8 | +10,7 | −26,8 | +13,4 | +5,9 |
| PMH_V | 1.173 | −5,8 | −18,3 | −3,23 | 1 | 0,00 | 1/5 | −42,6 | −16,0 | +0,2 | −19,3 | −12,4 | +5,9 |
| CONC_V | 768 | +0,4 | −12,1 | −1,63 | 1 | 0,00 | 2/5 | −46,1 | −4,7 | +15,1 | −30,3 | +5,6 | +4,4 |

Acerto e payoff (líquido, por operação; 1 contrato, R$ 0,20 por ponto):

| Variante | Acerto | Ganho médio | Perda média | Payoff | Fator de lucro | Total (pts) | Total (R$) | Maior rebaixamento (pts) | Maior sequência de perdas |
|---|---|---|---|---|---|---|---|---|---|
| **ROD_F** | **52,1%** | +180,5 | −163,1 | **1,11** | **1,21** | +18.805 | +3.761 | −9.740 | 8 |
| PMH_F | 48,1% | +173,7 | −172,3 | 1,01 | 0,93 | −6.968 | −1.394 | −18.758 | 10 |
| CONC_F | 51,6% | +186,1 | −170,1 | 1,09 | 1,16 | +10.420 | +2.084 | −9.775 | 9 |
| ROD_V | 47,9% | +128,2 | −129,0 | 0,99 | 0,92 | −6.738 | −1.348 | −10.988 | 9 |
| PMH_V | 43,6% | +127,9 | −131,1 | 0,98 | 0,75 | −21.448 | −4.290 | −23.538 | 13 |
| CONC_V | 45,4% | +133,6 | −133,4 | 1,00 | 0,83 | −9.255 | −1.851 | −12.223 | 12 |

ROD_F por ano: acerto de 57,3% (2022), 54,1% (2023), 54,6% (2024), **47,2% (2025)** e
**46,8% (2026)**. Nos dois últimos anos ela ganha menos da metade das vezes e só fica
levemente positiva porque o payoff passa de 1.

Outras medidas:

- Regressão do retorno da última meia hora do futuro sobre o ROD: *b* = 0,020
  (p = 0,013). As outras três regressões não são significativas.
- PBO = 0,05. A escolha "melhor variante" se repete fora da amostra no CSCV, então a ROD_F
  não é sorte de seleção entre as 6.
- O DSR com a dispersão observada (regra antiga, só informativa) dá 0,34.
- Sensibilidade ao custo da ROD_F: líquido de +23,5 com custo de 5 pontos e de +8,5 com
  custo de 20 pontos.

## Leitura

1. **O efeito descrito na literatura aparece no WIN, só na janela do próprio futuro.** O
   retorno do dia prevê a direção dos últimos 30 minutos (17:55–18:25 no horário atual).
   O "sempre comprado" ganha 5 pontos; seguir o sinal ganha 28. Na janela do à vista
   (meia hora antes do call de fechamento), não há nada.
2. **A primeira meia hora sozinha (Gao et al.) não funciona aqui**, igual ao que
   Baltussen et al. encontraram fora da amostra nos índices desenvolvidos.
3. **Não passou por pouco, e o motivo de cautela é a queda.** Três quartos do resultado
   vêm de 2022–2024. Em 2025–2026, o líquido médio está perto de zero (+1,5 e +3,6), dentro
   do ruído. Pode ser um efeito que diminuiu, como a literatura mostra para vários padrões
   publicados depois de conhecidos, ou só variação de anos. Com estes dados não dá para
   separar as duas coisas.
4. **A suposição de custo pesa:** 12,5 pontos por ida e volta incluem 1 tick de
   escorregamento por lado, que ainda não foi medido no WIN às 17:55.

## Consequências

- Pelo pré-registro, **nenhuma variante vira candidata** e a Fase 1 segue para a segunda
  candidata (noise area + VWAP), com novo pré-registro.
- A ROD_F é a melhor pista até agora. O único teste honesto que resta para ela é com
  dados **que ainda não existem**: acompanhamento à frente (demo ou testador, a partir de
  2026-12-11), com regra fixa e pré-registro próprio. Nenhum ajuste da regra com estes
  5 anos é legítimo, porque ela já foi vista.
