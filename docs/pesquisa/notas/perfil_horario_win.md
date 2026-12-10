# Perfil do WIN ao longo do dia (exploratório)

*Levantamento de 2026-12-10 com a `WIN@N`, de 12/2021 a 12/2026, sem dias de rolagem.
É descritivo: não foi pré-registrado e não vira regra sem um estudo próprio com dados
novos. Script: [scripts/perfil_horario.py](../scripts/perfil_horario.py).*

Hipótese do trader: depois da abertura das ações (10:00) e, mais ainda, depois da
abertura de NY, o mercado pega direção. Na hora do almoço, até depois das 14h, ele
"enrola".

## O que os dados mostram (medianas por meia hora; NY abrindo às 11:30)

| Meia hora | Caminho percorrido (pts) | Deslocamento líquido (pts) | Volume (mil) | Eficiência |
|---|---|---|---|---|
| 09:00 | 1.515 | 325 | 1.234 | 0,24 |
| 10:00 | 1.685 | 270 | 1.621 | 0,19 |
| 10:30 | 1.685 | 270 | 1.602 | 0,19 |
| 11:30 (NY abre) | 1.410 | 220 | 1.220 | 0,18 |
| 12:30 | 975 | 145 | 735 | 0,18 |
| 13:00–15:00 | ~840 | ~125 | ~645 | 0,17 |
| 16:00 | 738 | 105 | 563 | 0,17 |

O caminho percorrido é a soma dos movimentos de 1 min. A eficiência é o deslocamento
líquido dividido pelo caminho: quanto maior, mais "reto" foi o movimento.

- **Atividade:** confirmado com folga. Das 10:00 às 11:30 o WIN anda o dobro do que anda
  das 12:30 às 15:00, com 2,5 vezes o volume. A calmaria do almoço vai das 12:30 até cerca
  de 15:30–16:00, e não só até as 14h.
- **Direção:** quase não muda. A eficiência fica entre 0,17 e 0,19 o dia todo, exceto na
  primeira meia hora (0,24). Depois da abertura, os movimentos são **maiores**, mas não
  muito mais **retos**. No almoço ficam menores e um pouco mais embolados.
- **Continuidade** (correlação entre a meia hora e a hora seguinte): pequena em todos os
  horários (|r| ≤ 0,13). No horário padrão dos EUA, a meia hora da abertura de NY tem leve
  continuação (+0,06) e o almoço, leve reversão (12:00 −0,09; 13:00 −0,13). **No horário de
  verão dos EUA isso não se repete**, o que sugere ruído ou efeito instável.

## Uso possível

Hipótese para um estudo futuro com pré-registro e dados novos: limitar as entradas da
NAV ao período ativo, sem entradas das 12:30 às 15:30. Não muda nada no acompanhamento
em curso.
