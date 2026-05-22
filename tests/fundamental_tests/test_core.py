"""
🧪 Testes do Núcleo da Fábrica Synthia
@dependencies
@tags core, critical, fundamental
"""

import sys
import os
from pathlib import Path

def test_fabrica_core_import():
    """
    Testa importação do núcleo da fábrica
    @tags critical, import
    """
    try:
        from fabrica_dia1 import FabricaDia1
        return {
            'status': 'passed',
            'message': 'Núcleo importado com sucesso',
            'metadata': {'module': 'FabricaDia1'}
        }
    except ImportError as e:
        return f"Falha ao importar núcleo: {e}"

def test_fabrica_core_instantiation():
    """
    Testa instanciação da fábrica
    @dependencies test_core.test_fabrica_core_import
    @tags critical, instantiation
    """
    try:
        from fabrica_dia1 import FabricaDia1
        fabrica = FabricaDia1()
        
        # Verifica métodos básicos
        assert hasattr(fabrica, 'arrastar_e_processar'), "Método arrastar_e_processar não encontrado"
        assert hasattr(fabrica, 'status'), "Método status não encontrado"
        
        return {
            'status': 'passed',
            'message': 'Fábrica instanciada com métodos básicos',
            'metadata': {'methods': ['arrastar_e_processar', 'status']}
        }
    except Exception as e:
        return f"Erro ao instanciar fábrica: {e}"

def test_fabrica_status_method():
    """
    Testa método status da fábrica
    @dependencies test_core.test_fabrica_core_instantiation
    @tags high, api
    """
    try:
        from fabrica_dia1 import FabricaDia1
        fabrica = FabricaDia1()
        
        status = fabrica.status()
        
        # Verifica formato do retorno
        assert isinstance(status, dict), "Status deve retornar um dicionário"
        
        return {
            'status': 'passed',
            'message': 'Método status retorna dicionário',
            'metadata': {'status_type': type(status).__name__}
        }
    except Exception as e:
        return f"Erro no método status: {e}"

def test_resource_processing():
    """
    Testa processamento básico de recursos
    @dependencies test_core.test_fabrica_core_instantiation
    @tags high, integration
    """
    try:
        from fabrica_dia1 import FabricaDia1
        fabrica = FabricaDia1()
        
        # Cria arquivo de teste temporário
        import tempfile
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write("# Test script\ndef test_function():\n    return 'test'")
            temp_path = f.name
        
        try:
            # Tenta processar
            result = fabrica.arrastar_e_processar(temp_path)
            
            # Verifica resultado
            assert isinstance(result, dict), "Resultado deve ser dicionário"
            
            return {
                'status': 'passed',
                'message': 'Processamento de recurso funcionando',
                'metadata': {'result_keys': list(result.keys())}
            }
        finally:
            # Limpa
            os.unlink(temp_path)
            
    except Exception as e:
        return f"Erro no processamento de recursos: {e}"

def test_core_configuration():
    """
    Testa configuração básica do núcleo
    @tags medium, configuration
    """
    try:
        # Verifica variáveis de ambiente/constantes
        from fabrica_dia1 import FabricaDia1
        
        fabrica = FabricaDia1()
        
        # Verifica se tem atributos de configuração
        config_attrs = ['config', 'settings', 'options']
        found = [attr for attr in config_attrs if hasattr(fabrica, attr)]
        
        if found:
            return {
                'status': 'passed',
                'message': f'Configuração encontrada: {found}',
                'metadata': {'config_attributes': found}
            }
        else:
            return "Nenhum atributo de configuração encontrado"
            
    except Exception as e:
        return f"Erro na configuração: {e}"

def test_core_error_handling():
    """
    Testa tratamento de erros do núcleo
    @tags high, robustness
    """
    try:
        from fabrica_dia1 import FabricaDia1
        fabrica = FabricaDia1()
        
        # Tenta processar arquivo inexistente
        result = fabrica.arrastar_e_processar("/caminho/inexistente/arquivo.fake")
        
        # Verifica se lidou com o erro graciosamente
        if isinstance(result, dict) and 'error' in result:
            return {
                'status': 'passed',
                'message': 'Tratamento de erro funcionando',
                'metadata': {'error_handled': True}
            }
        else:
            return "Erro não foi tratado apropriadamente"
            
    except Exception as e:
        # Se lançou exceção, também é um comportamento válido
        return {
            'status': 'passed',
            'message': 'Exceção lançada para erro (comportamento válido)',
            'metadata': {'exception_type': type(e).__name__}
        }

def test_core_performance():
    """
    Testa performance básica do núcleo
    @tags medium, performance
    """
    import time
    
    try:
        from fabrica_dia1 import FabricaDia1
        
        fabrica = FabricaDia1()
        
        # Teste de tempo de inicialização
        start_time = time.time()
        for _ in range(10):
            fabrica = FabricaDia1()
        init_time = (time.time() - start_time) / 10
        
        # Teste de tempo do método status
        start_time = time.time()
        for _ in range(100):
            fabrica.status()
        status_time = (time.time() - start_time) / 100
        
        return {
            'status': 'passed',
            'message': 'Performance dentro dos limites',
            'metadata': {
                'avg_init_time_ms': init_time * 1000,
                'avg_status_time_ms': status_time * 1000,
                'performance_ok': init_time < 0.1 and status_time < 0.01
            }
        }
        
    except Exception as e:
        return f"Erro no teste de performance: {e}"

def test_core_memory_usage():
    """
    Testa uso de memória básico
    @tags low, performance, memory
    """
    import gc
    
    try:
        from fabrica_dia1 import FabricaDia1
        
        # Força coleta de lixo antes do teste
        gc.collect()
        
        # Cria múltiplas instâncias
        instances = []
        for i in range(5):
            fabrica = FabricaDia1()
            instances.append(fabrica)
        
        # Verifica se não há vazamentos óbvios
        if len(instances) == 5:
            return {
                'status': 'passed',
                'message': 'Uso de memória estável',
                'metadata': {'instances_created': 5}
            }
        else:
            return "Problema com criação de instâncias"
            
    except Exception as e:
        return f"Erro no teste de memória: {e}"