"""
🧪 Pacote de Testes Fundamentais da Fábrica Synthia

Este pacote contém todos os testes fundamentais para validação
da arquitetura e funcionalidades da Synthia.
"""

__version__ = "1.0.0"
__author__ = "Synthia Development Team"
__description__ = "Testes fundamentais para a Fábrica Synthia"

# Exporta componentes principais
from .test_runner import (
    SynthiaTestRunner,
    TestStatus,
    TestPriority,
    TestResult,
    ModuleTestReport,
    run_tests_cli
)

# Lista de módulos de teste disponíveis
TEST_MODULES = [
    'test_core',
    'test_cli', 
    'test_scanner',
    'test_integration'
]

def get_test_runner() -> SynthiaTestRunner:
    """Retorna uma instância configurada do test runner"""
    runner = SynthiaTestRunner()
    return runner

def run_all_tests(verbose: bool = True) -> dict:
    """
    Executa todos os testes registrados
    
    Args:
        verbose: Se True, mostra output detalhado
        
    Returns:
        Dicionário com resultados dos testes
    """
    runner = get_test_runner()
    return runner.run_tests(verbose=verbose)

def run_module_tests(module_name: str, verbose: bool = True) -> dict:
    """
    Executa testes de um módulo específico
    
    Args:
        module_name: Nome do módulo a testar
        verbose: Se True, mostra output detalhado
        
    Returns:
        Dicionário com resultados do módulo
    """
    runner = get_test_runner()
    return runner.run_tests(modules=[module_name], verbose=verbose)

# Funções de utilidade
def print_test_summary(results: dict):
    """Imprime resumo dos resultados de teste"""
    if not results:
        print("📭 Nenhum resultado para mostrar")
        return
    
    totals = results.get('totals', {})
    health = results.get('health_scores', {}).get('overall', 0)
    
    print(f"\n📋 RESUMO DE TESTES")
    print(f"{'='*40}")
    print(f"🏥 Saúde Geral: {health}%")
    print(f"📊 Estatísticas:")
    print(f"  ✅ Passaram: {totals.get('passed', 0)}")
    print(f"  ❌ Falharam: {totals.get('failed', 0)}")
    print(f"  ⚠️  Erros: {totals.get('error', 0)}")
    print(f"  ⏭️  Pulados: {totals.get('skipped', 0)}")
    print(f"  📦 Total: {totals.get('tests', 0)}")

# Inicialização do pacote
print(f"🧪 Testes Fundamentais da Synthia v{__version__} carregados")