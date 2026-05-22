#!/usr/bin/env python3
"""
📁 Listador Ultra Simples
Apenas lista tudo que tem na pasta
"""

import os
import sys
from pathlib import Path


def listar_tudo(pasta):
    print(f"\n📂 CONTEÚDO DE: {pasta}")
    print("=" * 50)

    for root, dirs, files in os.walk(pasta):
        nivel = root.replace(pasta, "").count(os.sep)
        indent = "  " * nivel

        # Diretório atual
        print(f"{indent}📁 {os.path.basename(root) or pasta}/")

        # Arquivos neste diretório
        sub_indent = "  " * (nivel + 1)
        for file in sorted(files):
            caminho = Path(root) / file
            try:
                tamanho = caminho.stat().st_size
                print(f"{sub_indent}📄 {file} ({tamanho} bytes)")
            except:
                print(f"{sub_indent}📄 {file} (erro)")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        listar_tudo(sys.argv[1])
    else:
        listar_tudo(".")
