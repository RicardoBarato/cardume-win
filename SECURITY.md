# Segurança

## Relatando uma vulnerabilidade ou bug perigoso

Se você encontrou algo que pode **fazer o robô operar quando não deveria** (ignorar o
bloqueio de conta real, o kill switch, o stop obrigatório ou a zeragem), ou que vaza
dados da conta, **não abra uma issue pública**. Use *Security → Report a vulnerability*
neste repositório (GitHub Security Advisories).

## Protegendo seus dados

O Cardume grava arquivos apenas em `<pasta de dados>\MQL5\Files\Cardume\` (e, no tester, na pasta do agente). Esses arquivos
(diário de negócios, ticks, book, otimizações) **são seus** e não devem ir para o
repositório. Antes de qualquer commit:

```powershell
python scripts/verificar_privacidade.py
```

Nunca versionar: `config\accounts.dat`, `config\servers.dat`, `*.ini` do terminal,
relatórios do Strategy Tester com número de conta, `.ex5`, `.set` com seus parâmetros
de produção, prints com saldo/conta.
