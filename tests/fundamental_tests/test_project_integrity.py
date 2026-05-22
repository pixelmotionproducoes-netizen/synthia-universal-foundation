import os
import pathlib
import json
import sys
import subprocess

import pytest

# ----------------------------------------------------------------------
# Configurações do checklist – ajuste se necessário
# ----------------------------------------------------------------------
REQUIRED_DIRS = [
    "foundation",
    "tests",
    "docs",
    "scripts",
    "configs",
    ".github/workflows",
    "templates",
    "logs",
]

REQUIRED_FILES = [
    "README.md",
    "pyproject.toml",
    "requirements.txt",
    "requirements-dev.txt",
    ".gitignore",
    ".pre-commit-config.yaml",
    ".vscode/settings.json",
    "configs/synthia_config.yaml",
    "foundation/__init__.py",
    "foundation/__version__.py",
    "foundation/universal_test_framework.py",
    "foundation/universal_test_generator.py",
    "scripts/setup_environment.py",
    "scripts/compatibility_checker.py",
    "scripts/security_validator.py",
    "scripts/performance_benchmark.py",
]

OPTIONAL_FILES = [
    ".github/workflows/tests.yml",
    ".github/workflows/security-scan.yml",
    ".github/workflows/release.yml",
]

# ----------------------------------------------------------------------
# Funções auxiliares
# ----------------------------------------------------------------------
def _relative(path: pathlib.Path) -> str:
    return str(path.relative_to(path.cwd()))


def _collect_missing(root: pathlib.Path):
    missing_dirs = [d for d in REQUIRED_DIRS if not (root / d).is_dir()]
    missing_files = [f for f in REQUIRED_FILES if not (root / f).is_file()]
    return missing_dirs, missing_files


def _run_coverage():
    """Roda pytest‑cov e devolve a porcentagem de cobertura total."""
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "--cov=foundation", "--cov-report=json"],
        cwd=os.getcwd(),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None

    cov_file = pathlib.Path(".coverage.json")
    if not cov_file.is_file():
        return None

    data = json.loads(cov_file.read_text())
    return data.get("totals", {}).get("percent_covered", 0.0)


# ----------------------------------------------------------------------
# Teste principal
# ----------------------------------------------------------------------
def test_project_integrity():
    """
    Verifica se a estrutura do repositório está completa e se a cobertura
    de testes está acima do limiar (90 %).
    """
    root = pathlib.Path.cwd()

    missing_dirs, missing_files = _collect_missing(root)

    messages = []
    if missing_dirs:
        messages.append(f"Diretórios ausentes: {', '.join(missing_dirs)}")
    if missing_files:
        messages.append(f"Arquivos ausentes: {', '.join(missing_files)}")

    # Avisos opcionais (não falham o teste)
    missing_optionals = [f for f in OPTIONAL_FILES if not (root / f).is_file()]
    if missing_optionals:
        messages.append(
            f"Arquivos opcionais não encontrados (não crítico): {', '.join(missing_optionals)}"
        )

    # Cobertura de testes
    coverage = _run_coverage()
    if coverage is None:
        messages.append(
            "Não foi possível calcular a cobertura (pytest falhou ou relatório ausente)."
        )
    elif coverage < 90.0:
        messages.append(f"Cobertura insuficiente: {coverage:.1f}% (< 90%).")

    if messages:
        pytest.fail("\n".join(messages))
    else:
        print(f"\n✅ Estrutura completa e cobertura de testes: {coverage:.1f}%")