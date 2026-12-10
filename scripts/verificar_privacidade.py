#!/usr/bin/env python3
"""Barreira de privacidade: falha se o repositorio contem algo pessoal.

Verifica os arquivos versionados (git ls-files) ou, com --todos, todos os
arquivos da arvore. Roda no CI e deve rodar antes de cada commit:

    python scripts/verificar_privacidade.py

Bloqueia:
- extensoes que nunca devem ir para o repositorio (.ex5, .ini, .dat, .hcc, ...);
  excecao: exemplos .ini do testador em config-tester/, sem login nem servidor
- arquivos de dados gerados pelo Cardume (ticks_*.csv, book_*.csv, negocios_*.csv, ...)
- caminhos de usuario do Windows (C:\\Users\\<nome>), chaves de login/senha do MT5,
  numeros de conta, e-mails (exceto noreply do GitHub/Anthropic).
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

EXTENSOES_PROIBIDAS = {
    ".ex5", ".ex4", ".ini", ".dat", ".hcc", ".hst", ".tkc", ".srv", ".log", ".set",
    ".pfx", ".pem", ".key", ".env", ".zip", ".7z", ".rar",
}
NOMES_PROIBIDOS = re.compile(
    r"(^|/)(ticks_\d{8}\.csv|book_\d{8}\.csv|negocios_.*\.csv|otimizacao_.*\.csv|diag_flags_.*\.csv"
    r"|accounts\.dat|servers\.dat|terminal\.ini|common\.ini|origin\.txt)$",
    re.IGNORECASE,
)
PADROES = [
    ("caminho de usuario do Windows", re.compile(r"[A-Za-z]:\\+Users\\+(?!<|\.\.\.|Public)[A-Za-z0-9._-]+", re.IGNORECASE)),
    ("login/senha do MT5", re.compile(r"^\s*(Login|Password|InvestorPassword)\s*=\s*\S+", re.IGNORECASE | re.MULTILINE)),
    ("numero de conta", re.compile(r"\b(conta|account|login)\s*(n[ºo°.]*|#|:)\s*\d{5,}", re.IGNORECASE)),
    ("e-mail", re.compile(r"[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com|anthropic\.com|example\.com|b3\.com\.br)[A-Za-z0-9.-]+\.[A-Za-z]{2,}")),
    ("token/segredo", re.compile(r"(gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})")),
]
# Exemplos de configuracao do testador podem ser .ini, desde que nao tenham a secao
# [Common] (login, senha, servidor) nem chaves de conta.
PASTA_INI_TESTER = "config-tester/"
INI_PESSOAL = re.compile(r"^\s*(\[Common\]|Server\s*=|Login\s*=|Password\s*=)", re.IGNORECASE | re.MULTILINE)
# Arquivos que explicam os padroes (e portanto os contem como exemplo).
IGNORAR_CONTEUDO = {"scripts/verificar_privacidade.py", "LICENSE"}


def arquivos(todos: bool) -> list[str]:
    if todos:
        return [p.relative_to(RAIZ).as_posix() for p in RAIZ.rglob("*")
                if p.is_file() and ".git" not in p.parts and ".venv" not in p.parts]
    saida = subprocess.run(["git", "ls-files", "-z"], cwd=RAIZ, capture_output=True, check=True)
    return [f for f in saida.stdout.decode("utf-8").split("\0") if f]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--todos", action="store_true", help="verifica todos os arquivos, nao so os versionados")
    a = ap.parse_args()

    problemas = []
    for rel in arquivos(a.todos):
        p = RAIZ / rel
        ini_tester = rel.startswith(PASTA_INI_TESTER) and p.suffix.lower() == ".ini"
        if ini_tester and p.exists():
            bruto = p.read_bytes()
            utf16 = bruto[:2] in (b"\xff\xfe", b"\xfe\xff")   # o MT5 grava .ini em UTF-16
            texto_ini = bruto.decode("utf-16" if utf16 else "utf-8", errors="ignore")
            if INI_PESSOAL.search(texto_ini):
                problemas.append(f"{rel}: configuracao com login/servidor ([Common], Server=, Login=)")
                continue
        if p.suffix.lower() in EXTENSOES_PROIBIDAS and not ini_tester:
            problemas.append(f"{rel}: extensao proibida ({p.suffix})")
            continue
        if NOMES_PROIBIDOS.search(rel):
            problemas.append(f"{rel}: arquivo de dados/configuracao pessoal")
            continue
        if rel in IGNORAR_CONTEUDO or not p.exists() or p.stat().st_size > 5_000_000:
            continue
        try:
            texto = p.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for nome, rx in PADROES:
            m = rx.search(texto)
            if m:
                linha = texto.count("\n", 0, m.start()) + 1
                problemas.append(f"{rel}:{linha}: possivel {nome}: {m.group(0)[:60]!r}")

    if problemas:
        print("PRIVACIDADE: encontrei itens que nao devem ir para o repositorio:\n")
        for pr in problemas:
            print("  -", pr)
        print("\nRemova-os (ou, se for falso positivo, ajuste o arquivo) antes do commit.")
        return 1
    print("Privacidade OK: nada pessoal encontrado.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
