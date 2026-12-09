## O que muda

<!-- Descreva a mudanca e o motivo. Referencie a issue: Closes #... -->

## Tipo

- [ ] Correção de bug
- [ ] Melhoria do núcleo / infraestrutura
- [ ] Estratégia ou filtro novo
- [ ] Documentação

## Checklist

- [ ] `.\scripts\compilar.ps1` → 0 erros, 0 avisos
- [ ] `pytest` na pasta `python/` passa
- [ ] `python scripts/verificar_privacidade.py` → OK (sem conta, login, servidor, caminhos pessoais, `.ex5`, `.set`)
- [ ] Nenhum padrão seguro foi enfraquecido (conta real bloqueada, estratégia padrão `Nenhuma`, stop e perda máxima obrigatórios, zeragem)
- [ ] Código MQL5 em ASCII; `input` com comentário descritivo
- [ ] Nada de promessa de resultado no texto

## Se for estratégia/filtro: relatório de validação

<!-- Obrigatorio. Veja docs/VALIDACAO.md -->

- Pré-registro (regra, faixas de parâmetros, holdout):
- Período e contratos testados / custos e slippage usados:
- Nº total de variantes testadas:
- DSR:
- PBO:
- Walk-forward (eficiência):
- Holdout final:
- Monte Carlo (rebaixamento p95, prob. de prejuízo):
- p-valor contra direção aleatória:
