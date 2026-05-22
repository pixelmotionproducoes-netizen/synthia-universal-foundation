.PHONY: test lint format security docs clean

# -------------------------------------------------
# Desenvolvimento
# -------------------------------------------------
install:
    # Instala as dependências de desenvolvimento e o próprio projeto em modo editável
    pip install -r requirements-dev.txt
    pip install -e .

# -------------------------------------------------
# Testes
# -------------------------------------------------
test:
    # Executa os testes com cobertura e gera um relatório HTML
    pytest -v --cov=foundation --cov-report=html

test-ci:
    # Executa os testes para CI:
    #   - cobertura em XML (coverage.xml)
    #   - relatório JUnit (test-results.xml)
    pytest --cov=foundation --cov-report=xml --junitxml=test-results.xml

# -------------------------------------------------
# Lint / Formatação
# -------------------------------------------------
lint:
    black --check --diff .
    isort --check-only .
    ruff check .
    mypy foundation/

format:
    black .
    isort .

# -------------------------------------------------
# Segurança
# -------------------------------------------------
security:
    bandit -r foundation/
    safety check -r requirements.txt

# -------------------------------------------------
# CI/CD local (combina lint, security e testes)
# -------------------------------------------------
ci-local: lint security test

# -------------------------------------------------
# Documentação
# -------------------------------------------------
docs:
    # Gera a documentação HTML (Sphinx) dentro da pasta docs/_build/html
    cd docs && make html

# -------------------------------------------------
# Limpeza
# -------------------------------------------------
clean:
    # Remove caches, arquivos compilados, diretórios temporários etc.
    find . -type d -name "__pycache__" -exec rm -rf {} +
    find . -type f -name "*.pyc" -delete
    find . -type f -name "*.pyo" -delete
    find . -type f -name "*.pyd" -delete
    find . -type f -name ".coverage" -delete
    find . -type d -name "*.egg-info" -exec rm -rf {} +
    find . -type d -name "*.egg" -exec rm -rf {} +
    rm -rf build/ dist/ .pytest_cache/ .mypy_cache/ .ruff_cache/
    rm -rf htmlcov/ coverage.xml test-results.xml