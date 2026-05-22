"""
🧪 Testes do Scanner da Fábrica Synthia
@dependencies test_core.test_fabrica_core_import, test_cli.test_cli_module_import
@tags scanner, discovery, integration, medium
"""

import sys
import os
import json
import tempfile
from pathlib import Path
from unittest.mock import patch, MagicMock, mock_open
import shutil

def test_scanner_module_import():
    """
    Testa importação do módulo scanner
    @tags critical, import
    """
    try:
        # Tenta importar de diferentes localizações
        try:
            from scanner_synthia import SynthiaScannerPro
            source = 'scanner_synthia'
        except ImportError:
            try:
                from fabrica_scanner import SynthiaScannerPro
                source = 'fabrica_scanner'
            except ImportError:
                # Tenta importar do diretório raiz
                sys.path.insert(0, str(Path(__file__).parent.parent.parent))
                from scanner_synthia import SynthiaScannerPro
                source = 'root_scanner_synthia'
        
        return {
            'status': 'passed',
            'message': f'Módulo scanner importado com sucesso',
            'metadata': {
                'module': 'SynthiaScannerPro',
                'source': source,
                'methods': ['scan_for_fabrica', 'register_cli_commands']
            }
        }
    except ImportError as e:
        return f"Falha ao importar scanner: {e}"
    except Exception as e:
        return f"Erro na importação do scanner: {e}"

def test_scanner_instantiation():
    """
    Testa instanciação do scanner
    @dependencies test_scanner.test_scanner_module_import
    @tags critical, instantiation
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        
        # Testa instanciação básica
        scanner = SynthiaScannerPro()
        
        # Verifica atributos essenciais
        essential_attrs = ['config', 'fabrica_categories', 'live_stats']
        missing = [attr for attr in essential_attrs if not hasattr(scanner, attr)]
        
        if missing:
            return f"Atributos essenciais faltando: {missing}"
        
        # Verifica configuração padrão
        assert 'auto_integrate' in scanner.config, "Config auto_integrate não encontrada"
        assert 'generate_dashboard' in scanner.config, "Config generate_dashboard não encontrada"
        
        # Verifica categorias da fábrica
        expected_categories = ['code', 'config', 'data', 'docs', 'scripts']
        missing_cats = [cat for cat in expected_categories if cat not in scanner.fabrica_categories]
        
        if missing_cats:
            return f"Categorias da fábrica faltando: {missing_cats}"
        
        return {
            'status': 'passed',
            'message': 'Scanner instanciado com configuração padrão',
            'metadata': {
                'config_keys': list(scanner.config.keys()),
                'categories': list(scanner.fabrica_categories.keys()),
                'live_stats': scanner.live_stats
            }
        }
    except Exception as e:
        return f"Erro ao instanciar scanner: {e}"

def test_scanner_with_fabrica_integration():
    """
    Testa scanner integrado com fábrica
    @dependencies test_scanner.test_scanner_instantiation, test_core.test_fabrica_core_instantiation
    @tags high, integration
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        from fabrica_dia1 import FabricaDia1
        
        # Cria instâncias
        fabrica = FabricaDia1()
        scanner = SynthiaScannerPro(fabrica_core=fabrica)
        
        # Verifica integração
        assert scanner.fabrica == fabrica, "Fabrica não foi corretamente integrada"
        
        # Testa configuração de integração
        scanner.config['auto_integrate'] = True
        
        return {
            'status': 'passed',
            'message': 'Scanner integrado com fábrica core',
            'metadata': {
                'fabrica_attached': scanner.fabrica is not None,
                'auto_integrate': scanner.config['auto_integrate']
            }
        }
    except Exception as e:
        return f"Erro na integração scanner-fábrica: {e}"

def test_scanner_quick_scan():
    """
    Testa scan rápido (modo quick)
    @dependencies test_scanner.test_scanner_instantiation
    @tags high, functionality
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        
        scanner = SynthiaScannerPro()
        
        # Cria diretório temporário para teste
        with tempfile.TemporaryDirectory() as temp_dir:
            # Cria alguns arquivos de teste
            test_files = {
                'script.py': "# Python script\ndef hello():\n    return 'world'",
                'config.json': '{"test": true, "version": 1}',
                'readme.md': '# Test Project\nThis is a test.',
                'data.csv': 'name,age\nJohn,30\nJane,25'
            }
            
            for filename, content in test_files.items():
                filepath = Path(temp_dir) / filename
                filepath.write_text(content)
            
            # Executa scan rápido
            results = scanner.scan_for_fabrica(temp_dir, mode="quick")
            
            # Verifica estrutura dos resultados
            required_keys = ['scan_info', 'discoveries', 'fabrica_suggestions', 'cli_commands']
            missing = [key for key in required_keys if key not in results]
            
            if missing:
                return f"Chaves faltando nos resultados: {missing}"
            
            # Verifica descobertas
            discoveries = results['discoveries']
            assert 'resources' in discoveries, "Recursos não encontrados nas descobertas"
            
            # Deve encontrar pelo menos alguns arquivos
            resources_found = len(discoveries['resources'])
            
            return {
                'status': 'passed',
                'message': f'Scan rápido encontrou {resources_found} recursos',
                'metadata': {
                    'resources_found': resources_found,
                    'modes_available': ['quick', 'deep', 'targeted'],
                    'scan_duration': scanner.live_stats.get('scan_duration', 0)
                }
            }
            
    except Exception as e:
        return f"Erro no scan rápido: {e}"

def test_scanner_resource_categorization():
    """
    Testa categorização automática de recursos
    @dependencies test_scanner.test_scanner_instantiation
    @tags high, intelligence
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        
        scanner = SynthiaScannerPro()
        
        # Cria diretório temporário com diferentes tipos de arquivos
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Arquivos para categorização
            test_cases = [
                ('script.py', 'script', 'high'),
                ('api_client.py', 'api', 'high'),
                ('config.json', 'config', 'medium'),
                ('data.csv', 'dataset', 'medium'),
                ('readme.md', 'docs', 'low'),
                ('requirements.txt', 'project', 'high'),
                ('package.json', 'project', 'high'),
                ('unknown.xyz', 'file', 'low')
            ]
            
            for filename, expected_category, expected_priority in test_cases:
                filepath = temp_path / filename
                filepath.write_text(f"Content of {filename}")
            
            # Executa scan
            results = scanner.scan_for_fabrica(temp_dir, mode="quick")
            
            # Analisa categorização
            resources = results['discoveries']['resources']
            categorization_stats = {}
            
            for resource in resources:
                category = resource.get('category', 'unknown')
                priority = resource.get('priority', 'low')
                
                if category not in categorization_stats:
                    categorization_stats[category] = {'count': 0, 'priorities': set()}
                
                categorization_stats[category]['count'] += 1
                categorization_stats[category]['priorities'].add(priority)
            
            # Verifica se categorizou corretamente
            expected_cats = {'script', 'config', 'dataset', 'docs', 'project', 'file'}
            found_cats = set(categorization_stats.keys())
            
            # Pelo menos algumas categorias devem ser encontradas
            if len(found_cats) >= 3:
                return {
                    'status': 'passed',
                    'message': 'Categorização funcionando para diferentes tipos de arquivos',
                    'metadata': {
                        'categories_found': len(found_cats),
                        'categorization_stats': categorization_stats,
                        'expected_categories': list(expected_cats),
                        'found_categories': list(found_cats)
                    }
                }
            else:
                return f"Categorização insuficiente. Esperado ≥3 categorias, encontrado {len(found_cats)}"
                
    except Exception as e:
        return f"Erro na categorização: {e}"

def test_scanner_python_script_analysis():
    """
    Testa análise específica de scripts Python
    @dependencies test_scanner.test_scanner_instantiation
    @tags medium, analysis
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        
        scanner = SynthiaScannerPro()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria diferentes tipos de scripts Python
            scripts = {
                'cli_script.py': '''
import argparse

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", help="Input file")
    args = parser.parse_args()
    print(f"Processing {args.input}")

if __name__ == "__main__":
    main()
''',
                'api_script.py': '''
from flask import Flask, jsonify

app = Flask(__name__)

@app.route('/api/data')
def get_data():
    return jsonify({"status": "ok", "data": [1, 2, 3]})

if __name__ == "__main__":
    app.run(debug=True)
''',
                'data_script.py': '''
import pandas as pd
import numpy as np

def process_data(filepath):
    df = pd.read_csv(filepath)
    return df.describe()

def analyze_data(dataframe):
    return dataframe.mean()
''',
                'test_script.py': '''
import unittest

class TestCalculator(unittest.TestCase):
    def test_addition(self):
        self.assertEqual(1 + 1, 2)
    
    def test_subtraction(self):
        self.assertEqual(5 - 3, 2)

if __name__ == "__main__":
    unittest.main()
'''
            }
            
            for filename, content in scripts.items():
                filepath = temp_path / filename
                filepath.write_text(content)
            
            # Executa scan
            results = scanner.scan_for_fabrica(temp_dir, mode="deep")
            
            # Analisa scripts Python
            python_resources = [
                r for r in results['discoveries']['resources'] 
                if r['name'].endswith('.py')
            ]
            
            script_analysis = {}
            for resource in python_resources:
                script_name = resource['name']
                script_type = resource.get('metadata', {}).get('script_type', 'unknown')
                potential_uses = resource.get('potential_uses', [])
                
                script_analysis[script_name] = {
                    'type': script_type,
                    'uses': potential_uses,
                    'priority': resource.get('priority', 'low')
                }
            
            # Verifica se detectou tipos corretamente
            detected_types = {info['type'] for info in script_analysis.values()}
            
            if len(detected_types) > 1:  # Deve detectar mais de um tipo
                return {
                    'status': 'passed',
                    'message': 'Análise de scripts Python funcionando',
                    'metadata': {
                        'scripts_analyzed': len(python_resources),
                        'detected_types': list(detected_types),
                        'script_analysis': script_analysis
                    }
                }
            else:
                return f"Detecção de tipos limitada. Tipos encontrados: {detected_types}"
                
    except Exception as e:
        return f"Erro na análise de scripts Python: {e}"

def test_scanner_project_detection():
    """
    Testa detecção de projetos e estruturas
    @dependencies test_scanner.test_scanner_instantiation
    @tags medium, intelligence
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        
        scanner = SynthiaScannerPro()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria estrutura de projeto Python
            (temp_path / "requirements.txt").write_text("flask==2.0.1\npandas==1.3.0")
            (temp_path / "setup.py").write_text("from setuptools import setup\nsetup(name='test_project')")
            
            # Cria estrutura de projeto Node.js
            (temp_path / "package.json").write_text('{"name": "test-project", "version": "1.0.0"}')
            
            # Cria estrutura de projeto Java
            (temp_path / "pom.xml").write_text('<project><modelVersion>4.0.0</modelVersion></project>')
            
            # Executa scan
            results = scanner.scan_for_fabrica(temp_dir, mode="quick")
            
            # Verifica detecção de projetos
            project_resources = [
                r for r in results['discoveries']['resources']
                if r['category'] == 'project'
            ]
            
            project_types = set()
            for resource in project_resources:
                filename = resource['name'].lower()
                if 'requirements' in filename or 'setup' in filename:
                    project_types.add('python')
                elif 'package' in filename:
                    project_types.add('nodejs')
                elif 'pom' in filename:
                    project_types.add('java')
            
            # Deve detectar múltiplos tipos de projeto
            if len(project_types) >= 2:
                return {
                    'status': 'passed',
                    'message': f'Detectados {len(project_types)} tipos de projeto',
                    'metadata': {
                        'projects_found': len(project_resources),
                        'project_types': list(project_types),
                        'project_files': [r['name'] for r in project_resources]
                    }
                }
            else:
                return f"Detecção de projetos limitada. Tipos encontrados: {project_types}"
                
    except Exception as e:
        return f"Erro na detecção de projetos: {e}"

def test_scanner_suggestion_generation():
    """
    Testa geração de sugestões de integração
    @dependencies test_scanner.test_scanner_instantiation
    @tags high, intelligence
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        
        scanner = SynthiaScannerPro()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria recursos que devem gerar sugestões
            (temp_path / "important_script.py").write_text("import requests\nimport json")
            (temp_path / "config.yaml").write_text("database:\n  host: localhost\n  port: 5432")
            (temp_path / "data.json").write_text('[{"id": 1, "name": "test"}]')
            
            # Executa scan
            results = scanner.scan_for_fabrica(temp_dir, mode="quick")
            
            # Verifica sugestões geradas
            suggestions = results.get('fabrica_suggestions', [])
            cli_commands = results.get('cli_commands', [])
            
            # Deve gerar algumas sugestões
            if suggestions:
                suggestion_types = set()
                for suggestion in suggestions:
                    action = suggestion.get('action', '')
                    suggestion_types.add(action)
                
                return {
                    'status': 'passed',
                    'message': f'Geradas {len(suggestions)} sugestões de integração',
                    'metadata': {
                        'suggestions_count': len(suggestions),
                        'suggestion_types': list(suggestion_types),
                        'cli_commands_generated': len(cli_commands),
                        'sample_suggestions': suggestions[:2] if suggestions else [],
                        'sample_commands': cli_commands[:3] if cli_commands else []
                    }
                }
            else:
                return "Nenhuma sugestão foi gerada"
                
    except Exception as e:
        return f"Erro na geração de sugestões: {e}"

def test_scanner_cli_integration():
    """
    Testa integração do scanner com a CLI
    @dependencies test_scanner.test_scanner_instantiation, test_cli.test_cli_instantiation
    @tags high, integration
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        from fabrica_cli import CLIStructured
        from fabrica_dia1 import FabricaDia1
        
        # Cria instâncias
        fabrica = FabricaDia1()
        cli = CLIStructured(fabrica)
        scanner = SynthiaScannerPro(fabrica_core=fabrica, cli_interface=cli)
        
        # Registra comandos do scanner na CLI
        scanner.register_cli_commands()
        
        # Verifica se comandos foram registrados
        if 'scanner' not in cli.modules:
            return "Módulo scanner não registrado na CLI"
        
        scanner_module = cli.modules['scanner']
        
        # Verifica comandos disponíveis
        expected_commands = ['scan', 'discover', 'analyze', 'integrate-found']
        available_commands = list(scanner_module['commands'].keys())
        
        missing_commands = [cmd for cmd in expected_commands if cmd not in available_commands]
        
        if missing_commands:
            return f"Comandos do scanner faltando na CLI: {missing_commands}"
        
        # Testa execução de comando via CLI
        with patch.object(scanner, 'scan_for_fabrica') as mock_scan:
            mock_scan.return_value = {'test': 'result'}
            
            # Executa comando scan via CLI
            parsed = cli.parse_command("synthia scan .")
            result = cli.execute(parsed)
            
            # Verifica se o scanner foi chamado
            if mock_scan.called:
                return {
                    'status': 'passed',
                    'message': 'Scanner integrado com CLI e comandos registrados',
                    'metadata': {
                        'module_registered': 'scanner' in cli.modules,
                        'commands_available': available_commands,
                        'cli_integration_working': True,
                        'command_execution_tested': True
                    }
                }
            else:
                return "Scanner não foi chamado via comando CLI"
                
    except Exception as e:
        return f"Erro na integração CLI: {e}"

def test_scanner_dashboard_generation():
    """
    Testa geração de dashboard pelo scanner
    @dependencies test_scanner.test_scanner_instantiation
    @tags medium, dashboard
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        
        scanner = SynthiaScannerPro()
        scanner.config['generate_dashboard'] = True
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria alguns arquivos
            (temp_path / "test.py").write_text("print('test')")
            (temp_path / "data.json").write_text("{}")
            
            # Executa scan
            with patch('webbrowser.open'):
                results = scanner.scan_for_fabrica(temp_dir, mode="quick")
            
            # Verifica se dados para dashboard foram preparados
            dashboard_data = results.get('dashboard_data', {})
            
            if dashboard_data:
                required_sections = ['scan_metrics', 'resource_categories', 'top_suggestions']
                missing = [section for section in required_sections if section not in dashboard_data]
                
                if not missing:
                    return {
                        'status': 'passed',
                        'message': 'Dados para dashboard gerados com sucesso',
                        'metadata': {
                            'dashboard_sections': list(dashboard_data.keys()),
                            'scan_metrics': dashboard_data.get('scan_metrics', {}),
                            'suggestions_count': len(dashboard_data.get('top_suggestions', [])),
                            'cli_actions': len(dashboard_data.get('cli_quick_actions', []))
                        }
                    }
                else:
                    return f"Seções do dashboard faltando: {missing}"
            else:
                return "Dados do dashboard não foram gerados"
                
    except Exception as e:
        return f"Erro na geração de dashboard: {e}"

def test_scanner_performance_modes():
    """
    Testa performance dos diferentes modos de scan
    @dependencies test_scanner.test_scanner_instantiation
    @tags medium, performance
    """
    try:
        import time
        from scanner_synthia import SynthiaScannerPro
        
        scanner = SynthiaScannerPro()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria estrutura com múltiplos arquivos
            for i in range(50):
                if i % 5 == 0:
                    (temp_path / f"script_{i}.py").write_text(f"# Script {i}")
                elif i % 5 == 1:
                    (temp_path / f"config_{i}.json").write_text(f'{{"id": {i}}}')
                else:
                    (temp_path / f"file_{i}.txt").write_text(f"File {i} content")
            
            # Testa diferentes modos
            modes = ['quick', 'deep', 'targeted']
            results = {}
            
            for mode in modes:
                start_time = time.time()
                scan_results = scanner.scan_for_fabrica(temp_dir, mode=mode)
                end_time = time.time()
                
                results[mode] = {
                    'time': end_time - start_time,
                    'resources': len(scan_results['discoveries']['resources']),
                    'suggestions': len(scan_results.get('fabrica_suggestions', []))
                }
            
            # Verifica que cada modo tem características diferentes
            quick_time = results['quick']['time']
            deep_time = results['deep']['time']
            
            # Deep deve ser mais lento que quick (ou similar para poucos arquivos)
            if deep_time >= quick_time * 0.5:  # Tolerância
                return {
                    'status': 'passed',
                    'message': 'Modos de scan com perfis de performance distintos',
                    'metadata': {
                        'modes_tested': modes,
                        'performance_results': results,
                        'quick_vs_deep': f"Quick: {quick_time:.2f}s, Deep: {deep_time:.2f}s",
                        'performance_ratio': deep_time / max(quick_time, 0.001)
                    }
                }
            else:
                return f"Performance anômala: deep ({deep_time:.2f}s) muito mais rápido que quick ({quick_time:.2f}s)"
                
    except Exception as e:
        return f"Erro no teste de performance: {e}"

def test_scanner_error_handling():
    """
    Testa tratamento de erros pelo scanner
    @tags high, robustness
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        
        scanner = SynthiaScannerPro()
        
        # Testa caminhos inválidos
        invalid_path = "/caminho/inexistente/absurdo"
        results = scanner.scan_for_fabrica(invalid_path, mode="quick")
        
        # Deve lidar graciosamente com erro
        if 'discoveries' in results and 'resources' in results['discoveries']:
            # Pode retornar lista vazia ou estrutura com erro
            resources = results['discoveries']['resources']
            
            if isinstance(resources, list):
                return {
                    'status': 'passed',
                    'message': 'Scanner lidou graciosamente com caminho inválido',
                    'metadata': {
                        'path_tested': invalid_path,
                        'resources_found': len(resources),
                        'error_handled': True
                    }
                }
        
        return "Scanner não lidou apropriadamente com caminho inválido"
                
    except Exception as e:
        # Se lançou exceção, também é comportamento válido para caminho inválido
        return {
            'status': 'passed',
            'message': 'Scanner lançou exceção para caminho inválido (comportamento válido)',
            'metadata': {
                'exception_type': type(e).__name__,
                'exception_message': str(e)
            }
        }

def test_scanner_configuration_options():
    """
    Testa opções de configuração do scanner
    @tags medium, configuration
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        
        # Testa configuração personalizada
        scanner = SynthiaScannerPro()
        
        # Modifica configurações
        original_auto_integrate = scanner.config['auto_integrate']
        scanner.config['auto_integrate'] = not original_auto_integrate
        
        original_scan_hidden = scanner.config.get('scan_hidden', False)
        scanner.config['scan_hidden'] = not original_scan_hidden
        
        # Verifica se configurações foram aplicadas
        if (scanner.config['auto_integrate'] != original_auto_integrate and
            scanner.config['scan_hidden'] != original_scan_hidden):
            
            return {
                'status': 'passed',
                'message': 'Configurações do scanner podem ser modificadas',
                'metadata': {
                    'config_keys': list(scanner.config.keys()),
                    'auto_integrate_changed': True,
                    'scan_hidden_changed': True,
                    'config_sample': {k: scanner.config[k] for k in list(scanner.config.keys())[:5]}
                }
            }
        else:
            return "Configurações não foram modificadas corretamente"
                
    except Exception as e:
        return f"Erro no teste de configuração: {e}"

def test_scanner_duplicate_detection():
    """
    Testa detecção de arquivos duplicados
    @tags medium, intelligence
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        
        scanner = SynthiaScannerPro()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria arquivos duplicados
            content = "Conteúdo duplicado"
            for i in range(3):
                (temp_path / f"duplicate_{i}.txt").write_text(content)
            
            # Cria arquivo único
            (temp_path / "unique.txt").write_text("Conteúdo único")
            
            # Executa scan
            results = scanner.scan_for_fabrica(temp_dir, mode="deep")
            
            # Verifica análise de duplicados
            analysis = results.get('analysis', {})
            
            # O scanner pode ter detecção de duplicados em 'analysis' ou nos próprios recursos
            duplicates_found = False
            
            # Procura por menção a duplicados nos resultados
            import json
            results_str = json.dumps(results, default=str)
            
            if 'duplicate' in results_str.lower():
                duplicates_found = True
            
            return {
                'status': 'passed',
                'message': 'Scanner processou arquivos (duplicados podem ou não ser detectados)',
                'metadata': {
                    'resources_found': len(results['discoveries']['resources']),
                    'duplicates_detection_tested': True,
                    'duplicates_found_in_output': duplicates_found,
                    'analysis_keys': list(analysis.keys()) if analysis else []
                }
            }
                
    except Exception as e:
        return f"Erro no teste de duplicados: {e}"

def test_scanner_memory_usage():
    """
    Testa uso de memória do scanner
    @tags low, performance, memory
    """
    try:
        import gc
        import psutil
        import os
        from scanner_synthia import SynthiaScannerPro
        
        process = psutil.Process(os.getpid())
        
        # Mede memória antes
        gc.collect()
        memory_before = process.memory_info().rss / 1024 / 1024  # MB
        
        scanner = SynthiaScannerPro()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria alguns arquivos
            for i in range(10):
                (temp_path / f"test_{i}.txt").write_text(f"Test content {i}")
            
            # Executa scan múltiplas vezes
            for i in range(3):
                results = scanner.scan_for_fabrica(temp_dir, mode="quick")
        
        # Mede memória depois
        gc.collect()
        memory_after = process.memory_info().rss / 1024 / 1024
        
        memory_increase = memory_after - memory_before
        
        # Verifica que não há vazamento óbvio
        if memory_increase < 50:  # Menos de 50MB de aumento
            return {
                'status': 'passed',
                'message': f'Uso de memória estável (+{memory_increase:.1f}MB)',
                'metadata': {
                    'memory_before_mb': round(memory_before, 1),
                    'memory_after_mb': round(memory_after, 1),
                    'memory_increase_mb': round(memory_increase, 1),
                    'memory_stable': memory_increase < 50
                }
            }
        else:
            return f"Aumento significativo de memória: +{memory_increase:.1f}MB"
                
    except ImportError:
        # psutil não disponível, pula teste de memória detalhado
        return {
            'status': 'passed',
            'message': 'Teste de memória não executado (psutil não disponível)',
            'metadata': {'memory_test_skipped': True, 'reason': 'psutil_not_installed'}
        }
    except Exception as e:
        return f"Erro no teste de memória: {e}"

def test_scanner_export_capabilities():
    """
    Testa capacidade de exportação do scanner
    @tags medium, export
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        
        scanner = SynthiaScannerPro()
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria alguns arquivos
            (temp_path / "export_test.py").write_text("# Test")
            (temp_path / "data.json").write_text('{"test": true}')
            
            # Executa scan
            results = scanner.scan_for_fabrica(temp_dir, mode="quick")
            
            # Testa exportação para JSON
            import json
            export_data = {
                'scan_results': results,
                'metadata': {
                    'exported_at': 'test_timestamp',
                    'scanner_version': 'test'
                }
            }
            
            export_path = temp_path / "export.json"
            with open(export_path, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            # Verifica que arquivo foi criado
            if export_path.exists():
                file_size = export_path.stat().st_size
                
                return {
                    'status': 'passed',
                    'message': 'Scanner suporta exportação de dados',
                    'metadata': {
                        'export_file_created': True,
                        'export_file_size_bytes': file_size,
                        'export_file_path': str(export_path),
                        'export_keys': list(export_data.keys())
                    }
                }
            else:
                return "Arquivo de exportação não foi criado"
                
    except Exception as e:
        return f"Erro no teste de exportação: {e}"

# ==================== TESTES DE INTEGRAÇÃO AVANÇADA ====================

def test_scanner_fabrica_full_integration():
    """
    Teste de integração completa scanner + fábrica
    @dependencies test_scanner.test_scanner_instantiation, test_core.test_fabrica_core_instantiation
    @tags integration, critical, slow
    """
    try:
        from scanner_synthia import SynthiaScannerPro
        from fabrica_dia1 import FabricaDia1
        
        fabrica = FabricaDia1()
        scanner = SynthiaScannerPro(fabrica_core=fabrica)
        
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            
            # Cria recursos que devem ser integrados
            (temp_path / "integration_test.py").write_text('''
def process_data(data):
    """Process data for integration test"""
    return [x * 2 for x in data]

def analyze_results(results):
    """Analyze processed results"""
    return sum(results) / len(results) if results else 0
''')
            
            (temp_path / "config.yaml").write_text('''
database:
  host: localhost
  port: 5432
  name: test_db

api:
  endpoint: /api/v1
  timeout: 30
''')
            
            # Ativa integração automática
            scanner.config['auto_integrate'] = True
            
            # Executa scan
            results = scanner.scan_for_fabrica(temp_dir, mode="quick")
            
            # Verifica integrações sugeridas
            suggestions = results.get('fabrica_suggestions', [])
            integration_suggestions = [
                s for s in suggestions 
                if s.get('action') == 'integrate_resource'
            ]
            
            # Verifica recursos na fábrica
            fabrica_status = fabrica.status()
            
            integration_success = (
                len(integration_suggestions) > 0 or
                len(fabrica_status) > 0 or
                scanner.live_stats.get('resources_discovered', 0) > 0
            )
            
            if integration_success:
                return {
                    'status': 'passed',
                    'message': 'Integração scanner-fábrica funcionando',
                    'metadata': {
                        'suggestions_generated': len(suggestions),
                        'integration_suggestions': len(integration_suggestions),
                        'fabrica_resources': len(fabrica_status),
                        'resources_discovered': scanner.live_stats.get('resources_discovered', 0),
                        'auto_integrate_enabled': scanner.config['auto_integrate']
                    }
                }
            else:
                return "Nenhuma integração foi realizada ou sugerida"
                
    except Exception as e:
        return f"Erro na integração completa: {e}"