"""
📁 Configuração do pytest para os testes da Synthia
"""

import sys
import os
from pathlib import Path

# Adiciona o diretório raiz ao path
root_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(root_dir))

# Configurações do pytest
def pytest_configure(config):
    """Configuração do pytest"""
    config.option.verbose = 1
    config.option.capture = "no"  # Mostra output dos testes
    config.option.tbstyle = "short"

# Fixtures comuns
import pytest

@pytest.fixture
def temp_test_dir(tmp_path):
    """Cria diretório temporário para testes"""
    test_dir = tmp_path / "test_synthia"
    test_dir.mkdir()
    
    # Cria alguns arquivos de teste
    (test_dir / "test_script.py").write_text("# Test script\nprint('test')")
    (test_dir / "config.json").write_text('{"test": true}')
    (test_dir / "readme.md").write_text("# Test Project")
    
    return test_dir

@pytest.fixture
def mock_fabrica():
    """Mock da fábrica para testes"""
    class MockFabrica:
        def __init__(self):
            self.resources = {}
        
        def arrastar_e_processar(self, path):
            return {
                'status': 'integrado',
                'id': f'mock_{Path(path).name}',
                'path': path
            }
        
        def status(self):
            return self.resources
    
    return MockFabrica()

@pytest.fixture
def sample_cli_commands():
    """Comandos CLI de exemplo para testes"""
    return [
        "synthia resource list",
        "synthia dashboard show",
        "synthia integrate auto .",
        "synthia system status"
    ]

# Hooks
def pytest_sessionstart(session):
    """Executado no início da sessão de testes"""
    print(f"\n🏭 Iniciando testes da Fábrica Synthia")
    print(f"📁 Diretório: {root_dir}")

def pytest_sessionfinish(session, exitstatus):
    """Executado no fim da sessão de testes"""
    print(f"\n🏁 Testes finalizados com status: {exitstatus}")
    
    # Gera relatório resumido
    if hasattr(session, 'testscollected'):
        print(f"📊 Testes executados: {session.testscollected}")
    
    if exitstatus == 0:
        print("✅ Todos os testes passaram!")
    else:
        print("❌ Alguns testes falharam")

# Configuração de marcadores
def pytest_collection_modifyitems(config, items):
    """Modifica a coleção de itens de teste"""
    # Marca testes lentos
    for item in items:
        if 'slow' in item.nodeid:
            item.add_marker(pytest.mark.slow)
        
        # Marca testes que precisam de internet
        if any(word in item.nodeid for word in ['api', 'http', 'network']):
            item.add_marker(pytest.mark.network)

# Opções customizadas
def pytest_addoption(parser):
    """Adiciona opções customizadas ao pytest"""
    parser.addoption(
        "--run-slow",
        action="store_true",
        default=False,
        help="Executar testes marcados como lentos"
    )
    
    parser.addoption(
        "--integration",
        action="store_true",
        default=False,
        help="Executar testes de integração"
    )

# Filtro de testes baseado em opções
def pytest_runtest_setup(item):
    """Configuração antes de cada teste"""
    # Pula testes lentos se não solicitado
    if 'slow' in item.keywords and not item.config.getoption("--run-slow"):
        pytest.skip("Teste lento - use --run-slow para executar")
    
    # Pula testes de integração se não solicitado
    if 'integration' in item.keywords and not item.config.getoption("--integration"):
        pytest.skip("Teste de integração - use --integration para executar")