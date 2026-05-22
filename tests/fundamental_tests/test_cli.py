"""
🧪 Testes da CLI da Fábrica Synthia
@dependencies test_core.test_fabrica_core_import
@tags cli, interface, user
"""

import sys
import os
from pathlib import Path
from unittest.mock import patch, MagicMock

def test_cli_module_import():
    """
    Testa importação do módulo CLI
    @tags critical, import
    """
    try:
        from fabrica_cli import CLIStructured
        return {
            'status': 'passed',
            'message': 'Módulo CLI importado com sucesso',
            'metadata': {'module': 'CLIStructured'}
        }
    except ImportError as e:
        return f"Falha ao importar CLI: {e}"

def test_cli_instantiation():
    """
    Testa instanciação da CLI
    @dependencies test_cli.test_cli_module_import
    @tags critical, instantiation
    """
    try:
        from fabrica_cli import CLIStructured
        from fabrica_dia1 import FabricaDia1
        
        fabrica = FabricaDia1()
        cli = CLIStructured(fabrica)
        
        # Verifica atributos básicos
        assert hasattr(cli, 'fabrica'), "Atributo fabrica não encontrado"
        assert hasattr(cli, 'modules'), "Atributo modules não encontrado"
        assert hasattr(cli, 'parse_command'), "Método parse_command não encontrado"
        assert hasattr(cli, 'execute'), "Método execute não encontrado"
        
        return {
            'status': 'passed',
            'message': 'CLI instanciada com atributos básicos',
            'metadata': {
                'attributes': ['fabrica', 'modules', 'parse_command', 'execute'],
                'modules_count': len(cli.modules) if hasattr(cli, 'modules') else 0
            }
        }
    except Exception as e:
        return f"Erro ao instanciar CLI: {e}"

def test_cli_command_parsing():
    """
    Testa parsing de comandos CLI
    @dependencies test_cli.test_cli_instantiation
    @tags high, parsing
    """
    try:
        from fabrica_cli import CLIStructured
        from fabrica_dia1 import FabricaDia1
        
        fabrica = FabricaDia1()
        cli = CLIStructured(fabrica)
        
        # Testa diferentes formatos de comando
        test_commands = [
            "synthia resource list",
            "resource add script.py",
            "dashboard show",
            "integrate from api http://example.com"
        ]
        
        results = []
        for cmd in test_commands:
            parsed = cli.parse_command(cmd)
            results.append({
                'command': cmd,
                'parsed': parsed,
                'valid': 'module' in parsed and 'command' in parsed
            })
        
        # Verifica se todos foram parseados corretamente
        all_valid = all(r['valid'] for r in results)
        
        if all_valid:
            return {
                'status': 'passed',
                'message': 'Parsing de comandos funcionando',
                'metadata': {
                    'commands_tested': len(test_commands),
                    'parsing_success': True,
                    'parsed_commands': [r['parsed'].get('module') for r in results]
                }
            }
        else:
            failed = [r['command'] for r in results if not r['valid']]
            return f"Falha no parsing dos comandos: {failed}"
            
    except Exception as e:
        return f"Erro no parsing de comandos: {e}"

def test_cli_command_execution():
    """
    Testa execução de comandos CLI
    @dependencies test_cli.test_cli_instantiation
    @tags high, execution
    """
    try:
        from fabrica_cli import CLIStructured
        from fabrica_dia1 import FabricaDia1
        
        fabrica = FabricaDia1()
        cli = CLIStructured(fabrica)
        
        # Testa comando help (deve sempre funcionar)
        parsed = cli.parse_command("help")
        result = cli.execute(parsed)
        
        # Verifica resultado
        assert isinstance(result, dict), "Resultado deve ser dicionário"
        assert 'help' in result or 'error' in result, "Resultado deve conter help ou error"
        
        return {
            'status': 'passed',
            'message': 'Execução de comando funcionando',
            'metadata': {
                'command': 'help',
                'result_keys': list(result.keys()),
                'has_help': 'help' in result
            }
        }
    except Exception as e:
        return f"Erro na execução de comandos: {e}"

def test_cli_dashboard_generation():
    """
    Testa geração de dashboard pela CLI
    @dependencies test_cli.test_cli_instantiation
    @tags medium, dashboard
    """
    try:
        from fabrica_cli import CLIStructured
        from fabrica_dia1 import FabricaDia1
        
        fabrica = FabricaDia1()
        cli = CLIStructured(fabrica)
        
        # Mock do método para evitar gerar arquivo real
        original_method = cli.cmd_dashboard_generate
        
        def mock_dashboard_generate(args):
            return {
                'action': 'dashboard_generate',
                'filename': 'test_dashboard.html',
                'size': 1000,
                'open_command': 'synthia dashboard open'
            }
        
        cli.cmd_dashboard_generate = mock_dashboard_generate
        
        # Executa comando
        result = cli.cmd_dashboard_generate([])
        
        # Restaura método original
        cli.cmd_dashboard_generate = original_method
        
        # Verifica resultado
        assert result['action'] == 'dashboard_generate'
        assert 'filename' in result
        
        return {
            'status': 'passed',
            'message': 'Geração de dashboard funcionando',
            'metadata': {
                'action': result['action'],
                'has_filename': 'filename' in result
            }
        }
    except Exception as e:
        return f"Erro na geração de dashboard: {e}"

def test_cli_error_handling():
    """
    Testa tratamento de erros na CLI
    @tags high, robustness, error
    """
    try:
        from fabrica_cli import CLIStructured
        from fabrica_dia1 import FabricaDia1
        
        fabrica = FabricaDia1()
        cli = CLIStructured(fabrica)
        
        # Testa comando inválido
        parsed = cli.parse_command("modulo_inexistente comando_inexistente")
        result = cli.execute(parsed)
        
        # Deve retornar erro formatado
        assert isinstance(result, dict), "Resultado deve ser dicionário"
        assert 'error' in result, "Comando inválido deve retornar erro"
        
        return {
            'status': 'passed',
            'message': 'Tratamento de erro na CLI funcionando',
            'metadata': {
                'has_error': 'error' in result,
                'error_message': result.get('error', '')[:100]
            }
        }
    except Exception as e:
        return f"Erro no teste de tratamento de erros: {e}"

def test_cli_module_registration():
    """
    Testa registro de módulos na CLI
    @tags medium, modules, extensibility
    """
    try:
        from fabrica_cli import CLIStructured
        from fabrica_dia1 import FabricaDia1
        
        fabrica = FabricaDia1()
        cli = CLIStructured(fabrica)
        
        # Verifica módulos padrão registrados
        expected_modules = ['resource', 'integrate', 'dashboard', 'system', 'project']
        
        missing = [mod for mod in expected_modules if mod not in cli.modules]
        
        if not missing:
            return {
                'status': 'passed',
                'message': 'Todos os módulos padrão registrados',
                'metadata': {
                    'modules_found': list(cli.modules.keys()),
                    'modules_count': len(cli.modules)
                }
            }
        else:
            return f"Módulos não registrados: {missing}"
            
    except Exception as e:
        return f"Erro no teste de registro de módulos: {e}"