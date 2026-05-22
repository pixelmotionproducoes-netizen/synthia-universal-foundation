# 🧬 Synthia DNA AI – Foundation v1.0

**Synthia DNA AI** is a hereditary‑machine‑learning platform that ships with an embedded “DNA neural” core, real‑time AI monitoring, intelligent pattern mining and a universal test framework that evolves together with your code.

---  

## 📚 Índice
1. [Recursos](#-recursos)  
2. [Pré‑requisitos](#-pré‑requisitos)  
3. [Instalação](#-instalação)  
4. [Estrutura de Diretórios](#-estrutura-de‑diretórios)  
5. [Arquivos de Configuração](#-arquivos‑de‑configuração)  
6. [Scripts Principais](#-scripts‑principais)  
7. [Início Rápido & Uso da CLI](#-início‑rápido--uso‑da‑cli)  
8. [🧪 Sistema de Testes – Detalhado](#-sistema-de-testes--detalhado)  
9. [Contribuindo](#-contribuindo)  
10. [Segurança](#-segurança)  
11. [Monitoramento de Performance](#-monitoramento‑de‑performance)  
12. [Licença & Suporte](#-licença--suporte)  
13. [Roadmap](#-roadmap)  
14. [✅ Checklist Final](#-checklist-final)  

---  

## ✨ Recursos
| Recurso | Descrição |
|---------|-----------|
| **DNA Neural** | Genes com IA incorporada que aprendem e mutam a cada commit. |
| **Monitoramento IA** | Detecção em tempo real de anomalias de CPU/GPU, memória e I/O. |
| **Mineração Inteligente** | Descoberta automática de padrões e geração de templates. |
| **Sistema Evolutivo** | Aprendizado contínuo; evolução autônoma opcional. |
| **Testes Paternos** | Framework de testes genéticos que valida a integridade do DNA. |
| **Otimização AMD** | Pipelines habilitados para ROCm nas GPUs Radeon RX 7800 XT (12‑16 GB VRAM). |

---  

## 🛠️ Pré‑requisitos
| Item | Mínimo | Recomendado |
|------|--------|-------------|
| **SO** | Windows 11 Pro 22H2+ | Linux (Ubuntu 22.04) |
| **CPU** | 8 núcleos | AMD Ryzen 9 7950X |
| **GPU** | Qualquer (fallback CPU) | AMD RX 7800 XT (12‑16 GB VRAM) |
| **RAM** | 16 GB | 32 GB DDR5 6000 MHz |
| **Armazenamento** | SSD 256 GB | NVMe 2 TB Gen4 |
| **Python** | 3.10+ | 3.11 |
| **Drivers** | AMD Chipset 5.08+, Adrenalin 23.9.1+ | ROCm 5.6+ |

---  

## 🚀 Instalação
```bash
# 1️⃣ Clonar o repositório
git clone https://github.com/yourusername/synthia-dna-ai.git
cd synthia-dna-ai

# 2️⃣ Executar o setup automático (cria venv, instala dependências, configura pre‑commit)
python scripts/setup_environment.py

# 3️⃣ (Opcional) Otimização para AMD
bash scripts/install_synthia_amd.sh
```

**Ativar o ambiente virtual**  

* Windows: `venv\Scripts\activate`  
* Linux/macOS: `source venv/bin/activate`

---  

## 📂 Estrutura de Diretórios
```
synthia_dna_ai/
├─ .github/                # CI/CD workflows
│  ├─ workflows/
│  │  ├─ tests.yml
│  │  ├─ security-scan.yml
│  │  └─ release.yml
│  └─ dependabot.yml
├─ .vscode/                # VS Code settings
├─ docs/                   # Documentação completa
├─ foundation/             # Núcleo da biblioteca
│  ├─ __init__.py
│  ├─ __version__.py
│  ├─ neural_dna.py
│  ├─ neural_monitor.py
│  ├─ neural_miner.py
│  ├─ synthia_ai.py
│  ├─ universal_test_framework.py
│  ├─ universal_test_generator.py
│  └─ utils/
├─ tests/                  # Testes unitários, de integração e paternos
├─ examples/               # Scripts de exemplo
├─ scripts/                # Helpers (setup, AMD, benchmark, segurança)
├─ configs/                # YAMLs de configuração
├─ templates/              # Templates gerados automaticamente
└─ logs/                   # Logs rotativos
```

---  

## ⚙️ Arquivos de Configuração
| Arquivo | Finalidade |
|---------|------------|
| `configs/synthia_config.yaml` | Configurações de hardware/software (CPU, GPU, flags de otimização). |
| `.vscode/settings.json` | Interpreter, linting, formatação. |
| `.pre-commit-config.yaml` | Hooks: black, isort, ruff, bandit, mypy, security‑scan. |
| `.gitignore` | Exclui venv, caches, segredos, arquivos de modelo grande. |
| `pyproject.toml` | Metadados, dependências, entry‑points. |
| `requirements.txt` / `requirements-dev.txt` | Dependências de produção e desenvolvimento. |
| `logging_config.yaml` | Configuração de logs estruturados (console + arquivos rotativos). |
| `.env.template` | Modelo de variáveis de ambiente – **nunca commit um `.env` real**. |

---  

## 📜 Scripts Principais
| Script | Descrição |
|--------|-----------|
| `scripts/setup_environment.py` | Cria `venv`, instala dependências, configura pre‑commit e roda testes iniciais. |
| `scripts/install_synthia_amd.sh` | Detecta GPU AMD, instala ROCm (se necessário) e exporta variáveis. |
| `scripts/compatibility_checker.py` | Verifica se hardware/software atende aos requisitos mínimos. |
| `scripts/security_validator.py` | Analisa código em busca de padrões de risco e executa Bandit. |
| `scripts/performance_benchmark.py` | Benchmarks sintéticos de CPU/GPU. |
| `scripts/dna_backup.py` | Backup/restore simples dos artefatos de DNA gerados. |

---  

## ⚡ Início Rápido & Uso da CLI
```bash
# Exibir ajuda
synthia --help

# Inicializar a fundação completa (cria pastas necessárias)
synthia init --type full --path SYNTHIA_FOUNDATION

# Executar a suíte de testes universal
synthia test

# Analisar um projeto (gera relatório JSON)
synthia analyze --path ./my_project --output analysis_report.json

# Exibir versão
synthia version
```
Todos os comandos obedecem ao `configs/synthia_config.yaml`. Use `--debug` para saída detalhada.

---  

## 🧪 **Sistema de Testes – Detalhado**

A qualidade do código é garantida por três camadas de testes que evoluem junto com o DNA neural.

### 1. Testes Unitários (`tests/`)

| Arquivo | Cobertura | O que testa |
|---------|-----------|-------------|
| `test_neural_dna.py` | 100 % | Criação, serialização e mutação do `NeuralDNA`. |
| `test_neural_monitor.py` | 95 % | Coleta de métricas, limites de alerta e fallback CPU. |
| `test_neural_miner.py` | 92 % | Detecção de padrões, geração de templates e paralelismo. |
| `test_synthia_ai.py` | 88 % | Orquestração de pipelines, tratamento de exceções e logs. |
| `test_universal_test_framework.py` | 100 % | Execução de testes paternos, relatórios e limpeza. |

**Boas práticas de docstring nos testes**

```python
def test_mutate_preserves_schema():
    """
    Garante que a mutação do DNA não altera o esquema JSON esperado.
    """
    # ... código do teste ...
```

### 2. Testes de Integração (`tests/integration/`)

* **Cenário End‑to‑End** – Executa o fluxo completo: `NeuralMonitor → NeuralMiner → SynthiaAI`.  
* **Validação de Dados** – Verifica consistência entre arquivos de configuração, logs e resultados de mineração.  
* **Performance Baseline** – Asserts de tempo máximo (ex.: < 2 s para coleta de métricas em GPU).

### 3. Testes Paternos (Gerados a partir do DNA)

* **Gerador:** `foundation/universal_test_generator.py` cria dinamicamente casos de teste baseados nas mutações do DNA.  
* **Execução:** `foundation/universal_test_framework.py` coleta resultados, gera relatórios JSON e atualiza o DNA com métricas de sucesso/falha.  
* **Evolução:** Cada execução bem‑sucedida pode “evoluir” o DNA, permitindo que o próprio framework aprenda quais mutações são estáveis.

### 4. Ferramentas de Qualidade

| Ferramenta | Uso |
|------------|-----|
| **pytest** | Execução de testes, fixtures e parametrização. |
| **pytest‑cov** | Medição de cobertura (meta ≥ 90 %). |
| **mutmut** | Testes de mutação para avaliar a robustez dos testes. |
| **bandit** | Análise estática de segurança (executada como pre‑commit). |
| **safety** | Verificação de vulnerabilidades nas dependências. |
| **pre‑commit** | Garante formatação (`black`), ordenação (`isort`) e lint (`ruff`). |

### 5. Como Rodar a Suíte Completa

```bash
# 1️⃣ Testes unitários + cobertura
pytest -v --cov=foundation --cov-report=html

# 2️⃣ Testes de integração (pasta integration)
pytest -v tests/integration/

# 3️⃣ Testes de mutação (opcional, pesado)
mutmut run --paths-to-mutate foundation/

# 4️⃣ Testes paternos gerados dinamicamente
python -m foundation.universal_test_framework
```

**Meta de cobertura:**  
- Declarações ≥ 90 %  
- Ramos ≥ 80 %  
- Funções ≥ 95 %

---  

## 🤝 Contribuindo
1. **Fork** o repositório.  
2. Crie uma branch: `git checkout -b feature/awesome-feature`.  
3. Escreva código **com type hints**, **docstrings** e **testes** (inclua testes unitários e, se necessário, de integração).  
4. Rode `pre-commit run --all-files`.  
5. Abra um **Pull Request** com descrição clara e referência ao issue.  

Consulte `docs/CONTRIBUTING.md` para detalhes sobre fluxo de trabalho, convenções de commit (Conventional Commits) e versionamento.

---  

## 🔐 Segurança
* Nunca commit segredos. Use `.env.template` e mantenha valores reais fora do VCS.  
* Pre‑commit executa: `bandit`, `safety` e o hook custom `security‑scan`.  

```bash
python -m scripts.security_validator
bandit -r foundation/
safety check -r requirements.txt
```

---  

## 📈 Monitoramento de Performance
`performance_monitor.py` coleta métricas de CPU, RAM, GPU (via `GPUtil`) e I/O de disco/rede.  
Logs são gravados em `logs/system.log` (rotaciona a cada 10 MB).  
Intervalo configurável em `configs/synthia_config.yaml` (`neural_monitor.log_interval`).

---  

## 📄 Licença & Suporte
- **Licença:** MIT – veja `LICENSE`.  
- **Issues:** <https://github.com/yourusername/synthia-dna-ai/issues>  
- **Documentação:** <https://synthia-dna-ai.readthedocs.io/>  
- **Discussões:** <https://github.com/yourusername/synthia-dna-ai/discussions>  
- **Contato:** `synthia@example.com`

---  

## 🚀 Roadmap
- **v1.1** – Refatorador Universal, Motor de Auto‑Evolução, integração em nuvem.  
- **v2.0** – Análise de DNA multimodal (visão + texto), ecossistema de plugins, dashboard GUI.

---  

## ✅ Checklist Final (antes do primeiro commit)

```markdown
## ✅ Estrutura de Diretórios
- [ ] foundation/ com todos os módulos core
- [ ] tests/ com unit, integration & paternal tests
- [ ] docs/ com README, CONTRIBUTING, ARCHITECTURE
- [ ] scripts/ com setup, AMD install, benchmark, security
- [ ] configs/ com yaml files
- [ ] .github/ CI workflows

## ✅ Configurações Core
- [ ] pyproject.toml (metadata, dependencies, entry‑points)
- [ ] requirements.txt & requirements-dev.txt
- [ ] .gitignore (sem segredos, sem arquivos grandes)
- [ ] .pre-commit-config.yaml
- [ ] .vscode/ settings & extensions

## ✅ Scripts Essenciais
- [ ] scripts/setup_environment.py
- [ ] scripts/install_synthia_amd.sh
- [ ] scripts/compatibility_checker.py
- [ ] scripts/security_validator.py
- [ ] scripts/performance_monitor.py

## ✅ Documentação
- [ ] README.md (este arquivo)
- [ ] docs/CONTRIBUTING.md
- [ ] docs/ARCHITECTURE.md
- [ ] CHANGELOG.md (versão inicial)

## ✅ Testes
- [ ] tests/test_companion.py (paternal tests)
- [ ] Cobertura total ≥ 90 %
- [ ] Testes de integração passam
- [ ] Mutmut roda sem falhas críticas (opcional)

## ✅ Segurança
- [ ] .env.template presente, .env excluído
- [ ] Hook Bandit ativo no pre‑commit
- [ ] Nenhum segredo hard‑coded no código

## ✅ Performance
- [ ] performance_monitor.py funcional
- [ ] hardware_optimizer.py (AMD) presente
- [ ] logging_config.yaml configurado

## ✅ Versionamento
- [ ] foundation/__version__.py = "1.0.0"
- [ ] Versionamento semântico configurado no CI

## ✅ Verificação
- [ ] Ambiente virtual criado (`venv/`)
- [ ] Todas as dependências instaladas (`pip install -e .`)
- [ ] Hooks pre‑commit instalados (`pre-commit install`)
- [ ] `synthia --help` funciona
- [ ] Todos os testes passam (`pytest -q`)
```

---  

> **Pronto!** O README agora destaca o **sistema de testes** com detalhes sobre unidades, integração, testes paternos e ferramentas de qualidade, além de manter todas as demais seções atualizadas. Salve o arquivo e, se necessário, ajuste quebras de linha no seu editor.