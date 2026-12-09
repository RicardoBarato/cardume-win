# Como contribuir com o Cardume

Obrigado por querer nadar junto! 🐟

## Regras inegociáveis

1. **Privacidade.** Nunca envie número de conta, login, senha, servidor da corretora,
   extratos, relatórios do MT5 com dados da conta, arquivos `.ini`, `accounts.dat`,
   `.ex5`, nem caminhos da sua máquina. O CI bloqueia os casos mais comuns
   (`scripts/verificar_privacidade.py`), mas a responsabilidade é sua.
2. **Segurança primeiro.** Nenhuma mudança pode enfraquecer os padrões seguros:
   conta real bloqueada por padrão, estratégia padrão `Nenhuma`, stop obrigatório,
   perda máxima diária obrigatória, zeragem por horário.
3. **Estratégia só entra validada.** Uma estratégia nova precisa vir com o relatório do
   [protocolo de validação](docs/VALIDACAO.md): regra pré-registrada, teste contrato a
   contrato com ticks reais, custos realistas, DSR contando todas as variantes, PBO e
   comparação com a estratégia `Aleatoria`.
4. **Sem promessa de resultado.** Não escreva "lucrativo", "garantido", "% ao mês" em
   código, documentação ou PR.

## Fluxo

1. Abra uma *issue* descrevendo o que pretende fazer (bug, melhoria ou estratégia).
2. Faça um *fork* e crie um branch: `feat/nome-curto`, `fix/nome-curto`, `docs/...`.
3. Rode localmente:
   ```powershell
   .\scripts\compilar.ps1                       # 0 erros e 0 avisos
   cd python; pytest                            # testes Python
   python ..\scripts\verificar_privacidade.py   # nada pessoal no commit
   ```
4. Abra o *pull request* preenchendo o modelo.

## Estilo do código MQL5

- **ASCII puro** nos arquivos `.mq5`/`.mqh` (sem acentos): o MetaEditor não trata bem
  UTF-8 sem BOM. Documentação em Markdown pode e deve ter acentos.
- Identificadores e comentários em português; classes com prefixo `C`, structs com `S`,
  enums `ENUM_CARD_*`, funções livres com prefixo `Card`.
- Cada arquivo `.mqh` com guarda `#ifndef CARDUME_..._MQH`.
- Entradas (`input`) com comentário descritivo: é o rótulo que o usuário vê no MT5.
- Nada de horário, valor de ponto ou tick fixo no código — tudo vem do símbolo ou de parâmetro.

## Estilo do código Python

- Python ≥ 3.10, `numpy`/`scipy`/`pandas`. Funções puras e testáveis.
- Toda função estatística nova precisa de teste com dado sintético de comportamento conhecido.
- Cite a referência (artigo, equação) no docstring.

## Estratégias novas

Veja [docs/ESTRATEGIAS.md](docs/ESTRATEGIAS.md). Resumo: herde de `CEstrategia`,
devolva só a direção desejada, registre no enum `ENUM_CARD_ESTRATEGIA` e na fábrica
`CriarEstrategia()` do `Cardume.mq5`.

## Licença das contribuições

Ao contribuir você concorda que sua contribuição é licenciada sob a
[GPL-3.0](LICENSE), a mesma do projeto.
