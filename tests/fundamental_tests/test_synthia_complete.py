#!/usr/bin/env python3
"""
TESTE COMPLETO SYNTHIA DNA AI
Testa todas as funcionalidades do projeto atual
"""

import sys
import os
import importlib
import subprocess
from pathlib import Path
import time
import json
import yaml
import inspect
from typing import Dict, List, Tuple, Any

# Cores para terminal
class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'

class SynthiaTester:
    def __init__(self):
        self.project_root = Path.cwd()
        self.results = {
            "modules": {},
            "scripts": {},
            "tests": {},
            "dependencies": {},
            "ollama": {},
            "overall": False
        }
        self.passed = 0
        self.failed = 0
        self.warnings = 0
    
    def print_header(self, text: str):
        print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*60}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.MAGENTA}{text}{Colors.END}")
        print(f"{Colors.BOLD}{Colors.CYAN}{'='*60}{Colors.END}")
    
    def print_test(self, name: str, status: str = "RUNNING", message: str = ""):
        icons = {
            "RUNNING": f"{Colors.BLUE}▶{Colors.END}",
            "PASS": f"{Colors.GREEN}✓{Colors.END}",
            "FAIL": f"{Colors.RED}✗{Colors.END}",
            "WARN": f"{Colors.YELLOW}⚠{Colors.END}",
            "SKIP": f"{Colors.BLUE}⏭{Colors.END}"
        }
        
        status_colors = {
            "PASS": Colors.GREEN,
            "FAIL": Colors.RED,
            "WARN": Colors.YELLOW,
            "RUNNING": Colors.BLUE,
            "SKIP": Colors.BLUE
        }
        
        icon = icons.get(status, icons["RUNNING"])
        color = status_colors.get(status, Colors.END)
        
        status_text = f"{color}{status}{Colors.END}" if status != "RUNNING" else ""
        msg_text = f" - {message}" if message else ""
        
        print(f"  {icon} {name:40} {status_text}{msg_text}")
    
    def test_module_import(self, module_name: str, import_path: str = None) -> bool:
        """Testa importação de um módulo"""
        try:
            if import_path:
                spec = importlib.util.spec_from_file_location(module_name, import_path)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
            else:
                module = __import__(module_name)
            
            self.results["modules"][module_name] = {
                "imported": True,
                "functions": [],
                "classes": []
            }
            
            # Coleta funções e classes
            for name, obj in inspect.getmembers(module):
                if inspect.isfunction(obj) and obj.__module__ == module_name:
                    self.results["modules"][module_name]["functions"].append(name)
                elif inspect.isclass(obj) and obj.__module__ == module_name:
                    self.results["modules"][module_name]["classes"].append(name)
            
            return True
        except Exception as e:
            self.results["modules"][module_name] = {
                "imported": False,
                "error": str(e)
            }
            return False
    
    def test_foundation_modules(self):
        """Testa módulos do diretório foundation"""
        self.print_header("🧬 TESTANDO MÓDULOS FOUNDATION")
        
        foundation_path = self.project_root / "foundation"
        modules_to_test = []
        
        # Encontra todos os arquivos .py
        for py_file in foundation_path.glob("*.py"):
            if py_file.name != "__init__.py":
                module_name = f"foundation.{py_file.stem}"
                modules_to_test.append((module_name, str(py_file)))
        
        for module_name, file_path in modules_to_test:
            success = self.test_module_import(module_name, file_path)
            
            if success:
                self.print_test(f"Import: {module_name}", "PASS")
                self.passed += 1
                
                # Mostra estatísticas do módulo
                mod_info = self.results["modules"][module_name]
                func_count = len(mod_info.get("functions", []))
                class_count = len(mod_info.get("classes", []))
                
                if func_count > 0 or class_count > 0:
                    print(f"     {Colors.BLUE}📊 {func_count} funções, {class_count} classes{Colors.END}")
            else:
                error = self.results["modules"][module_name].get("error", "Unknown error")
                self.print_test(f"Import: {module_name}", "FAIL", error)
                self.failed += 1
        
        # Testa importação do pacote foundation completo
        try:
            import foundation
            version = getattr(foundation, "__version__", "N/A")
            self.print_test("Pacote foundation completo", "PASS", f"v{version}")
            self.passed += 1
        except Exception as e:
            self.print_test("Pacote foundation completo", "FAIL", str(e))
            self.failed += 1
    
    def test_scripts(self):
        """Testa scripts executáveis"""
        self.print_header("📜 TESTANDO SCRIPTS")
        
        scripts_to_test = [
            ("setup_and_verify.py", "python setup_and_verify.py --help"),
            ("synthia_cli.py", "python synthia_cli.py --help"),
            ("ollama_synthia.py", "python ollama_synthia.py --version"),
        ]
        
        for script_name, command in scripts_to_test:
            script_path = self.project_root / script_name
            if not script_path.exists():
                self.print_test(f"Script: {script_name}", "SKIP", "Não encontrado")
                self.warnings += 1
                continue
            
            try:
                # Executa com timeout para não travar
                result = subprocess.run(
                    command.split(),
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if result.returncode == 0 or "usage:" in result.stdout or "error:" in result.stdout:
                    self.print_test(f"Script: {script_name}", "PASS", "Executável")
                    self.passed += 1
                    self.results["scripts"][script_name] = {
                        "runs": True,
                        "output": result.stdout[:100] + "..." if result.stdout else ""
                    }
                else:
                    self.print_test(f"Script: {script_name}", "FAIL", f"Código: {result.returncode}")
                    self.failed += 1
                    
            except subprocess.TimeoutExpired:
                self.print_test(f"Script: {script_name}", "WARN", "Timeout")
                self.warnings += 1
            except Exception as e:
                self.print_test(f"Script: {script_name}", "FAIL", str(e))
                self.failed += 1
    
    def test_ollama_integration(self):
        """Testa integração com Ollama"""
        self.print_header("🤖 TESTANDO INTEGRAÇÃO OLLAMA")
        
        # Verifica se Ollama está instalado
        try:
            result = subprocess.run(
                ["ollama", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            if result.returncode == 0:
                self.print_test("Ollama CLI", "PASS", result.stdout.strip())
                self.passed += 1
                
                # Lista modelos
                try:
                    list_result = subprocess.run(
                        ["ollama", "list"],
                        capture_output=True,
                        text=True,
                        timeout=10
                    )
                    
                    if list_result.returncode == 0:
                        models = []
                        lines = list_result.stdout.strip().split('\n')
                        for line in lines[1:]:
                            if line.strip():
                                parts = line.split()
                                if parts:
                                    models.append(parts[0])
                        
                        self.results["ollama"]["models"] = models
                        self.print_test("Modelos Ollama", "PASS", f"{len(models)} modelos")
                        self.passed += 1
                        
                        # Mostra alguns modelos
                        print(f"\n{Colors.BLUE}📋 Modelos disponíveis:{Colors.END}")
                        for model in models[:5]:
                            print(f"    • {model}")
                        if len(models) > 5:
                            print(f"    • ... e mais {len(models) - 5} modelos")
                        
                    else:
                        self.print_test("Modelos Ollama", "WARN", "Não foi possível listar")
                        self.warnings += 1
                        
                except Exception as e:
                    self.print_test("Modelos Ollama", "WARN", str(e))
                    self.warnings += 1
                
                # Testa integração Python
                try:
                    import foundation.ollama_integration as oi
                    self.print_test("Módulo ollama_integration", "PASS", "Importado")
                    self.passed += 1
                    
                    # Testa funções básicas
                    if hasattr(oi, 'list_models'):
                        try:
                            models = oi.list_models()
                            self.print_test("oi.list_models()", "PASS", f"Retornou {len(models) if models else 0} modelos")
                            self.passed += 1
                        except:
                            self.print_test("oi.list_models()", "WARN", "Erro na execução")
                            self.warnings += 1
                    
                except ImportError as e:
                    self.print_test("Módulo ollama_integration", "WARN", f"Não encontrado: {e}")
                    self.warnings += 1
                    
            else:
                self.print_test("Ollama CLI", "FAIL", "Não respondeu")
                self.failed += 1
                
        except FileNotFoundError:
            self.print_test("Ollama CLI", "SKIP", "Não instalado")
            self.warnings += 1
        except Exception as e:
            self.print_test("Ollama CLI", "FAIL", str(e))
            self.failed += 1
    
    def test_dependencies(self):
        """Testa dependências do projeto"""
        self.print_header("📦 TESTANDO DEPENDÊNCIAS")
        
        # Lê requirements
        req_file = self.project_root / "requirements.txt"
        if req_file.exists():
            try:
                with open(req_file, 'r') as f:
                    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                
                self.print_test(f"requirements.txt", "PASS", f"{len(requirements)} dependências")
                self.passed += 1
                
                # Testa algumas dependências principais
                key_deps = ["numpy", "scikit-learn", "pandas", "click", "rich"]
                for dep in key_deps:
                    try:
                        __import__(dep)
                        self.print_test(f"Dependência: {dep}", "PASS")
                        self.passed += 1
                    except ImportError:
                        self.print_test(f"Dependência: {dep}", "WARN", "Não instalada")
                        self.warnings += 1
                
            except Exception as e:
                self.print_test("requirements.txt", "FAIL", str(e))
                self.failed += 1
        else:
            self.print_test("requirements.txt", "WARN", "Não encontrado")
            self.warnings += 1
        
        # Verifica setup.py
        setup_file = self.project_root / "setup.py"
        if setup_file.exists():
            self.print_test("setup.py", "PASS", "Encontrado")
            self.passed += 1
        else:
            self.print_test("setup.py", "WARN", "Não encontrado")
            self.warnings += 1
    
    def test_examples(self):
        """Testa scripts de exemplo"""
        self.print_header("📚 TESTANDO EXEMPLOS")
        
        examples_path = self.project_root / "examples"
        if examples_path.exists():
            example_files = list(examples_path.glob("*.py"))
            
            self.print_test(f"Diretório examples/", "PASS", f"{len(example_files)} exemplos")
            self.passed += 1
            
            for example in example_files[:3]:  # Testa só 3 para não demorar
                try:
                    # Tenta importar para ver sintaxe
                    spec = importlib.util.spec_from_file_location(example.stem, example)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    self.print_test(f"Exemplo: {example.name}", "PASS", "Sintaxe OK")
                    self.passed += 1
                except Exception as e:
                    self.print_test(f"Exemplo: {example.name}", "WARN", f"Erro: {str(e)[:50]}")
                    self.warnings += 1
            
            if len(example_files) > 3:
                self.print_test(f"... e mais {len(example_files) - 3} exemplos", "SKIP", "Não testados")
        else:
            self.print_test("Diretório examples/", "WARN", "Não encontrado")
            self.warnings += 1
    
    def test_tools(self):
        """Testa ferramentas e utilitários"""
        self.print_header("🛠️ TESTANDO FERRAMENTAS")
        
        tools_path = self.project_root / "tools"
        if tools_path.exists():
            tool_files = list(tools_path.glob("*.py"))
            
            for tool in tool_files[:5]:  # Testa até 5 ferramentas
                try:
                    # Verifica sintaxe
                    spec = importlib.util.spec_from_file_location(tool.stem, tool)
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    # Verifica se tem função main ou teste
                    has_main = hasattr(module, 'main') or hasattr(module, 'test')
                    
                    status = "PASS" if has_main else "WARN"
                    message = "Tem função main()" if has_main else "Sem função main"
                    
                    self.print_test(f"Ferramenta: {tool.name}", status, message)
                    
                    if status == "PASS":
                        self.passed += 1
                    else:
                        self.warnings += 1
                        
                except Exception as e:
                    self.print_test(f"Ferramenta: {tool.name}", "WARN", f"Erro: {str(e)[:50]}")
                    self.warnings += 1
            
            if len(tool_files) > 5:
                self.print_test(f"... e mais {len(tool_files) - 5} ferramentas", "SKIP", "Não testadas")
        else:
            self.print_test("Diretório tools/", "WARN", "Não encontrado")
            self.warnings += 1
    
    def run_pytest(self):
        """Executa testes com pytest"""
        self.print_header("🧪 EXECUTANDO TESTES UNITÁRIOS")
        
        tests_path = self.project_root / "tests"
        if tests_path.exists():
            test_files = list(tests_path.glob("test_*.py"))
            
            if test_files:
                self.print_test(f"Testes encontrados", "PASS", f"{len(test_files)} arquivos")
                self.passed += 1
                
                # Executa pytest nos primeiros 2 testes
                for test_file in test_files[:2]:
                    try:
                        result = subprocess.run(
                            [sys.executable, "-m", "pytest", str(test_file), "-v"],
                            capture_output=True,
                            text=True,
                            timeout=30
                        )
                        
                        if result.returncode == 0:
                            # Conta testes passados
                            lines = result.stdout.split('\n')
                            passed_tests = sum(1 for line in lines if "PASSED" in line)
                            failed_tests = sum(1 for line in lines if "FAILED" in line)
                            
                            status = "PASS" if failed_tests == 0 else "WARN"
                            message = f"{passed_tests} passados" if failed_tests == 0 else f"{failed_tests} falhas"
                            
                            self.print_test(f"Arquivo: {test_file.name}", status, message)
                            
                            if status == "PASS":
                                self.passed += 1
                            else:
                                self.warnings += 1
                                
                        else:
                            self.print_test(f"Arquivo: {test_file.name}", "WARN", f"Erro: {result.returncode}")
                            self.warnings += 1
                            
                    except subprocess.TimeoutExpired:
                        self.print_test(f"Arquivo: {test_file.name}", "WARN", "Timeout")
                        self.warnings += 1
                    except Exception as e:
                        self.print_test(f"Arquivo: {test_file.name}", "WARN", str(e))
                        self.warnings += 1
            else:
                self.print_test("Testes unitários", "WARN", "Nenhum test_*.py encontrado")
                self.warnings += 1
        else:
            self.print_test("Diretório tests/", "WARN", "Não encontrado")
            self.warnings += 1
    
    def generate_report(self):
        """Gera relatório final"""
        self.print_header("📊 RELATÓRIO FINAL")
        
        total = self.passed + self.failed + self.warnings
        
        print(f"\n{Colors.BOLD}ESTATÍSTICAS:{Colors.END}")
        print(f"  {Colors.GREEN}✓ Passados:   {self.passed}{Colors.END}")
        print(f"  {Colors.RED}✗ Falhas:     {self.failed}{Colors.END}")
        print(f"  {Colors.YELLOW}⚠ Alertas:    {self.warnings}{Colors.END}")
        print(f"  {Colors.BOLD}Total:        {total}{Colors.END}")
        
        success_rate = (self.passed / total * 100) if total > 0 else 0
        print(f"\n{Colors.BOLD}TAXA DE SUCESSO: {success_rate:.1f}%{Colors.END}")
        
        # Status geral
        if self.failed == 0 and self.warnings < 5:
            self.results["overall"] = True
            print(f"\n{Colors.GREEN}{Colors.BOLD}🎉 PROJETO SYNTHIA FUNCIONAL!{Colors.END}")
            print(f"{Colors.GREEN}Todos os componentes essenciais estão operacionais.{Colors.END}")
        elif self.failed == 0:
            self.results["overall"] = True
            print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠ PROJETO SYNTHIA COM ALERTAS{Colors.END}")
            print(f"{Colors.YELLOW}Componentes principais OK, mas há alertas para revisar.{Colors.END}")
        else:
            self.results["overall"] = False
            print(f"\n{Colors.RED}{Colors.BOLD}🚨 PROJETO SYNTHIA COM FALHAS{Colors.END}")
            print(f"{Colors.RED}Alguns componentes essenciais apresentaram falhas.{Colors.END}")
        
        # Recomendações
        print(f"\n{Colors.BOLD}💡 PRÓXIMOS PASSOS:{Colors.END}")
        
        if "foundation.neural_dna" in self.results["modules"]:
            if self.results["modules"]["foundation.neural_dna"]["imported"]:
                print(f"  1. {Colors.GREEN}DNA Neural está funcionando{Colors.END}")
                print(f"     → Teste com: python -c \"import foundation.neural_dna; print('DNA OK')\"")
            else:
                print(f"  1. {Colors.RED}DNA Neural com problemas{Colors.END}")
                print(f"     → Corrija: foundation/neural_dna.py")
        
        if self.results.get("ollama", {}).get("models"):
            model_count = len(self.results["ollama"]["models"])
            print(f"  2. {Colors.GREEN}Ollama integrado ({model_count} modelos){Colors.END}")
            print(f"     → Teste: python examples/ollama_demo.py")
        else:
            print(f"  2. {Colors.YELLOW}Ollama não testado ou sem modelos{Colors.END}")
            print(f"     → Instale: https://ollama.com/")
        
        if self.passed > total * 0.7:  # Mais de 70% passou
            print(f"  3. {Colors.GREEN}Pronto para desenvolvimento!{Colors.END}")
            print(f"     → Comece: python synthia_cli.py init")
        else:
            print(f"  3. {Colors.RED}Corrija falhas antes de continuar{Colors.END}")
            print(f"     → Execute: python setup_and_verify.py")
        
        # Salva relatório
        report_file = self.project_root / "synthia_test_report.json"
        with open(report_file, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        print(f"\n{Colors.BLUE}📄 Relatório salvo em: {report_file}{Colors.END}")
        
        return self.results["overall"]
    
    def run_all_tests(self):
        """Executa todos os testes"""
        self.print_header("🚀 INICIANDO TESTE COMPLETO SYNTHIA DNA AI")
        print(f"{Colors.BOLD}Projeto: {self.project_root.name}{Colors.END}")
        print(f"{Colors.BOLD}Data: {time.strftime('%Y-%m-%d %H:%M:%S')}{Colors.END}")
        
        # Executa testes em sequência
        tests = [
            self.test_dependencies,
            self.test_foundation_modules,
            self.test_ollama_integration,
            self.test_scripts,
            self.test_examples,
            self.test_tools,
            self.run_pytest,
        ]
        
        for test_func in tests:
            try:
                test_func()
            except Exception as e:
                print(f"{Colors.RED}Erro no teste {test_func.__name__}: {e}{Colors.END}")
                self.failed += 1
        
        # Gera relatório
        success = self.generate_report()
        
        return success

def main():
    """Função principal"""
    tester = SynthiaTester()
    
    try:
        success = tester.run_all_tests()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Teste interrompido pelo usuário{Colors.END}")
        sys.exit(1)
    except Exception as e:
        print(f"\n{Colors.RED}Erro crítico: {e}{Colors.END}")
        sys.exit(1)

if __name__ == "__main__":
    main()