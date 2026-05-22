"""
🏭 SYNTHIA TEST RUNNER - Núcleo de Testes Modular
Local: tests/fundamental_tests/test_runner.py
"""

import os
import sys
import json
import inspect
import importlib
import unittest
from pathlib import Path
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict, field
from typing import Dict, List, Optional, Callable, Any, Tuple, Set
from enum import Enum
import traceback
import time

# Adiciona o diretório raiz ao path para importar módulos da fábrica
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

class TestStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    ERROR = "error"

class TestPriority(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

@dataclass
class TestResult:
    test_id: str
    name: str
    module: str
    status: TestStatus
    execution_time: float
    timestamp: datetime
    message: str = ""
    error_details: Optional[Dict] = None
    stack_trace: Optional[str] = None
    metadata: Dict = field(default_factory=dict)
    
    def to_dict(self):
        data = asdict(self)
        data['status'] = self.status.value
        return data

@dataclass
class ModuleTestReport:
    module_name: str
    tests_total: int
    tests_passed: int
    tests_failed: int
    tests_skipped: int
    tests_error: int
    execution_time: float
    timestamp: datetime
    test_results: List[TestResult]
    coverage_percentage: float = 0.0
    health_score: float = 0.0
    
    def to_dict(self):
        data = asdict(self)
        data['test_results'] = [r.to_dict() for r in self.test_results]
        return data

class SynthiaTestRunner:
    """
    Runner centralizado de testes para a Fábrica Synthia
    """
    
    def __init__(self, project_root: Optional[str] = None):
        self.project_root = Path(project_root or Path(__file__).parent.parent.parent).resolve()
        self.test_registry: Dict[str, Dict] = {}
        self.module_registry: Dict[str, Dict] = {}
        self.test_history: List[Dict] = []
        self.current_run_id: Optional[str] = None
        
        # Estatísticas em tempo real
        self.stats = {
            'total_runs': 0,
            'total_tests_executed': 0,
            'total_failures': 0,
            'total_errors': 0,
            'avg_execution_time': 0.0
        }
        
        # Carrega testes automaticamente
        self._discover_test_modules()
    
    def _discover_test_modules(self):
        """Descobre e carrega módulos de teste automaticamente"""
        tests_dir = Path(__file__).parent
        
        # Procura arquivos de teste
        test_patterns = ["test_*.py", "*_test.py"]
        
        for pattern in test_patterns:
            for test_file in tests_dir.glob(pattern):
                if test_file.name != "test_runner.py":  # Evita recursão
                    module_name = test_file.stem
                    
                    try:
                        # Importa o módulo dinamicamente
                        module_path = f"tests.fundamental_tests.{module_name}"
                        module = importlib.import_module(module_path)
                        
                        # Registra funções de teste
                        self._register_tests_from_module(module, module_name)
                        
                        self.module_registry[module_name] = {
                            'module': module,
                            'path': test_file,
                            'tests': [],
                            'last_run': None
                        }
                        
                    except ImportError as e:
                        print(f"⚠️  Não foi possível importar módulo {module_name}: {e}")
    
    def _register_tests_from_module(self, module, module_name: str):
        """Registra todas as funções de teste de um módulo"""
        for name, obj in inspect.getmembers(module):
            if (inspect.isfunction(obj) and 
                name.startswith('test_') and
                not name.startswith('_')):
                
                test_id = f"{module_name}.{name}"
                
                self.test_registry[test_id] = {
                    'function': obj,
                    'module': module_name,
                    'name': name,
                    'description': obj.__doc__ or "",
                    'priority': self._detect_priority(name, obj.__doc__ or ""),
                    'dependencies': self._extract_dependencies(obj),
                    'tags': self._extract_tags(obj)
                }
                
                if module_name not in self.module_registry:
                    self.module_registry[module_name] = {
                        'module': module,
                        'path': None,
                        'tests': [],
                        'last_run': None
                    }
                
                self.module_registry[module_name]['tests'].append(test_id)
    
    def _detect_priority(self, test_name: str, description: str) -> TestPriority:
        """Detecta a prioridade do teste baseado no nome e descrição"""
        text = f"{test_name} {description}".lower()
        
        if any(word in text for word in ['critical', 'essencial', 'core', 'must']):
            return TestPriority.CRITICAL
        elif any(word in text for word in ['high', 'principal', 'main', 'important']):
            return TestPriority.HIGH
        elif any(word in text for word in ['low', 'optional', 'cosmetic', 'minor']):
            return TestPriority.LOW
        else:
            return TestPriority.MEDIUM
    
    def _extract_dependencies(self, test_func) -> List[str]:
        """Extrai dependências da docstring do teste"""
        deps = []
        doc = test_func.__doc__ or ""
        
        # Procura por @dependencies no formato: @dependencies module.test1, module.test2
        for line in doc.split('\n'):
            if line.strip().startswith('@dependencies'):
                deps_str = line.replace('@dependencies', '').strip()
                deps = [d.strip() for d in deps_str.split(',') if d.strip()]
                break
        
        return deps
    
    def _extract_tags(self, test_func) -> List[str]:
        """Extrai tags da docstring do teste"""
        tags = []
        doc = test_func.__doc__ or ""
        
        for line in doc.split('\n'):
            if line.strip().startswith('@tags'):
                tags_str = line.replace('@tags', '').strip()
                tags = [t.strip() for t in tags_str.split(',') if t.strip()]
                break
        
        return tags
    
    def run_tests(self, 
                 modules: Optional[List[str]] = None,
                 tags: Optional[List[str]] = None,
                 priority: Optional[TestPriority] = None,
                 stop_on_failure: bool = False,
                 verbose: bool = True) -> Dict:
        """
        Executa os testes com filtros
        """
        self.current_run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if verbose:
            print(f"\n{'='*60}")
            print(f"🏃 SYNTHIA TEST RUNNER - Execução {self.current_run_id}")
            print(f"{'='*60}")
            print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Filtra testes
        tests_to_run = self._filter_tests(modules, tags, priority)
        
        if not tests_to_run:
            print("📭 Nenhum teste encontrado com os filtros fornecidos")
            return {}
        
        # Resolve ordem de execução baseado em dependências
        execution_order = self._resolve_execution_order(tests_to_run)
        
        if verbose:
            print(f"\n📊 Executando {len(execution_order)} teste(s)")
            print(f"📦 Módulos: {', '.join(set(t.split('.')[0] for t in execution_order))}")
        
        # Executa testes
        results = self._execute_test_suite(execution_order, stop_on_failure, verbose)
        
        # Calcula métricas
        summary = self._calculate_summary(results)
        summary['run_id'] = self.current_run_id
        summary['timestamp'] = datetime.now().isoformat()
        
        # Atualiza histórico e estatísticas
        self.test_history.append(summary)
        self._update_stats(summary)
        
        # Gera relatórios
        self._generate_reports(summary, verbose)
        
        return summary
    
    def _filter_tests(self, modules: Optional[List[str]], 
                     tags: Optional[List[str]],
                     priority: Optional[TestPriority]) -> List[str]:
        """Filtra testes baseado nos critérios"""
        filtered = []
        
        for test_id, test_info in self.test_registry.items():
            module_name = test_info['module']
            
            # Filtro por módulo
            if modules and module_name not in modules:
                continue
            
            # Filtro por tags
            if tags and not any(tag in test_info['tags'] for tag in tags):
                continue
            
            # Filtro por prioridade
            if priority and test_info['priority'] != priority:
                continue
            
            filtered.append(test_id)
        
        return filtered
    
    def _resolve_execution_order(self, test_ids: List[str]) -> List[str]:
        """Resolve ordem de execução considerando dependências"""
        # Mapeia dependências
        dependency_graph = {}
        for test_id in test_ids:
            test_info = self.test_registry[test_id]
            dependency_graph[test_id] = test_info['dependencies']
        
        # Ordenação topológica simples
        visited = set()
        order = []
        
        def visit(node):
            if node in visited:
                return
            visited.add(node)
            
            for dep in dependency_graph.get(node, []):
                if dep in self.test_registry:  # Só considera dependências existentes
                    visit(dep)
            
            order.append(node)
        
        for test_id in test_ids:
            if test_id not in visited:
                visit(test_id)
        
        return order
    
    def _execute_test_suite(self, test_ids: List[str], 
                          stop_on_failure: bool,
                          verbose: bool) -> Dict[str, ModuleTestReport]:
        """Executa a suíte de testes"""
        results = {}
        module_results = {}
        
        for test_id in test_ids:
            test_info = self.test_registry[test_id]
            module_name = test_info['module']
            
            # Inicializa estrutura do módulo se necessário
            if module_name not in module_results:
                module_results[module_name] = {
                    'test_results': [],
                    'start_time': time.time()
                }
            
            # Executa teste individual
            test_result = self._execute_single_test(test_id, verbose)
            
            # Adiciona ao módulo
            module_results[module_name]['test_results'].append(test_result)
            
            # Para se configurado e teste falhou
            if stop_on_failure and test_result.status in [TestStatus.FAILED, TestStatus.ERROR]:
                if verbose:
                    print(f"⛔ Parando execução - Falha em {test_id}")
                break
        
        # Cria relatórios por módulo
        for module_name, data in module_results.items():
            test_results = data['test_results']
            execution_time = time.time() - data['start_time']
            
            # Calcula estatísticas
            passed = sum(1 for r in test_results if r.status == TestStatus.PASSED)
            failed = sum(1 for r in test_results if r.status == TestStatus.FAILED)
            skipped = sum(1 for r in test_results if r.status == TestStatus.SKIPPED)
            error = sum(1 for r in test_results if r.status == TestStatus.ERROR)
            
            health_score = self._calculate_module_health(test_results)
            
            report = ModuleTestReport(
                module_name=module_name,
                tests_total=len(test_results),
                tests_passed=passed,
                tests_failed=failed,
                tests_skipped=skipped,
                tests_error=error,
                execution_time=execution_time,
                timestamp=datetime.now(),
                test_results=test_results,
                health_score=health_score
            )
            
            results[module_name] = report
        
        return results
    
    def _execute_single_test(self, test_id: str, verbose: bool) -> TestResult:
        """Executa um teste individual"""
        test_info = self.test_registry[test_id]
        test_func = test_info['function']
        
        if verbose:
            print(f"\n🔍 Executando: {test_id}")
            if test_info['description']:
                print(f"   {test_info['description']}")
        
        start_time = time.time()
        
        try:
            # Verifica dependências
            if not self._check_test_dependencies(test_id):
                execution_time = time.time() - start_time
                return TestResult(
                    test_id=test_id,
                    name=test_info['name'],
                    module=test_info['module'],
                    status=TestStatus.SKIPPED,
                    execution_time=execution_time,
                    timestamp=datetime.now(),
                    message="Dependências não satisfeitas"
                )
            
            # Executa o teste
            result = test_func()
            execution_time = time.time() - start_time
            
            # Interpreta resultado
            if result is True or result is None:
                return TestResult(
                    test_id=test_id,
                    name=test_info['name'],
                    module=test_info['module'],
                    status=TestStatus.PASSED,
                    execution_time=execution_time,
                    timestamp=datetime.now(),
                    message="Teste passou com sucesso",
                    metadata={'execution_time': execution_time}
                )
            elif isinstance(result, dict):
                status = TestStatus.PASSED if result.get('status') == 'passed' else TestStatus.FAILED
                return TestResult(
                    test_id=test_id,
                    name=test_info['name'],
                    module=test_info['module'],
                    status=status,
                    execution_time=execution_time,
                    timestamp=datetime.now(),
                    message=result.get('message', 'Teste executado'),
                    metadata=result.get('metadata', {})
                )
            else:
                execution_time = time.time() - start_time
                return TestResult(
                    test_id=test_id,
                    name=test_info['name'],
                    module=test_info['module'],
                    status=TestStatus.FAILED,
                    execution_time=execution_time,
                    timestamp=datetime.now(),
                    message=f"Resultado inesperado: {result}",
                    error_details={'result': result}
                )
                
        except AssertionError as e:
            execution_time = time.time() - start_time
            return TestResult(
                test_id=test_id,
                name=test_info['name'],
                module=test_info['module'],
                status=TestStatus.FAILED,
                execution_time=execution_time,
                timestamp=datetime.now(),
                message=f"Assertion falhou: {str(e)}",
                stack_trace=traceback.format_exc(),
                error_details={'assertion_error': str(e)}
            )
        except Exception as e:
            execution_time = time.time() - start_time
            return TestResult(
                test_id=test_id,
                name=test_info['name'],
                module=test_info['module'],
                status=TestStatus.ERROR,
                execution_time=execution_time,
                timestamp=datetime.now(),
                message=f"Erro durante execução: {str(e)}",
                stack_trace=traceback.format_exc(),
                error_details={
                    'exception': str(e),
                    'type': type(e).__name__
                }
            )
    
    def _check_test_dependencies(self, test_id: str) -> bool:
        """Verifica se dependências do teste foram satisfeitas"""
        test_info = self.test_registry[test_id]
        dependencies = test_info.get('dependencies', [])
        
        for dep_id in dependencies:
            # Verifica se dependência existe e passou em execuções recentes
            dep_found = False
            dep_passed = False
            
            for history in reversed(self.test_history[-3:]):  # Últimas 3 execuções
                for module_report in history.get('modules', {}).values():
                    for test_result in module_report.get('test_results', []):
                        if test_result.get('test_id') == dep_id:
                            dep_found = True
                            if test_result.get('status') == 'passed':
                                dep_passed = True
                            break
                    if dep_found:
                        break
                if dep_found:
                    break
            
            if not dep_found:
                # Dependência nunca foi executada
                return False
            if not dep_passed:
                # Dependência falhou
                return False
        
        return True
    
    def _calculate_module_health(self, test_results: List[TestResult]) -> float:
        """Calcula score de saúde para um módulo"""
        if not test_results:
            return 100.0
        
        weights = {
            TestPriority.CRITICAL: 4.0,
            TestPriority.HIGH: 2.0,
            TestPriority.MEDIUM: 1.0,
            TestPriority.LOW: 0.5
        }
        
        total_weight = 0
        weighted_score = 0
        
        for result in test_results:
            test_info = self.test_registry.get(result.test_id, {})
            priority = test_info.get('priority', TestPriority.MEDIUM)
            weight = weights.get(priority, 1.0)
            
            # Score baseado no status
            status_score = {
                TestStatus.PASSED: 1.0,
                TestStatus.SKIPPED: 0.5,
                TestStatus.FAILED: 0.0,
                TestStatus.ERROR: 0.0
            }.get(result.status, 0.0)
            
            weighted_score += status_score * weight
            total_weight += weight
        
        return round((weighted_score / total_weight) * 100, 2) if total_weight > 0 else 0
    
    def _calculate_summary(self, results: Dict[str, ModuleTestReport]) -> Dict:
        """Calcula resumo geral da execução"""
        summary = {
            'modules': {},
            'totals': {
                'tests': 0,
                'passed': 0,
                'failed': 0,
                'skipped': 0,
                'error': 0,
                'execution_time': 0.0
            },
            'health_scores': {
                'overall': 0.0,
                'by_module': {}
            }
        }
        
        total_health = 0
        module_count = 0
        
        for module_name, report in results.items():
            # Adiciona ao resumo
            summary['modules'][module_name] = report.to_dict()
            
            # Atualiza totais
            summary['totals']['tests'] += report.tests_total
            summary['totals']['passed'] += report.tests_passed
            summary['totals']['failed'] += report.tests_failed
            summary['totals']['skipped'] += report.tests_skipped
            summary['totals']['error'] += report.tests_error
            summary['totals']['execution_time'] += report.execution_time
            
            # Saúde
            summary['health_scores']['by_module'][module_name] = report.health_score
            total_health += report.health_score
            module_count += 1
        
        # Saúde geral
        summary['health_scores']['overall'] = round(total_health / module_count, 2) if module_count > 0 else 100.0
        
        return summary
    
    def _update_stats(self, summary: Dict):
        """Atualiza estatísticas gerais"""
        self.stats['total_runs'] += 1
        self.stats['total_tests_executed'] += summary['totals']['tests']
        self.stats['total_failures'] += summary['totals']['failed']
        self.stats['total_errors'] += summary['totals']['error']
        
        # Tempo médio de execução
        total_time = summary['totals']['execution_time']
        if summary['totals']['tests'] > 0:
            avg_time = total_time / summary['totals']['tests']
            self.stats['avg_execution_time'] = (
                self.stats['avg_execution_time'] * (self.stats['total_runs'] - 1) + avg_time
            ) / self.stats['total_runs']
    
    def _generate_reports(self, summary: Dict, verbose: bool):
        """Gera relatórios da execução"""
        reports_dir = self.project_root / "tests" / "reports"
        reports_dir.mkdir(exist_ok=True)
        
        # Relatório JSON
        json_report = reports_dir / f"test_report_{self.current_run_id}.json"
        with open(json_report, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, default=str, ensure_ascii=False)
        
        # Relatório HTML
        html_report = reports_dir / f"test_dashboard_{self.current_run_id}.html"
        html_content = self._generate_html_dashboard(summary)
        with open(html_report, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        if verbose:
            print(f"\n📊 RELATÓRIOS GERADOS:")
            print(f"  📄 JSON: {json_report}")
            print(f"  🌐 HTML: {html_report}")
            
            # Resumo no console
            self._print_console_summary(summary)
    
    def _print_console_summary(self, summary: Dict):
        """Imprime resumo no console"""
        totals = summary['totals']
        health = summary['health_scores']['overall']
        
        print(f"\n{'='*60}")
        print(f"📋 RESUMO DA EXECUÇÃO")
        print(f"{'='*60}")
        print(f"🏥 Saúde Geral: {health}%")
        print(f"⏱️  Tempo Total: {totals['execution_time']:.2f}s")
        print(f"{'-'*60}")
        print(f"📊 ESTATÍSTICAS:")
        print(f"  ✅ Passaram: {totals['passed']} ({totals['passed']/max(1, totals['tests'])*100:.1f}%)")
        print(f"  ❌ Falharam: {totals['failed']}")
        print(f"  ⚠️  Erros: {totals['error']}")
        print(f"  ⏭️  Pulados: {totals['skipped']}")
        print(f"  📦 Total: {totals['tests']}")
        
        # Status baseado na saúde
        if health >= 90:
            status = "✅ EXCELENTE"
        elif health >= 70:
            status = "⚠️  BOM"
        elif health >= 50:
            status = "🔶 ATENÇÃO"
        else:
            status = "❌ CRÍTICO"
        
        print(f"\n📈 STATUS: {status}")
        print(f"{'='*60}")
    
    def _generate_html_dashboard(self, summary: Dict) -> str:
        """Gera dashboard HTML interativo"""
        totals = summary['totals']
        health = summary['health_scores']['overall']
        
        # Cor baseada na saúde
        if health >= 90:
            health_color = "#4caf50"
            health_icon = "🟢"
        elif health >= 70:
            health_color = "#ff9800"
            health_icon = "🟡"
        else:
            health_color = "#f44336"
            health_icon = "🔴"
        
        html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🏭 Synthia Test Dashboard</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: 'Segoe UI', system-ui, sans-serif;
            background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 100%);
            color: #e0e0e0;
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        .header {{ 
            background: rgba(30, 30, 46, 0.9);
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 20px;
            border: 1px solid rgba(100, 100, 150, 0.2);
        }}
        .health-score {{ 
            font-size: 3em;
            text-align: center;
            margin: 20px 0;
            padding: 20px;
            background: rgba(40, 40, 60, 0.6);
            border-radius: 10px;
            border: 2px solid {health_color};
        }}
        .stats-grid {{ 
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }}
        .stat-card {{ 
            background: rgba(40, 40, 60, 0.8);
            border-radius: 10px;
            padding: 20px;
            text-align: center;
        }}
        .stat-value {{ 
            font-size: 2.5em;
            font-weight: bold;
            margin: 10px 0;
        }}
        .passed {{ color: #4caf50; }}
        .failed {{ color: #f44336; }}
        .skipped {{ color: #ff9800; }}
        .error {{ color: #9c27b0; }}
        .module-card {{ 
            background: rgba(50, 50, 70, 0.6);
            border-radius: 10px;
            padding: 15px;
            margin: 10px 0;
            border-left: 4px solid #4fc3f7;
        }}
        .test-result {{ 
            padding: 10px;
            margin: 5px 0;
            border-radius: 5px;
            background: rgba(60, 60, 80, 0.4);
        }}
        .test-passed {{ border-left: 4px solid #4caf50; }}
        .test-failed {{ border-left: 4px solid #f44336; }}
        .test-skipped {{ border-left: 4px solid #ff9800; }}
        .test-error {{ border-left: 4px solid #9c27b0; }}
        .timestamp {{ color: #90a4ae; font-size: 0.9em; }}
        .module-header {{ 
            display: flex;
            justify-content: space-between;
            align-items: center;
            cursor: pointer;
            padding: 10px;
            background: rgba(40, 40, 60, 0.4);
            border-radius: 5px;
        }}
        .tests-container {{ 
            max-height: 0;
            overflow: hidden;
            transition: max-height 0.3s ease-out;
        }}
        .tests-container.open {{ 
            max-height: 1000px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🏭 Synthia Test Dashboard</h1>
            <p class="timestamp">Execução: {self.current_run_id} | {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</p>
        </div>
        
        <div class="health-score">
            {health_icon} Saúde Geral: <span style="color: {health_color}">{health}%</span>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div>Total de Testes</div>
                <div class="stat-value">{totals['tests']}</div>
            </div>
            <div class="stat-card">
                <div>✅ Passaram</div>
                <div class="stat-value passed">{totals['passed']}</div>
                <div>({totals['passed']/max(1, totals['tests'])*100:.1f}%)</div>
            </div>
            <div class="stat-card">
                <div>❌ Falharam</div>
                <div class="stat-value failed">{totals['failed']}</div>
            </div>
            <div class="stat-card">
                <div>⚠️ Erros</div>
                <div class="stat-value error">{totals['error']}</div>
            </div>
            <div class="stat-card">
                <div>⏭️ Pulados</div>
                <div class="stat-value skipped">{totals['skipped']}</div>
            </div>
            <div class="stat-card">
                <div>⏱️ Tempo</div>
                <div class="stat-value">{totals['execution_time']:.2f}s</div>
            </div>
        </div>
        
        <h2 style="margin: 30px 0 15px 0;">📦 Módulos Testados</h2>
"""
        
        # Adiciona cada módulo
        for module_name, module_data in summary['modules'].items():
            module_health = module_data['health_score']
            module_color = "#4caf50" if module_health >= 80 else "#ff9800" if module_health >= 60 else "#f44336"
            
            html += f"""
        <div class="module-card">
            <div class="module-header" onclick="toggleModule('{module_name}')">
                <h3>{module_name}</h3>
                <div>
                    <span style="margin-right: 20px; color: {module_color}">🏥 {module_health}%</span>
                    <span>✅ {module_data['tests_passed']} ❌ {module_data['tests_failed']} ⚠️ {module_data['tests_error']} ⏭️ {module_data['tests_skipped']}</span>
                </div>
            </div>
            <div class="tests-container" id="{module_name}-tests">
"""
            
            # Adiciona cada teste
            for test_result in module_data['test_results'][:20]:  # Limita a 20 por módulo
                status = test_result['status']
                status_class = f"test-{status}"
                status_icon = {
                    'passed': '✅',
                    'failed': '❌',
                    'skipped': '⏭️',
                    'error': '⚠️'
                }.get(status, '❓')
                
                html += f"""
                <div class="test-result {status_class}">
                    <div style="display: flex; justify-content: space-between;">
                        <div>{status_icon} {test_result['name']}</div>
                        <div style="font-size: 0.9em; color: #90a4ae;">{test_result['execution_time']:.3f}s</div>
                    </div>
                    <div style="font-size: 0.9em; color: #b0bec5; margin-top: 5px;">
                        {test_result['message'][:150]}{'...' if len(test_result['message']) > 150 else ''}
                    </div>
                </div>
"""
            
            html += """
            </div>
        </div>
"""
        
        html += """
        <script>
            function toggleModule(moduleName) {
                const container = document.getElementById(moduleName + '-tests');
                container.classList.toggle('open');
            }
            
            // Auto-refresh a cada 30 segundos
            setTimeout(() => location.reload(), 30000);
            
            // Expandir/colapsar todos
            document.addEventListener('keydown', (e) => {
                if (e.key === 'a' && e.ctrlKey) {
                    const containers = document.querySelectorAll('.tests-container');
                    const allOpen = Array.from(containers).every(c => c.classList.contains('open'));
                    
                    containers.forEach(container => {
                        if (allOpen) {
                            container.classList.remove('open');
                        } else {
                            container.classList.add('open');
                        }
                    });
                }
            });
        </script>
    </div>
</body>
</html>"""
        
        return html

# ==================== FUNÇÕES DE UTILIDADE ====================

def run_tests_cli():
    """Interface CLI para o test runner"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='🏭 Synthia Test Runner - Execute testes da fábrica',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  %(prog)s                         # Executa todos os testes
  %(prog)s --module core           # Executa apenas módulo core
  %(prog)s --module core cli       # Executa core e cli
  %(prog)s --tags critical         # Executa testes críticos
  %(prog)s --priority high         # Executa testes de alta prioridade
  %(prog)s --stop-on-failure       # Para no primeiro erro
  %(prog)s --quiet                 # Modo silencioso
        """
    )
    
    parser.add_argument('--module', '-m', nargs='+', help='Módulos específicos para testar')
    parser.add_argument('--tags', '-t', nargs='+', help='Filtrar por tags')
    parser.add_argument('--priority', '-p', choices=['critical', 'high', 'medium', 'low'],
                       help='Filtrar por prioridade')
    parser.add_argument('--stop-on-failure', '-s', action='store_true',
                       help='Parar execução no primeiro erro')
    parser.add_argument('--quiet', '-q', action='store_true',
                       help='Modo silencioso (menos output)')
    
    args = parser.parse_args()
    
    # Mapeia prioridade
    priority_map = {
        'critical': TestPriority.CRITICAL,
        'high': TestPriority.HIGH,
        'medium': TestPriority.MEDIUM,
        'low': TestPriority.LOW
    }
    
    priority = priority_map.get(args.priority) if args.priority else None
    
    # Cria e executa runner
    runner = SynthiaTestRunner()
    
    try:
        results = runner.run_tests(
            modules=args.module,
            tags=args.tags,
            priority=priority,
            stop_on_failure=args.stop_on_failure,
            verbose=not args.quiet
        )
        
        # Retorna código de saída baseado no resultado
        if results and results.get('health_scores', {}).get('overall', 100) < 50:
            sys.exit(1)
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Execução interrompida pelo usuário")
        sys.exit(130)
    except Exception as e:
        print(f"\n💥 Erro fatal: {e}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    run_tests_cli()