#!/usr/bin/env python3
"""
🚀 Script Principal de Execução de Testes da Synthia
Local: tests/run_tests.py

Uso:
  python run_tests.py              # Executa todos os testes
  python run_tests.py --module core  # Executa apenas testes do core
  python run_tests.py --help       # Mostra ajuda completa
"""

import sys
import os
from pathlib import Path

# Adiciona o diretório atual ao path
sys.path.insert(0, str(Path(__file__).parent))

def main():
    """Função principal de execução de testes"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='🚀 Synthia Test Suite - Executor de Testes',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
📋 MODOS DE EXECUÇÃO:

  1. Test Runner Customizado (Recomendado):
     python run_tests.py --runner
  
  2. Pytest (Mais detalhado):
     python run_tests.py --pytest
  
  3. Testes Específicos:
     python run_tests.py --module core
     python run_tests.py --tags critical
     python run_tests.py --quick

  4. Geração de Relatórios:
     python run_tests.py --report
     python run_tests.py --dashboard

📊 SAÍDAS DISPONÍVEIS:
  • Console (padrão)
  • JSON (--json)
  • HTML Dashboard (--html)
  • JUnit XML (--junit)
        """
    )
    
    # Grupo: Modo de execução
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument('--runner', action='store_true',
                          help='Usar test runner customizado da Synthia')
    mode_group.add_argument('--pytest', action='store_true',
                          help='Usar pytest para execução')
    mode_group.add_argument('--unittest', action='store_true',
                          help='Usar unittest padrão')
    
    # Grupo: Filtros
    parser.add_argument('--module', '-m', nargs='+',
                       help='Executar apenas módulos específicos')
    parser.add_argument('--tags', '-t', nargs='+',
                       help='Filtrar por tags (critical, high, etc)')
    parser.add_argument('--priority', '-p', 
                       choices=['critical', 'high', 'medium', 'low'],
                       help='Filtrar por prioridade')
    
    # Grupo: Comportamento
    parser.add_argument('--quick', '-q', action='store_true',
                       help='Modo rápido (ignora testes lentos)')
    parser.add_argument('--stop-on-failure', '-s', action='store_true',
                       help='Parar no primeiro erro')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Saída detalhada')
    parser.add_argument('--quiet', action='store_true',
                       help='Saída mínima')
    
    # Grupo: Relatórios
    parser.add_argument('--report', action='store_true',
                       help='Gerar relatório após execução')
    parser.add_argument('--dashboard', action='store_true',
                       help='Abrir dashboard após execução')
    parser.add_argument('--json', action='store_true',
                       help='Exportar resultados como JSON')
    parser.add_argument('--html', action='store_true',
                       help='Gerar relatório HTML')
    parser.add_argument('--junit', action='store_true',
                       help='Gerar relatório JUnit XML')
    
    args = parser.parse_args()
    
    # Determina modo padrão
    if not any([args.runner, args.pytest, args.unittest]):
        args.runner = True  # Modo padrão
    
    print(f"\n{'='*60}")
    print(f"🏭 SYNTHIA TEST SUITE - Iniciando Execução")
    print(f"{'='*60}")
    
    # Executa no modo selecionado
    if args.runner:
        run_with_runner(args)
    elif args.pytest:
        run_with_pytest(args)
    elif args.unittest:
        run_with_unittest(args)
    
    print(f"\n{'='*60}")
    print(f"🏁 Execução de Testes Concluída")
    print(f"{'='*60}")

def run_with_runner(args):
    """Executa testes com o test runner customizado"""
    from fundamental_tests.test_runner import SynthiaTestRunner, TestPriority
    
    print("🔄 Usando Test Runner Customizado da Synthia")
    
    # Mapeia prioridade
    priority_map = {
        'critical': TestPriority.CRITICAL,
        'high': TestPriority.HIGH,
        'medium': TestPriority.MEDIUM,
        'low': TestPriority.LOW
    }
    
    priority = priority_map.get(args.priority) if args.priority else None
    
    # Configura runner
    runner = SynthiaTestRunner()
    
    # Executa testes
    results = runner.run_tests(
        modules=args.module,
        tags=args.tags,
        priority=priority,
        stop_on_failure=args.stop_on_failure,
        verbose=not args.quiet
    )
    
    # Processa resultados
    if results:
        health = results.get('health_scores', {}).get('overall', 0)
        
        if health >= 80:
            status = "✅ EXCELENTE"
        elif health >= 60:
            status = "⚠️  BOM"
        elif health >= 40:
            status = "🔶 ATENÇÃO"
        else:
            status = "❌ CRÍTICO"
        
        print(f"\n📈 SAÚDE DO SISTEMA: {health}% - {status}")
        
        # Retorna código de saída
        if health < 50:
            sys.exit(1)
    else:
        print("📭 Nenhum teste foi executado")
        sys.exit(2)

def run_with_pytest(args):
    """Executa testes com pytest"""
    print("🔄 Usando pytest")
    
    import subprocess
    
    # Constrói comando pytest
    cmd = [sys.executable, "-m", "pytest"]
    
    # Adiciona diretório de testes
    cmd.append(str(Path(__file__).parent / "fundamental_tests"))
    
    # Filtros
    if args.module:
        for module in args.module:
            cmd.extend(["-k", module])
    
    # Comportamento
    if args.verbose:
        cmd.append("-v")
    if args.quiet:
        cmd.append("-q")
    if args.stop_on_failure:
        cmd.append("-x")
    
    # Relatórios
    if args.junit:
        reports_dir = Path(__file__).parent / "reports"
        reports_dir.mkdir(exist_ok=True)
        cmd.extend(["--junitxml", str(reports_dir / "junit_report.xml")])
    
    # Executa
    print(f"\n📝 Comando: {' '.join(cmd)}")
    result = subprocess.run(cmd)
    
    # Retorna código de saída do pytest
    sys.exit(result.returncode)

def run_with_unittest(args):
    """Executa testes com unittest"""
    print("🔄 Usando unittest")
    
    import unittest
    
    # Descobre testes
    test_dir = str(Path(__file__).parent / "fundamental_tests")
    suite = unittest.TestLoader().discover(test_dir, pattern="test_*.py")
    
    # Configura runner
    if args.verbose:
        verbosity = 2
    elif args.quiet:
        verbosity = 0
    else:
        verbosity = 1
    
    # Executa
    runner = unittest.TextTestRunner(verbosity=verbosity, failfast=args.stop_on_failure)
    result = runner.run(suite)
    
    # Retorna código de saída
    sys.exit(0 if result.wasSuccessful() else 1)

def generate_reports():
    """Gera relatórios após execução"""
    reports_dir = Path(__file__).parent / "reports"
    reports_dir.mkdir(exist_ok=True)
    
    print(f"\n📊 Gerando relatórios em: {reports_dir}")
    
    # TODO: Implementar geração de relatórios
    print("  📄 Relatórios serão implementados em breve")

if __name__ == "__main__":
    main()