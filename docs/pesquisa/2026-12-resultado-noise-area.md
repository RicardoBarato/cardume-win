# Resultado — noise area + VWAP no WIN (Fase 1)

*Rodado em 2026-12-10, exatamente como o [pré-registro](2026-12-preregistro-noise-area.md).
Tabela: [dados/noise_resultado_WINaN.csv](dados/noise_resultado_WINaN.csv).*

## Resumo

**Nenhuma variante passou no critério.** A versão do artigo, com stop móvel no VWAP
(**NAV**), ficou perto:

- líquido de +36,9 pontos por operação, +R$ 10.490 em 5 anos com 1 contrato;
- melhor que direção aleatória (p = 0,007).

Mas não passou na correção para 2 variantes (Holm p = 0,068) nem no DSR contando os 8
testes feitos nestes dados (0,65 contra 0,95), e teve um ano negativo, 2024. A Fase 1
continua **sem estratégia aprovada**.

## Dados

- `WIN@N`, barras de 1 min de 2021-12-09 a 2026-12-08. Ficaram 1.165 pregões. Saíram:
  - 62 de vencimento ou rolagem;
  - 14 usados só para calcular a primeira faixa;
  - 4 que abrem depois das 09:10;
  - 2 sem barra perto de um horário usado.
- Comando: `cardume-validacao noise --arquivo <barras M1 WIN@N>`

## Resultado (custo de 12,5 pontos por ida e volta, 1 contrato, R$ 0,20 por ponto)

| | **NAV** (stop no VWAP) | NA (segura até o fim) |
|---|---|---|
| Operações | 1.421 em 860 dias | 860 |
| **Acerto** | **35,8%** | 51,2% |
| Ganho médio | +704 pts | +948 pts |
| Perda média | −335 pts | −907 pts |
| **Payoff** | **2,10** | 1,04 |
| **Fator de lucro** | **1,17** | 1,09 |
| Líquido por operação | +36,9 pts | +41,9 pts |
| Total | +52.448 pts (**+R$ 10.490**) | +36.040 pts (+R$ 7.208) |
| Maior rebaixamento | −18.468 pts (R$ 3.694) | −23.058 pts (R$ 4.612) |
| Maior sequência de perdas | 18 | 7 |
| Sharpe anual | 0,85 | 0,45 |
| t (p unilateral) | 1,82 (0,034) | 0,96 (0,168) |
| Holm | 0,068 | 0,168 |
| Contra direção aleatória | p = 0,007 | p = 0,104 |
| DSR (N = 8) | 0,65 | 0,31 |
| Líquido com custo de 5 / 20 pts | +44,4 / +29,4 por op. | +49,4 / +34,4 por op. |

### Por ano (líquido em pontos)

| | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| NAV | +13.205 | +3.230 | −770 | +19.645 | +17.138 |
| NA | +4.060 | +4.205 | −3.348 | +15.243 | +15.880 |
| NAV acerto | 38,3% | 34,3% | 33,8% | 34,5% | 38,7% |
| NAV payoff | 1,98 | 2,02 | 1,93 | 2,64 | 1,90 |

## Leitura

1. **O perfil é de seguidor de tendência.** Acerta só um terço das vezes, mas o ganho
   médio é o dobro da perda média. Isso exige estômago: houve 18 perdas seguidas e um
   rebaixamento de R$ 3,7 mil por contrato.
2. **É a pista mais forte até aqui, e por um caminho diferente do momentum.** O acerto e
   o payoff ficam estáveis nos 5 anos, e os anos mais fortes são os mais recentes (2025 e
   2026), o oposto da ROD_F. A correlação diária com a ROD_F é de 0,22 (só informação):
   são parecidas, mas não iguais.
3. **Não passou porque a amostra não basta para separar com segurança.** Um Sharpe de
   0,85 em 5 anos dá t ≈ 1,8; o critério, com 8 testes feitos nestes dados, pedia mais. O
   custo não é o problema: com 20 pontos por ida e volta ainda sobram +29 por operação.
4. **O ponto mais frágil é a execução.** Entrada e saída pelo fechamento da barra de 1
   minuto, num rompimento, tende a ser otimista. O 1 tick de escorregamento por lado
   assumido precisa ser medido justamente nos rompimentos.

## Consequências

- Pelo pré-registro, **nenhuma variante vira candidata** e a decisão sobre o próximo
  passo fica com o dono do projeto.
- Os 5 anos da `WIN@N` já foram usados por 8 testes. Qualquer confirmação de NAV ou ROD_F
  precisa vir de dados **novos**: acompanhamento à frente, com regra congelada e
  pré-registro próprio.
