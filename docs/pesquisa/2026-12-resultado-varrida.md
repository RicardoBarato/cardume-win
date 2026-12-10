# Resultado: varrida de stops no WIN

*Rodado em 2026-12-10 com o código do commit `99c79b2`, conforme o
[pré-registro](2026-12-preregistro-varrida.md). Comando:*

```
cardume-validacao varrida --arquivo WINaN_M1_2021-2026.csv --ate 2026-12-09 --saida <pasta>
```

São 1.161 pregões válidos, de 2022-01-14 a 2026-12-08. O custo é de 12,5 pts por ida e
volta.

## Resumo

- **A Parte 1 passou em dois dos três níveis. O WIN varre mais que o acaso.**
  - Quando o preço rompe a máxima ou a mínima dos últimos 30 minutos, ou a do dia, ele
    volta para dentro em até 10 minutos em **61% a 63%** das vezes.
  - No placebo sem memória, a volta acontece em 55% das vezes.
  - A diferença aparece nos 5 anos, com p < 0,0001 depois de Holm.
  - O nível do dia anterior não passou.
- **A Parte 2 não passou, e longe disso.** Entrar a favor da volta perdeu nos três níveis,
  **já antes do custo**: de −8 a −46 pts brutos por operação.
- **Leitura:** a varrida existe, mas a volta acaba rápido. Quem entra quando a barra fecha
  de volta para dentro já chegou tarde. Depois disso, o preço tende levemente a retomar a
  direção do rompimento. Isso combina com o resto do Cardume: no WIN, o que chegou perto
  foram os rompimentos (ROMPE_ANT, NAV), não as reversões.

## Parte 1: rompe e volta, real contra placebo

| Nível | Rompimentos por dia (placebo) | Varridas por dia | Taxa de volta real | Placebo | Diferença | p (Holm) | Anos + | Pavio médio | Passa? |
|---|---|---|---|---|---|---|---|---|---|
| N1_30MIN | 9,8 (11,8) | 6,0 | **60,9%** | 55,4% | **+5,5 p.p.** | < 0,0001 | **5/5** | 129 pts (0,060·A) | **sim** |
| N2_DIA | 3,8 (4,5) | 2,4 | **62,9%** | 55,5% | **+6,2 p.p.** | < 0,0001 | **5/5** | 139 pts (0,065·A) | **sim** |
| N3_ONTEM | 0,9 (0,9) | 0,4 | 46,4% | 43,7% | +1,6 p.p. | 0,31 | 3/5 | 157 pts (0,072·A) | não |

Diferença média por ano, em pontos percentuais:

| Nível | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| N1_30MIN | +5,0 | +8,5 | +5,7 | +4,6 | +3,5 |
| N2_DIA | +3,2 | +9,0 | +6,6 | +6,1 | +6,0 |
| N3_ONTEM | −0,3 | +4,1 | −1,8 | +1,2 | +4,8 |

**Ressalva.** O placebo embaralha a ordem dos minutos. Com isso, ele destrói duas coisas
ao mesmo tempo:

- a memória do preço perto dos níveis, que é a hipótese;
- o agrupamento da volatilidade dentro do dia: minutos agitados juntos, calmos juntos.

Parte da diferença pode vir do segundo efeito. O dado real tem menos rompimentos que o
placebo (9,8 contra 11,8 por dia), o que é coerente com isso. O estudo mostra que o WIN
volta mais que um preço sem memória depois de romper extremos recentes. Ele **não**
prova que a causa sejam os stops naquele nível. Os ticks gravados desde dezembro
permitirão separar os dois efeitos no futuro.

## Parte 2: entrar a favor da volta

| Regra | Ops | Bruto/op | Líquido/op | Stop médio | Acerto | Payoff | Fator de lucro | Total R$ | Pior rebaixamento R$ | Maior seq. de perdas | p (Holm) | vs aleatório | Anos + | Passa? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| V1_30MIN | 2.447 | −8,2 | −20,7 | 535 pts | 38,0% | 1,52 | 0,93 | −10.151 | 16.126 | 18 | 1,00 | 0,85 | 2/5 | não |
| V2_DIA | 1.713 | −26,6 | −39,1 | 528 pts | 36,7% | 1,51 | 0,87 | −13.406 | 17.349 | 16 | 1,00 | 0,94 | 1/5 | não |
| V3_ONTEM | 476 | −46,0 | −58,5 | 541 pts | 34,2% | 1,59 | 0,83 | −5.572 | 7.213 | 10 | 1,00 | 0,95 | 1/5 | não |

Resultado líquido por ano, em R$ (1 contrato):

| Regra | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|
| V1_30MIN | +91 | −3.616 | −5.269 | −2.506 | +1.148 |
| V2_DIA | −1.210 | −3.471 | −4.882 | −4.329 | +485 |
| V3_ONTEM | −1.350 | −1.398 | +308 | −585 | −2.547 |

O DSR com N = 37 ficou em 0,00 nas três regras.

## Conclusão

1. **A sua observação está nos dados.** Depois de romper a máxima ou a mínima recente, o
   WIN volta para dentro mais vezes que o acaso, todo ano. Um stop colocado logo além
   desses extremos é executado e, em 6 de cada 10 vezes, o preço volta.
2. **Não dá para ganhar entrando na volta** com barras de 1 minuto e entrada a mercado. A
   volta já aconteceu quando a barra fecha. Depois dela, o preço tende a seguir a direção
   do rompimento, e as três regras perderam antes do custo.
3. **Pelo pré-registro, a varrida vira filtro**, e cabem duas regras de projeto:
   - **Não colocar stop logo além de um extremo recente.** Ele fica no lugar mais
     varrido. Isso reforça o stop mínimo de 0,25·A do estudo de gestão, que fica bem
     além do pavio típico de 0,06·A.
   - **Não entrar em rompimento logo no primeiro toque do extremo,** porque 6 em 10
     voltam. As estratégias de rompimento que chegaram perto, ROMPE_ANT e NAV, usam
     níveis de outro tipo, do dia anterior e de faixa ao longo do dia.

   Testar essas regras como melhoria de uma estratégia exigiria um estudo próprio, com
   dados novos.
4. Nenhuma regra entra no acompanhamento à frente.

Arquivos gerados (fora do repositório): `varrida_parte_1.csv`,
`varrida_parte_1_diario.csv`, `varrida_parte_2.csv` e um CSV de operações por regra.
