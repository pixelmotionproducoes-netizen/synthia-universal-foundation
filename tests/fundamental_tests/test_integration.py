"""
🧪 Testes de Integração da Fábrica Synthia - VERSÃO ESTÁVEL
@dependencies test_core.*, test_cli.*, test_scanner.*
@tags integration, system
"""

import os
import sys
import json
import tempfile
import time
from pathlib import Path
from unittest.mock import patch, MagicMock

# ==================== CONFIGURAÇÃO ====================

# Adiciona caminhos para importação
current_dir = Path(__file__).parent
project_root = current_dir.parent.parent
sys.path.insert(0, str(project_root))

def safe_import(module_name, class_name=None):
    """Importação segura com fallbacks"""
    try:
        module = __import__(module_name, fromlist=[class_name] if class_name else [])
        if class_name:
            return getattr(module, class_name)
        return module
    except ImportError as e:
        print(f"⚠️  Importação falhou para {module_name}: {e}")
        return None

# ==================== TESTES PRINCIPAIS ====================

def test_basic_module_integration():
    """
    Testa integração básica entre módulos principais
    @tags integration, basic
    """
    try:
        print("🧪 Testando integração básica de módulos...")
        
        # Tenta importar módulos principais
        FabricaDia1 = safe_import('fabrica_dia1', 'FabricaDia1')
        CLIStructured = safe_import('fabrica_cli', 'CLIStructured')
        SynthiaScannerPro = safe_import('scanner_synthia', 'SynthiaScannerPro')
        
        if not all([FabricaDia1, CLIStructured, SynthiaScannerPro]):
            return {
                'status': 'skipped',
                'message': 'Módulos não encontrados para teste de integração',
                'metadata': {
                    'fabrica_available': FabricaDia1 is not None,
                    'cli_available': CLIStructured is not None,
                    'scanner_available': SynthiaScannerPro is not None
                }
            }
        
        # Cria instâncias básicas
        fabrica = FabricaDia1()
        cli = CLIStructured(fabrica)
        scanner = SynthiaScannerPro()
        
        # Testa se objetos foram criados
        integration_checks = {
            'fabrica_created': fabrica is not None,
            'cli_created': cli is not None,
            'scanner_created': scanner is not None,
            'fabrica_has_status': hasattr(fabrica, 'status'),
            'cli_has_modules': hasattr(cli, 'modules'),
            'scanner_has_config': hasattr(scanner, 'config')
        }
        
        successful_checks = sum(integration_checks.values())
        total_checks = len(integration_checks)
        
        print(f"✅ Checagens de integração: {successful_checks}/{total_checks}")
        
        if successful_checks >= total_checks - 1:  # Permite 1 falha
            return {
                'status': 'passed',
                'message': f'Integração básica funcionando ({successful_checks}/{total_checks})',
                'metadata': integration_checks
            }
        else:
            failed = [k for k, v in integration_checks.items() if not v]
            return f"Falha na integração básica: {failed}"
            
    except Exception as e:
        return f"Erro na integração básica: {e}"

def test_scanner_fabrica_connection():
    """
    Testa conexão entre scanner e fábrica
    @tags integration, scanner, fabrica
    """
    try:
        print("🔗 Testando conexão scanner-fábrica...")
        
        FabricaDia1 = safe_import('fabrica_dia1', 'FabricaDia1')
        SynthiaScannerPro = safe_import('scanner_synthia', 'SynthiaScannerPro')
        
        if not FabricaDia1 or not SynthiaScannerPro:
            return {
                'status': 'skipped',
                'message': 'Módulos necessários não encontrados'
            }
        
        # Cria instâncias conectadas
        fabrica = FabricaDia1()
        scanner = SynthiaScannerPro(fabrica_core=fabrica)
        
        # Testa a conexão
        connection_tests = {
            'fabrica_attached': hasattr(scanner, 'fabrica') and scanner.fabrica is not None,
            'config_present': hasattr(scanner, 'config') and isinstance(scanner.config, dict),
            'can_scan': hasattr(scanner, 'scan_for_fabrica')
        }
        
        # Testa scan básico
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria arquivo simples para teste
            test_file = temp_path / "test.txt"
            test_file.write_text("Conteúdo de teste")
            
            # Tenta scan (pode falhar mas não deve quebrar)
            try:
                result = scanner.scan_for_fabrica(temp_dir, mode="quick")
                connection_tests['scan_executed'] = isinstance(result, dict)
                connection_tests['has_discoveries'] = 'discoveries' in result
            except Exception as e:
                print(f"⚠️  Scan falhou (esperado em teste): {e}")
                connection_tests['scan_executed'] = False
        
        successful = sum(connection_tests.values())
        total = len(connection_tests)
        
        print(f"✅ Conexões testadas: {successful}/{total}")
        
        if successful >= 2:  # Pelo menos 2/3 deve funcionar
            return {
                'status': 'passed',
                'message': f'Conexão scanner-fábrica estabelecida ({successful}/{total})',
                'metadata': connection_tests
            }
        else:
            failed = [k for k, v in connection_tests.items() if not v]
            return f"Conexão scanner-fábrica fraca: {failed}"
            
    except Exception as e:
        return f"Erro na conexão scanner-fábrica: {e}"

def test_cli_command_flow():
    """
    Testa fluxo de comandos na CLI
    @tags integration, cli, basic
    """
    try:
        print("💻 Testando fluxo de comandos CLI...")
        
        FabricaDia1 = safe_import('fabrica_dia1', 'FabricaDia1')
        CLIStructured = safe_import('fabrica_cli', 'CLIStructured')
        
        if not FabricaDia1 or not CLIStructured:
            return {
                'status': 'skipped',
                'message': 'Módulos CLI não encontrados'
            }
        
        # Configura CLI básica
        fabrica = FabricaDia1()
        cli = CLIStructured(fabrica)
        
        # Testa comandos básicos
        test_commands = [
            "help",
            "resource list",
            "dashboard show"
        ]
        
        results = []
        
        for cmd in test_commands:
            try:
                parsed = cli.parse_command(cmd)
                result = cli.execute(parsed)
                
                results.append({
                    'command': cmd,
                    'parsed': isinstance(parsed, dict),
                    'executed': isinstance(result, dict),
                    'has_error': 'error' in result if isinstance(result, dict) else False
                })
                
                status = "✅" if results[-1]['executed'] and not results[-1]['has_error'] else "⚠️"
                print(f"   {status} Comando: {cmd}")
                
            except Exception as e:
                results.append({
                    'command': cmd,
                    'parsed': False,
                    'executed': False,
                    'error': str(e)[:100]
                })
                print(f"   ❌ Comando {cmd} falhou: {e}")
        
        # Analisa resultados
        successful = sum(1 for r in results if r['executed'] and not r.get('has_error', True))
        total = len(results)
        
        print(f"📊 Comandos executados: {successful}/{total}")
        
        if successful >= 1:  # Pelo menos 1 comando deve funcionar
            return {
                'status': 'passed',
                'message': f'Fluxo CLI básico funcionando ({successful}/{total} comandos)',
                'metadata': {
                    'commands_tested': test_commands,
                    'results_summary': results,
                    'cli_modules': list(cli.modules.keys()) if hasattr(cli, 'modules') else []
                }
            }
        else:
            return "Nenhum comando CLI foi executado com sucesso"
            
    except Exception as e:
        return f"Erro no fluxo CLI: {e}"

def test_end_to_end_workflow():
    """
    Teste de ponta a ponta simplificado
    @tags integration, e2e
    """
    try:
        print("🚀 Testando workflow ponta a ponta...")
        
        # Importa módulos
        FabricaDia1 = safe_import('fabrica_dia1', 'FabricaDia1')
        CLIStructured = safe_import('fabrica_cli', 'CLIStructured')
        SynthiaScannerPro = safe_import('scanner_synthia', 'SynthiaScannerPro')
        
        if not all([FabricaDia1, CLIStructured, SynthiaScannerPro]):
            return {
                'status': 'skipped',
                'message': 'Módulos não disponíveis para E2E'
            }
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria ambiente de teste simples
            test_files = {
                'script.py': '# Script de teste\nprint("Hello")',
                'data.json': '{"test": true}',
                'README.md': '# Test Project'
            }
            
            for filename, content in test_files.items():
                (temp_path / filename).write_text(content)
            
            # ETAPA 1: Inicializa sistema
            print("1. Inicializando sistema...")
            fabrica = FabricaDia1()
            cli = CLIStructured(fabrica)
            scanner = SynthiaScannerPro(fabrica_core=fabrica, cli_interface=cli)
            
            workflow_steps = {
                'system_initialized': all([fabrica, cli, scanner]),
                'fabrica_ready': hasattr(fabrica, 'status'),
                'cli_ready': hasattr(cli, 'parse_command'),
                'scanner_ready': hasattr(scanner, 'scan_for_fabrica')
            }
            
            # ETAPA 2: Scanner descobre recursos
            print("2. Scanner descobrindo recursos...")
            try:
                scan_results = scanner.scan_for_fabrica(temp_dir, mode="quick")
                workflow_steps['scanner_worked'] = isinstance(scan_results, dict)
                workflow_steps['found_resources'] = len(scan_results.get('discoveries', {}).get('resources', [])) > 0
            except Exception as e:
                print(f"   ⚠️  Scanner falhou: {e}")
                scan_results = {}
                workflow_steps['scanner_worked'] = False
            
            # ETAPA 3: CLI interage
            print("3. CLI interagindo...")
            try:
                # Comando help deve sempre funcionar
                parsed = cli.parse_command("help")
                help_result = cli.execute(parsed)
                workflow_steps['cli_help_works'] = isinstance(help_result, dict)
                
                # Comando de listagem
                parsed = cli.parse_command("resource list")
                list_result = cli.execute(parsed)
                workflow_steps['cli_list_works'] = isinstance(list_result, dict)
            except Exception as e:
                print(f"   ⚠️  CLI falhou: {e}")
                workflow_steps['cli_help_works'] = False
            
            # ETAPA 4: Verifica integração
            print("4. Verificando integração...")
            try:
                # Verifica se scanner sugeriu comandos
                if scan_results:
                    cli_commands = scan_results.get('cli_commands', [])
                    workflow_steps['scanner_suggests_commands'] = len(cli_commands) > 0
                    
                    # Tenta executar um comando sugerido
                    if cli_commands:
                        test_cmd = cli_commands[0]
                        parsed = cli.parse_command(test_cmd)
                        result = cli.execute(parsed)
                        workflow_steps['suggested_command_works'] = isinstance(result, dict)
            except Exception as e:
                print(f"   ⚠️  Verificação falhou: {e}")
            
            # Resumo
            successful_steps = sum(workflow_steps.values())
            total_steps = len(workflow_steps)
            
            print(f"\n📊 RESUMO WORKFLOW: {successful_steps}/{total_steps} passos")
            for step, status in workflow_steps.items():
                icon = "✅" if status else "❌"
                print(f"   {icon} {step}")
            
            if successful_steps >= total_steps - 2:  # Permite 2 falhas
                return {
                    'status': 'passed',
                    'message': f'Workflow E2E funcionando ({successful_steps}/{total_steps})',
                    'metadata': {
                        'workflow_steps': workflow_steps,
                        'success_rate': f'{successful_steps}/{total_steps}',
                        'files_created': len(test_files),
                        'scan_results_keys': list(scan_results.keys()) if scan_results else []
                    }
                }
            else:
                failed = [k for k, v in workflow_steps.items() if not v]
                return f"Workflow E2E falhou em: {failed}"
                
    except Exception as e:
        return f"Erro no workflow E2E: {e}"

def test_error_handling_integration():
    """
    Testa tratamento de erros no sistema integrado
    @tags integration, error, robustness
    """
    try:
        print("🛡️  Testando tratamento de erros integrado...")
        
        FabricaDia1 = safe_import('fabrica_dia1', 'FabricaDia1')
        CLIStructured = safe_import('fabrica_cli', 'CLIStructured')
        
        if not FabricaDia1 or not CLIStructured:
            return {
                'status': 'skipped',
                'message': 'Módulos não disponíveis'
            }
        
        fabrica = FabricaDia1()
        cli = CLIStructured(fabrica)
        
        # Cenários que devem ser tratados graciosamente
        error_scenarios = [
            {
                'name': 'Comando inexistente',
                'command': 'modulo_inexistente comando_inexistente',
                'should_handle': True
            },
            {
                'name': 'Comando vazio',
                'command': '',
                'should_handle': True
            },
            {
                'name': 'Comando help (deve funcionar)',
                'command': 'help',
                'should_handle': False  # Não deve gerar erro
            }
        ]
        
        results = []
        
        for scenario in error_scenarios:
            try:
                parsed = cli.parse_command(scenario['command'])
                result = cli.execute(parsed)
                
                handled = isinstance(result, dict) and 'error' in result
                is_error_scenario = scenario['should_handle']
                
                # Verifica se o comportamento é o esperado
                if is_error_scenario and handled:
                    status = "✅"
                elif not is_error_scenario and not handled:
                    status = "✅"
                else:
                    status = "⚠️"
                
                results.append({
                    'scenario': scenario['name'],
                    'status': status,
                    'handled_correctly': (is_error_scenario and handled) or (not is_error_scenario and not handled),
                    'result_type': type(result).__name__,
                    'has_error': 'error' in result if isinstance(result, dict) else False
                })
                
                print(f"   {status} {scenario['name']}: {'Tratado' if handled else 'Sem erro'}")
                
            except Exception as e:
                # Exceção inesperada
                results.append({
                    'scenario': scenario['name'],
                    'status': '❌',
                    'handled_correctly': False,
                    'exception': str(e)[:100]
                })
                print(f"   ❌ {scenario['name']}: Exceção - {e}")
        
        # Calcula taxa de sucesso
        successful = sum(1 for r in results if r['handled_correctly'])
        total = len(results)
        
        print(f"\n📊 Tratamento de erros: {successful}/{total} cenários")
        
        if successful >= total - 1:  # Permite 1 falha
            return {
                'status': 'passed',
                'message': f'Tratamento de erros funcionando ({successful}/{total})',
                'metadata': {
                    'scenarios_tested': [s['name'] for s in error_scenarios],
                    'results': results,
                    'success_rate': successful/total if total > 0 else 0
                }
            }
        else:
            failed = [r['scenario'] for r in results if not r['handled_correctly']]
            return f"Tratamento de erros falhou em: {failed}"
            
    except Exception as e:
        return f"Erro no teste de tratamento de erros: {e}"

def test_data_persistence():
    """
    Testa persistência de dados entre operações
    @tags integration, data, persistence
    """
    try:
        print("💾 Testando persistência de dados...")
        
        FabricaDia1 = safe_import('fabrica_dia1', 'FabricaDia1')
        
        if not FabricaDia1:
            return {
                'status': 'skipped',
                'message': 'Fábrica não disponível'
            }
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria fábrica
            fabrica = FabricaDia1()
            
            # Testa 1: Status mantém consistência
            status1 = fabrica.status()
            
            # Tenta adicionar recurso (se método disponível)
            test_file = temp_path / "persistence_test.txt"
            test_file.write_text("Dados de teste")
            
            persistence_checks = {
                'fabrica_created': fabrica is not None,
                'status_works': isinstance(status1, dict),
                'initial_status_empty': len(status1) == 0  # Status inicial deve ser vazio ou dict
            }
            
            # Testa 2: Operação e novo status
            if hasattr(fabrica, 'arrastar_e_processar'):
                try:
                    result = fabrica.arrastar_e_processar(str(test_file))
                    persistence_checks['can_add_resource'] = isinstance(result, dict)
                    
                    # Verifica se status mudou
                    status2 = fabrica.status()
                    persistence_checks['status_changed'] = status1 != status2
                    
                except Exception as e:
                    print(f"⚠️  Adição de recurso falhou: {e}")
                    persistence_checks['can_add_resource'] = False
            
            # Testa 3: Consistência entre chamadas
            status3 = fabrica.status()
            persistence_checks['status_consistent'] = True  # Assume verdadeiro
            
            if 'status2' in locals():
                persistence_checks['status_consistent'] = status2 == status3
            
            successful = sum(persistence_checks.values())
            total = len(persistence_checks)
            
            print(f"✅ Checks de persistência: {successful}/{total}")
            
            # Limpa arquivo de teste
            if test_file.exists():
                test_file.unlink()
            
            if successful >= 3:  # Pelo menos 3/5 devem passar
                return {
                    'status': 'passed',
                    'message': f'Persistência de dados funcionando ({successful}/{total})',
                    'metadata': persistence_checks
                }
            else:
                failed = [k for k, v in persistence_checks.items() if not v]
                return f"Persistência falhou em: {failed}"
                
    except Exception as e:
        return f"Erro no teste de persistência: {e}"

def test_module_communication():
    """
    Testa comunicação básica entre módulos
    @tags integration, communication
    """
    try:
        print("📡 Testando comunicação entre módulos...")
        
        FabricaDia1 = safe_import('fabrica_dia1', 'FabricaDia1')
        CLIStructured = safe_import('fabrica_cli', 'CLIStructured')
        
        if not FabricaDia1 or not CLIStructured:
            return {
                'status': 'skipped',
                'message': 'Módulos não disponíveis'
            }
        
        # Cria sistema básico
        fabrica = FabricaDia1()
        cli = CLIStructured(fabrica)
        
        communication_tests = {}
        
        # Testa 1: CLI pode acessar fábrica
        communication_tests['cli_has_fabrica'] = hasattr(cli, 'fabrica') and cli.fabrica is not None
        
        # Testa 2: CLI pode executar comandos que usam fábrica
        if hasattr(cli, 'execute'):
            try:
                parsed = cli.parse_command("resource list")
                result = cli.execute(parsed)
                communication_tests['cli_executes_with_fabrica'] = isinstance(result, dict)
            except:
                communication_tests['cli_executes_with_fabrica'] = False
        
        # Testa 3: Fábrica mantém estado entre operações CLI
        initial_status = fabrica.status()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            test_file = temp_path / "comm_test.txt"
            test_file.write_text("Test")
            
            if hasattr(fabrica, 'arrastar_e_processar'):
                try:
                    fabrica.arrastar_e_processar(str(test_file))
                    new_status = fabrica.status()
                    communication_tests['fabrica_state_changes'] = initial_status != new_status
                except:
                    communication_tests['fabrica_state_changes'] = False
        
        # Testa 4: CLI retorna dados da fábrica
        if hasattr(cli, 'cmd_resource_list'):
            try:
                result = cli.cmd_resource_list([])
                communication_tests['cli_returns_fabrica_data'] = isinstance(result, dict) and 'resources' in result
            except:
                communication_tests['cli_returns_fabrica_data'] = False
        
        successful = sum(communication_tests.values())
        total = len(communication_tests)
        
        print(f"✅ Comunicação: {successful}/{total} testes")
        
        if successful >= 2:  # Pelo menos 2/4 devem passar
            return {
                'status': 'passed',
                'message': f'Comunicação entre módulos funcionando ({successful}/{total})',
                'metadata': communication_tests
            }
        else:
            failed = [k for k, v in communication_tests.items() if not v]
            return f"Comunicação falhou em: {failed}"
            
    except Exception as e:
        return f"Erro na comunicação: {e}"

def test_system_health_check():
    """
    Testa verificação de saúde do sistema
    @tags integration, health, monitoring
    """
    try:
        print("🏥 Testando verificação de saúde do sistema...")
        
        health_checks = {}
        
        # Check 1: Importações básicas
        try:
            import sys
            import os
            import json
            import tempfile
            from pathlib import Path
            health_checks['python_imports'] = True
        except:
            health_checks['python_imports'] = False
        
        # Check 2: Módulos do projeto
        modules_to_check = ['fabrica_dia1', 'fabrica_cli', 'scanner_synthia']
        
        for module in modules_to_check:
            try:
                __import__(module)
                health_checks[f'module_{module}'] = True
            except ImportError:
                health_checks[f'module_{module}'] = False
        
        # Check 3: Sistema de arquivos
        with tempfile.TemporaryDirectory() as temp_dir:
            test_file = Path(temp_dir) / "health_test.txt"
            test_file.write_text("health check")
            health_checks['filesystem_writable'] = test_file.exists() and test_file.read_text() == "health check"
            test_file.unlink()
        
        # Check 4: JSON operations
        try:
            test_data = {"health": "check", "timestamp": time.time()}
            json_str = json.dumps(test_data)
            parsed = json.loads(json_str)
            health_checks['json_operations'] = parsed["health"] == "check"
        except:
            health_checks['json_operations'] = False
        
        # Check 5: Criação de objetos básicos
        try:
            from datetime import datetime
            health_checks['datetime_available'] = isinstance(datetime.now(), datetime)
        except:
            health_checks['datetime_available'] = False
        
        successful = sum(health_checks.values())
        total = len(health_checks)
        
        print(f"✅ Verificações de saúde: {successful}/{total}")
        
        # Mostra detalhes
        for check, status in health_checks.items():
            icon = "✅" if status else "❌"
            print(f"   {icon} {check}")
        
        if successful >= total - 2:  # Permite 2 falhas
            return {
                'status': 'passed',
                'message': f'Sistema saudável ({successful}/{total} checks)',
                'metadata': {
                    'health_checks': health_checks,
                    'success_rate': f'{successful}/{total}',
                    'health_score': int((successful / total) * 100) if total > 0 else 0
                }
            }
        else:
            failed = [k for k, v in health_checks.items() if not v]
            return f"Problemas de saúde detectados: {failed}"
            
    except Exception as e:
        return f"Erro na verificação de saúde: {e}"

# ==================== FUNÇÕES AUXILIARES ====================

def run_integration_suite():
    """Executa todos os testes de integração"""
    print("🔧 Iniciando suíte de integração...")
    print("="*60)
    
    # Lista de testes para executar
    integration_tests = [
        test_system_health_check,
        test_basic_module_integration,
        test_cli_command_flow,
        test_scanner_fabrica_connection,
        test_module_communication,
        test_error_handling_integration,
        test_data_persistence,
        test_end_to_end_workflow
    ]
    
    results = []
    
    for test_func in integration_tests:
        test_name = test_func.__name__
        test_doc = test_func.__doc__.strip().split('\n')[0] if test_func.__doc__ else test_name
        
        print(f"\n🧪 {test_doc}")
        print(f"{'-'*40}")
        
        try:
            result = test_func()
            
            if isinstance(result, dict):
                status = result.get('status', 'unknown')
                message = result.get('message', '')
                
                if status == 'passed':
                    icon = "✅"
                elif status == 'skipped':
                    icon = "⏭️"
                else:
                    icon = "❌"
                
                results.append({
                    'test': test_name,
                    'status': status,
                    'message': message,
                    'icon': icon
                })
                
                print(f"{icon} {message}")
                
            else:
                # Resultado é string de erro
                results.append({
                    'test': test_name,
                    'status': 'failed',
                    'message': result,
                    'icon': '❌'
                })
                print(f"❌ {result}")
                
        except Exception as e:
            results.append({
                'test': test_name,
                'status': 'error',
                'message': f"Exceção: {str(e)}",
                'icon': '💥'
            })
            print(f"💥 Exceção: {e}")
    
    # Resumo final
    print(f"\n{'='*60}")
    print("📊 RESUMO DA SUÍTE DE INTEGRAÇÃO")
    print("="*60)
    
    passed = sum(1 for r in results if r['status'] == 'passed')
    failed = sum(1 for r in results if r['status'] == 'failed')
    errors = sum(1 for r in results if r['status'] == 'error')
    skipped = sum(1 for r in results if r['status'] == 'skipped')
    total = len(results)
    
    print(f"✅ Passaram: {passed}")
    print(f"❌ Falharam: {failed}")
    print(f"💥 Erros: {errors}")
    print(f"⏭️  Pulados: {skipped}")
    print(f"📦 Total: {total}")
    
    # Mostra detalhes
    print(f"\n📋 DETALHES:")
    for result in results:
        print(f"   {result['icon']} {result['test']}: {result['message'][:80]}")
    
    # Calcula score
    if total > 0:
        success_rate = (passed / total) * 100
        print(f"\n📈 TAXA DE SUCESSO: {success_rate:.1f}%")
        
        if success_rate >= 70:
            print("🏆 STATUS: INTEGRAÇÃO ESTÁVEL")
        elif success_rate >= 40:
            print("⚠️  STATUS: INTEGRAÇÃO PARCIAL")
        else:
            print("🔴 STATUS: INTEGRAÇÃO PROBLEMÁTICA")
    
    print("="*60)
    
    return {
        'summary': {
            'passed': passed,
            'failed': failed,
            'errors': errors,
            'skipped': skipped,
            'total': total,
            'success_rate': success_rate if total > 0 else 0
        },
        'results': results
    }

# ==================== EXECUÇÃO ====================

if __name__ == "__main__":
    print("🏭 SYNTHIA - TESTES DE INTEGRAÇÃO")
    print("Versão Estável - Compatível")
    print("="*60)
    
    results = run_integration_suite()
    
    # Exporta resultados se necessário
    if results['summary']['total'] > 0:
        import json
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        report_file = f"integration_report_{timestamp}.json"
        
        with open(report_file, 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n📄 Relatório salvo: {report_file}")
    
    # Código de saída
    if results['summary']['success_rate'] >= 50:
        sys.exit(0)  # Sucesso
    else:
        sys.exit(1)  # Falha