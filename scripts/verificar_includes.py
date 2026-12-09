"""Confere se todo #include "..." dos fontes MQL5 aponta para um arquivo versionado.

Evita publicar um EA que so compila na maquina de quem fez o commit
(ex.: arquivo esquecido por causa de uma regra do .gitignore).
Uso: python scripts/verificar_includes.py
"""
import re
import subprocess
import sys
from pathlib import PurePosixPath

versionados = set(subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split())
padrao = re.compile(r'^\s*#include\s+"([^"]+)"', re.M)
faltando = []
for arq in sorted(versionados):
    if not arq.endswith((".mq5", ".mqh")):
        continue
    with open(arq, encoding="ascii", errors="replace") as f:
        texto = f.read()
    for inc in padrao.findall(texto):
        alvo = PurePosixPath(arq).parent / inc.replace("\\", "/")
        partes = []
        for p in alvo.parts:
            if p == "..":
                partes.pop()
            elif p != ".":
                partes.append(p)
        caminho = "/".join(partes)
        if caminho not in versionados:
            faltando.append(f"{arq}: #include \"{inc}\" -> {caminho} nao esta no git")

if faltando:
    print("INCLUDES QUEBRADOS:\n  " + "\n  ".join(faltando))
    sys.exit(1)
print("Includes OK: todos os arquivos incluidos estao versionados.")
