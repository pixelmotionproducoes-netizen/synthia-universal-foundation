#!/usr/bin/env python3
"""
SYN DIAGNOSE - Ferramenta Universal de Diagnóstico
Analisa, diagnostica e sugere correções SEM modificar nada.
"""
import os
import sys
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

print("🔍 SYN DIAGNOSE - Diagnóstico Completo")
print("=" * 60)

def analyze_python_file(filepath):
    """Analisa um arquivo Python sem modificar"""
    results = {
        "file": filepath,
        "exists": os.path.exists(filepath),
        "size_bytes": 0,
        "lines": 0,
        "methods_found": [],
        "methods_called": [],
        "missing_methods": [],
        "syntax_ok": False,
        "import_errors": [],
        "indentation_issues": []
    }
    
    if not results["exists"]:
        return results
    
    try:
        # Tamanho
        results["size_bytes"] = os.path.getsize(filepath)
        
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            lines = content.split('\n')
            results["lines"] = len(lines)
        
        # 1. Verificar sintaxe
        try:
            compile(content, filepath, 'exec')
            results["syntax_ok"] = True
        except SyntaxError as e:
            results["syntax_ok"] = False
            results["syntax_error"] = str(e)
            return results
        
        # 2. Encontrar métodos definidos (def cmd_)
        methods_defined = re.findall(r'def (cmd_\w+)', content)
        results["methods_found"] = methods_defined
        
        # 3. Encontrar métodos chamados (self.cmd_)
        methods_called = re.findall(r'self\.(cmd_\w+)', content)
        results["methods_called"] = list(set(methods_called))
        
        # 4. Verificar quais métodos são chamados mas não definidos
        for method in results["methods_called"]:
            if method not in results["methods_found"]:
                # Encontrar onde é chamado
                lines_called = []
                for i, line in enumerate(lines, 1):
                    if f"self.{method}" in line:
                        lines_called.append(i)
                
                results["missing_methods"].append({
                    "method": method,
                    "called_at_lines": lines_called,
                    "fix": f"Adicionar: def {method}(self, args): return {{'status': 'ok'}}"
                })
        
        # 5. Verificar problemas de indentação
        for i, line in enumerate(lines, 1):
            if line.strip() and 'def ' in line:
                # Verificar se linha tem indentação correta
                if not line.startswith('    ') and not line.startswith('\t'):
                    results["indentation_issues"].append({
                        "line": i,
                        "issue": "Definição de método sem indentação adequada"
                    })
        
    except Exception as e:
        results["error"] = f"Erro na análise: {str(e)}"
    
    return results

def test_cli_import():
    """Testa se a CLI consegue importar e executar comandos básicos"""
    test_code = '''import sys
sys.path.insert(0, ".")

try:
    # Teste 1: Importar fabrica_core
    from fabrica.fabrica_core import FabricaDia1
    print("✅ fabrica_core importado")
    
    # Teste 2: Criar instância
    fabrica = FabricaDia1()
    print(f"✅ Fábrica criada (recursos: {len(fabrica.resources)})")
    
    # Teste 3: Importar CLI
    from fabrica.fabrica_cli import CLIStructured
    print("✅ CLIStructured importado")
    
    # Teste 4: Criar CLI
    cli = CLIStructured(fabrica)
    print("✅ CLI instanciada")
    
    # Teste 5: Executar comando simples
    try:
        result = cli.execute("status")
        print(f"✅ Comando 'status': {result}")
        return True
    except Exception as e:
        print(f"❌ Erro ao executar 'status': {e}")
        return False
        
except ImportError as e:
    print(f"❌ ImportError: {e}")
    return False
except Exception as e:
    print(f"❌ Erro geral: {e}")
    return False
'''
    
    try:
        result = subprocess.run(
            [sys.executable, "-c", test_code],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        print("\n🧪 TESTE DE IMPORTAÇÃO:")
        print(result.stdout)
        
        if result.stderr:
            print("Erros:", result.stderr[:200])
        
        return "✅" in result.stdout
        
    except Exception as e:
        print(f"❌ Erro no teste: {e}")
        return False

def generate_diagnosis_report():
    """Gera relatório completo de diagnóstico"""
    print("\n📊 DIAGNÓSTICO COMPLETO DO PROJETO")
    print("-" * 50)
    
    # 1. Analisar estrutura
    print("\n📁 ESTRUTURA DO PROJETO:")
    for item in os.listdir("."):
        if os.path.isdir(item):
            print(f"  📂 {item}/")
        elif item.endswith(".py"):
            print(f"  📄 {item}")
    
    # 2. Analisar pasta fabrica/
    print("\n🔧 CONTEÚDO DE fabrica/:")
    if os.path.exists("fabrica"):
        for item in os.listdir("fabrica"):
            if item.endswith(".py"):
                print(f"  📄 {item}")
    
    # 3. Analisar fabrica_cli.py
    print("\n🔍 ANALISANDO fabrica_cli.py:")
    cli_analysis = analyze_python_file("fabrica/fabrica_cli.py")
    
    if not cli_analysis["exists"]:
        print("❌ Arquivo não encontrado!")
        return
    
    print(f"  Linhas: {cli_analysis['lines']}")
    print(f"  Sintaxe: {'✅ OK' if cli_analysis['syntax_ok'] else '❌ PROBLEMA'}")
    
    if cli_analysis.get("syntax_error"):
        print(f"  Erro de sintaxe: {cli_analysis['syntax_error']}")
    
    print(f"  Métodos encontrados: {len(cli_analysis['methods_found'])}")
    if cli_analysis['methods_found']:
        print(f"    {', '.join(cli_analysis['methods_found'][:5])}")
        if len(cli_analysis['methods_found']) > 5:
            print(f"    ... e mais {len(cli_analysis['methods_found']) - 5}")
    
    print(f"  Métodos chamados: {len(cli_analysis['methods_called'])}")
    
    # 4. Verificar métodos faltantes
    if cli_analysis["missing_methods"]:
        print(f"\n⚠️  MÉTODOS FALTANDO: {len(cli_analysis['missing_methods'])}")
        for missing in cli_analysis["missing_methods"][:5]:  # Mostrar até 5
            print(f"  ❌ {missing['method']}")
            print(f"     Chamado nas linhas: {missing['called_at_lines']}")
            print(f"     Correção: {missing['fix']}")
        
        if len(cli_analysis["missing_methods"]) > 5:
            print(f"  ... e mais {len(cli_analysis['missing_methods']) - 5}")
    else:
        print("\n✅ Todos métodos chamados estão definidos!")
    
    # 5. Testar importação
    print("\n🧪 TESTANDO IMPORTAÇÃO E EXECUÇÃO...")
    import_ok = test_cli_import()
    
    # 6. Recomendações
    print("\n💡 RECOMENDAÇÕES:")
    
    if not cli_analysis["syntax_ok"]:
        print("  1. Corrigir erro de sintaxe antes de qualquer coisa")
    elif cli_analysis["missing_methods"]:
        print(f"  1. Adicionar {len(cli_analysis['missing_methods'])} métodos faltantes")
        print("  2. Criar backup antes de modificar")
        print("  3. Testar após cada correção")
    elif not import_ok:
        print("  1. Verificar imports no início do arquivo")
        print("  2. Garantir que fabrica_core.py existe")
    else:
        print("  1. ✅ Sistema parece OK! Testar comandos:")
        print("     python fabrica/fabrica_cli.py")
        print("     Na CLI, digite: status, help, test")
    
    # 7. Gerar arquivo de relatório
    report = {
        "timestamp": datetime.now().isoformat(),
        "cli_analysis": cli_analysis,
        "import_test_passed": import_ok,
        "recommendations": []
    }
    
    # Adicionar recomendações ao relatório
    if cli_analysis["missing_methods"]:
        report["recommendations"].append({
            "priority": "high",
            "action": "add_missing_methods",
            "methods": [m["method"] for m in cli_analysis["missing_methods"]]
        })
    
    if not cli_analysis["syntax_ok"]:
        report["recommendations"].append({
            "priority": "critical",
            "action": "fix_syntax",
            "error": cli_analysis.get("syntax_error", "Unknown")
        })
    
    # Salvar relatório
    report_file = f"syn_diagnosis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_cii=False)
    
    print(f"\n📄 Relatório salvo: {report_file}")
    
    return cli_analysis

def main():
    """Função principal"""
    print("🩺 Escolha uma opção:")
    print("   1. Diagnóstico completo (recomendado)")
    print("   2. Apenas testar importação")
    print("   3. Ver métodos faltantes")
    print("   4. Sair")
    
    try:
        choice = input("\nOpção (1-4): ").strip()
        
        if choice == "1":
            # Diagnóstico completo
            generate_diagnosis_report()
        
        elif choice == "2":
            # Apenas testar importação
            test_cli_import()
        
        elif choice == "3":
            # Apenas ver métodos faltantes
            cli_analysis = analyze_python_file("fabrica/fabrica_cli.py")
            
            if cli_analysis.get("missing_methods"):
                print(f"\n⚠️  MÉTODOS FALTANDO: {len(cli_analysis['missing_methods'])}")
                for missing in cli_analysis["missing_methods"]:
                    print(f"  ❌ {missing['method']}")
                    print(f"     Chamado em: linhas {missing['called_at_lines']}")
            else:
                print("\n✅ Nenhum método faltando encontrado!")
        
        elif choice == "4":
            print("👋 Até logo!")
        
        else:
            print("❌ Opção inválida")
    
    except KeyboardInterrupt:
        print("\n\n⏹️  Interrompido pelo usuário")
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    main()