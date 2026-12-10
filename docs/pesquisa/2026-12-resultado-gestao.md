# Resultado: gestão de stop e alvo pela volatilidade (WIN)

*Rodado em 2026-12-10 com o código do commit `462b67d`, conforme o
[pré-registro](2026-12-preregistro-gestao.md). Comando:*

```
cardume-validacao gestao --arquivo WINaN_M1_2021-2026.csv --ate 2026-12-09 --saida <pasta>
```

São 1.161 pregões válidos, de 2022-01-14 a 2026-12-08; 86 foram excluídos. O custo é de
12,5 pts por ida e volta.

## Resumo

- **Nenhuma regra passou** em nenhuma das duas partes.
- **Parte A:** com entradas aleatórias, nenhuma gestão fez diferença em relação ao
  placebo sem memória. No WIN, dentro do dia, a gestão sozinha não cria vantagem. Isso
  vale também para o stop largo e o stop móvel.
- **O stop curto é o pior por causa do custo.** Ele perde 0,072 R por operação, contra
  0,006 R do stop largo. O custo pesa 5 vezes mais em R. Ele também foi um pouco pior que
  o placebo (D = −0,011 R), mas sem significância (p = 0,12).
- **Parte B:** na NAV, trocar a saída por stop largo ou móvel melhorou o resultado.
  - Antes: +36,9 pts por operação e R$ 10,5 mil.
  - Depois: até +60,7 pts por operação e R$ 11,3 mil, positivo nos 5 anos.
  - Mas não passou na correção para múltiplos testes (Holm 0,14 a 0,19), e o ganho está
    concentrado em 2025 e 2026.

## Parte A: entradas aleatórias (58 mil por regra)

Como ler a tabela:

- **R** é a distância do stop. Na regra sem stop, vale 0,5·A.
- **D** é o bruto real menos o do placebo; mede a memória do preço que a gestão
  aproveita.
- **Passa** exige D > 0 com Holm < 0,05, D positivo em 4 dos 5 anos e D maior que o custo
  em R.

| Regra | 1 R (pts) | Bruto (R) | Placebo (R) | D (R) | p (Holm) | Anos D+ | Custo (R) | Líquido (R) | Líquido (pts) | Acerto | Payoff | Fator de lucro | Passa? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G0_SEM | 1.079 | −0,000 | +0,000 | −0,000 | 1,00 | 1/5 | 0,013 | −0,013 | −11,7 | 49,1% | 1,00 | 0,96 | não |
| G1_CURTO | 216 | −0,010 | +0,001 | −0,011 | 0,74 | 2/5 | 0,063 | **−0,072** | −15,2 | 33,9% | 1,75 | 0,90 | não |
| G2_MEDIO | 540 | +0,014 | +0,012 | +0,002 | 1,00 | 2/5 | 0,025 | −0,011 | −6,6 | 42,4% | 1,33 | 0,98 | não |
| G3_LARGO | 1.079 | +0,006 | +0,009 | −0,003 | 1,00 | 2/5 | 0,013 | −0,006 | −6,5 | 47,9% | 1,06 | 0,98 | não |
| G4_LARGO_SEM_ALVO | 1.079 | +0,011 | +0,013 | −0,002 | 1,00 | 1/5 | 0,013 | −0,002 | −2,3 | 47,9% | 1,08 | 0,99 | não |
| G5_MOVEL | 1.079 | +0,017 | +0,014 | +0,003 | 1,00 | 3/5 | 0,013 | +0,004 | +3,6 | 46,1% | 1,19 | 1,01 | não |

D por ano (em R):

| Regra | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| G0_SEM | +0,018 | −0,008 | −0,005 | −0,004 | −0,002 |
| G1_CURTO | +0,000 | −0,026 | +0,015 | −0,019 | −0,025 |
| G2_MEDIO | +0,020 | −0,002 | +0,006 | −0,002 | −0,013 |
| G3_LARGO | +0,003 | −0,009 | −0,004 | −0,005 | +0,001 |
| G4_LARGO_SEM_ALVO | +0,009 | −0,006 | −0,010 | −0,004 | −0,000 |
| G5_MOVEL | +0,015 | +0,008 | −0,003 | −0,006 | +0,004 |

**Por que o bruto das regras largas é levemente positivo, e o do placebo também.** As
mesmas direções sorteadas valem para o dado real e para o placebo. O placebo também
mantém a variação total de cada dia. Se o sorteio cai um pouco mais a favor dos dias de
tendência, os dois ganham juntos. Por isso o critério é o **D**, não o bruto, e o D ficou
em torno de zero em todas as regras.

**Leitura:**

- Os stops de 0,25 a 0,5·A não acharam memória que a gestão aproveite.
- No stop curto, o D negativo vai na direção da hipótese do mantenedor: o preço volta
  depois de tocar o stop mais do que o acaso faria. O efeito é pequeno e inconsistente
  entre os anos, e não dá para afirmar.
- O que os dados afirmam com segurança é mais simples: **stop curto perde para o custo.**

## Parte B: entradas da NAV com a gestão trocada

| Regra | Ops | Bruto/op | Líquido/op | Líquido (R) | Acerto | Payoff | Fator de lucro | Total R$ | Pior rebaixamento R$ | Maior seq. de perdas | p | p (Holm) | vs aleatório | DSR (N=31) | Anos + | Passa? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1_CURTO | 1.377 | +12,7 | +0,2 | −0,016 | 35,7% | 1,80 | 1,00 | +52 | 2.917 | 17 | 0,49 | 0,49 | 0,021 | 0,02 | 3/5 | não |
| G2_MEDIO | 1.119 | +45,2 | +32,7 | +0,054 | 41,8% | 1,55 | 1,11 | +7.324 | 3.487 | 10 | 0,063 | 0,19 | 0,060 | 0,29 | 4/5 | não |
| G3_LARGO | 936 | +65,9 | +53,4 | +0,047 | 48,7% | 1,20 | 1,14 | +9.994 | 4.094 | 7 | 0,058 | 0,19 | 0,057 | 0,30 | 4/5 | não |
| G4_LARGO_SEM_ALVO | 933 | +73,2 | **+60,7** | +0,058 | 48,3% | 1,23 | 1,15 | +11.321 | 4.088 | 7 | 0,047 | 0,19 | 0,056 | 0,34 | **5/5** | não |
| G5_MOVEL | 1.030 | +67,6 | +55,1 | +0,052 | 45,5% | 1,40 | 1,17 | **+11.356** | 3.945 | 9 | **0,028** | 0,14 | 0,050 | 0,43 | **5/5** | não |

Referência: a NAV original, com saída no VWAP, teve +36,9 pts por operação e R$ 10.490 no
mesmo período ([resultado](2026-12-resultado-noise-area.md)).

Resultado líquido por ano, em R$ (1 contrato):

| Regra | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| G1_CURTO | +750 | −705 | −1.672 | +215 | +1.464 |
| G2_MEDIO | +2.971 | +113 | −1.613 | +1.398 | +4.456 |
| G3_LARGO | +859 | −122 | +985 | +3.136 | +5.137 |
| G4_LARGO_SEM_ALVO | +823 | +442 | +774 | +4.395 | +4.886 |
| G5_MOVEL | +2.071 | +532 | +478 | +3.895 | +4.380 |

**Leitura:**

- A NAV com stop largo (G4) ou móvel (G5) é a melhor curva que o Cardume já mediu: 5 de
  5 anos positivos e pior rebaixamento de cerca de R$ 4 mil por contrato.
- Ainda assim, **não passou**, por três motivos:
  - O p corrigido para os 5 testes ficou em 0,14 a 0,19.
  - Contra a direção aleatória, ficou no limite (0,050 a 0,056).
  - De 70% a 80% do lucro veio de 2025 e 2026.
- Os 5 anos de `WIN@N` já foram usados por 31 testes. O DSR de 0,34 a 0,43 diz que um
  resultado assim é bem compatível com sorte depois de tantas tentativas.

## Conclusão

1. **A hipótese "a gestão decide" não se sustentou sozinha.** Com entrada aleatória,
   nenhuma gestão em A tirou o resultado do zero menos o custo. Isso é o que a teoria
   prevê para um preço sem memória. O WIN, nesta escala, se comportou assim.
2. **A parte prática da hipótese se confirmou: o stop curto é caro.** O custo come 6% do
   risco a cada operação. Stop de pelo menos 0,25·A, com lote ajustado ao risco, fica como
   **regra de projeto** do Cardume.
3. **A gestão importa quando a entrada tem algo.** Na NAV, a gestão larga ou móvel subiu o
   líquido por operação em 45% a 65%. Pelo pré-registro, nenhuma variante entra no
   acompanhamento à frente, porque nenhuma passou. A NAV original continua lá, como
   estava registrado.
4. A ideia de **NAV com stop móvel** fica anotada como candidata para um teste futuro só
   com dados novos. Um novo pré-registro, com regra única e sem otimização, só poderia ser
   avaliado com pregões depois de hoje.

Arquivos gerados (fora do repositório): `gestao_parte_a.csv`,
`gestao_parte_a_diario.csv`, `gestao_parte_b.csv` e um CSV de operações por regra.
