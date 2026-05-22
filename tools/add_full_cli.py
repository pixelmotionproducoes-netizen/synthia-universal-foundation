#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
add_full_cli.py

Execução única que cria:
* pacote Python `synthiav_cli` (CLI completa)
* template HTML
* testes unitários e de integração
* setup.py, Makefile, requirements.txt, Dockerfile
* atualiza README.md (pequena seção)

Este script deve ser rodado na **raiz** do repositório.
"""

import os
import sys
import textwrap
from pathlib import Path

# ---------------------- Helpers ---------------------- #
def write_file(path: Path, content: str):
    """Escreve o conteúdo em `path`, criando diretórios se necessário."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print(f"✅  Criado: {path}")

def append_to_readme(section: str):
    """Adiciona uma breve descrição ao README.md (ou cria se não existir)."""
    readme = Path("README.md")
    if not readme.exists():
        readme.write_text("# SYNTHIAV – CLI\n\n", encoding="utf-8")
    with readme.open("a", encoding="utf-8") as fh:
        fh.write("\n" + section + "\n")
    print("✅  Atualizado README.md")

# ---------------------- Conteúdos ---------------------- #

# 1️⃣ setup.py
setup_py = textwrap.dedent("""\
    # setup.py
    import pathlib
    from setuptools import setup, find_packages

    BASE_DIR = pathlib.Path(__file__).parent

    README = (BASE_DIR / "README.md").read_text(encoding="utf-8")

    setup(
        name="synthiav-cli",
        version="0.1.0",
        description="SYNTHIAV – Command Line Interface for the DNA AI foundation",
        long_description=README,
        long_description_content_type="text/markdown",
        author="Seu Nome",
        author_email="seu@email.com",
        url="https://github.com/seu-usuario/synthia-universal-foundation",
        license="MIT",
        packages=find_packages(include=["synthiav_cli", "synthiav_cli.*"]),
        python_requires=">=3.11",
        install_requires=[
            "click>=8.1",
            "rich>=13.0",
            "jinja2>=3.1",
            "textual>=0.20",   # opcional, pode ser removido
            "ollama",          # opcional – wrapper para LLM
        ],
        entry_points={
            "console_scripts": [
                "synthiav=synthiav_cli.cli:cli",
            ],
        },
        include_package_data=True,
        package_data={"synthiav_cli": ["templates/*.html"]},
        zip_safe=False,
    )
""")
write_file(Path("setup.py"), setup_py)

# 2️⃣ Makefile
makefile = textwrap.dedent("""\
    # Makefile – comandos de desenvolvimento

    .PHONY: install test lint coverage build docker run ui html

    install:
    \t@pip install -e .[dev]

    test:
    \t@pytest -q

    lint:
    \t@flake8 synthiav_cli tests

    coverage:
    \t@pytest --cov=synthiav_cli --cov-report=term-missing

    build:
    \t@python setup.py sdist bdist_wheel

    docker:
    \t@docker build -t synthiav-cli .

    run:
    \t@synthiav --help

    ui:
    \t@synthiav ui

    html:
    \t@synthiav html --output report.html
""")
write_file(Path("Makefile"), makefile)

# 3️⃣ requirements.txt
requirements = textwrap.dedent("""\
    click>=8.1
    rich>=13.0
    jinja2>=3.1
    textual>=0.20   # opcional
    ollama          # opcional
    pytest
    flake8
""")
write_file(Path("requirements.txt"), requirements)

# 4️⃣ Dockerfile
dockerfile = textwrap.dedent("""\
    # Dockerfile – imagem mínima da CLI
    FROM python:3.11-slim

    WORKDIR /app
    COPY . /app

    RUN pip install --no-cache-dir -e .[dev]

    ENTRYPOINT ["synthiav"]
    CMD ["--help"]
""")
write_file(Path("Dockerfile"), dockerfile)

# 5️⃣ templates/report.html
templates_dir = Path("templates")
templates_dir.mkdir(exist_ok=True)
report_html = textwrap.dedent("""\
    <!DOCTYPE html>
    <html lang="pt-BR">
    <head>
        <meta charset="UTF-8">
        <title>SYNTHIAV – DNA Report</title>
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@picocss/pico@1/css/pico.min.css">
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            body { max-width: 960px; margin: auto; padding: 2rem; }
            canvas { max-width: 100%; }
            .summary { margin-bottom: 2rem; }
        </style>
    </head>
    <body>
        <h1>🧬  DNA Report</h1>

        <section class="summary">
            <h2>Sumário</h2>
            <ul>
                <li>Total de projetos: {{ data.projects|length }}</li>
                <li>Total de arquivos: {{ data.projects|map(attribute='metrics.total_files')|sum }}</li>
                <li>Total de linhas: {{ data.projects
