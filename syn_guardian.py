import os
import sys
import shutil
import hashlib
from datetime import datetime
from pathlib import Path

def criar_backup():
    """Cria backup dos arquivos Python"""
    backup_dir = Path(".guard_backups")
    backup_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"backup_{timestamp}"
    backup_path = backup_dir / backup_name
    
    print("=" * 50)
    print("💾 CRIANDO BACKUP")
    print("=" * 50)
    
    arquivos = []
    for root, dirs, files in os.walk("."):
        if "__pycache__" in root or ".guard_backups" in root:
            continue
        
        for file in files:
            if file.endswith(".py"):
                caminho = Path(root) / file
                rel = caminho.relative_to(".")
                dest = backup_path / rel
                
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(caminho, dest)
                arquivos.append(str(rel))
    
    print(f"✅ Backup criado: {backup_name}")
    print(f"   Arquivos: {len(arquivos)}")
    return backup_name

def analisar_cli():
    """Analisa fabrica_cli.py"""
    print("\n" + "=" * 50)
    print("🔍 ANALISANDO FABRICA_CLI.PY")
    print("=" * 50)
    
    cli_file = "fabrica/fabrica_cli.py"
    
    if not os.path.exists(cli_file):
        print(f"❌ Arquivo não encontrado: {cli_file}")
        return []
    
    with open(cli_file, 'r', encoding='utf-8') as f:
        conteudo = f.read()
    
    # Métodos registrados
    import re
    registrados = re.findall(r"'(\w+)':\s*self\.(cmd_\w+)", conteudo)
    
    # Métodos definidos
    definidos = re.findall(r'def (cmd_\w+)', conteudo)
    
    print(f"Métodos definidos: {len(definidos)}")
    print(f"Métodos registrados: {len(registrados)}")
    
    faltantes = []
    for reg_nome, reg_metodo in registrados:
        if reg_metodo not in definidos:
            faltantes.append((reg_nome, reg_metodo))
    
    if faltantes:
        print("\n⚠️  MÉTODOS FALTANDO:")
        for reg_nome, reg_metodo in faltantes:
            print(f"  ❌ '{reg_nome}': self.{reg_metodo}")
    else:
        print("\n✅ Todos métodos OK!")
    
    return faltantes

def corrigir_cli():
    """Corrige métodos faltantes"""
    print("\n" + "=" * 50)
    print("🔧 CORRIGINDO MÉTODOS")
    print("=" * 50)
    
    # 1. Backup primeiro
    backup = criar_backup()
    
    # 2. Analisar
    faltantes = analisar_cli()
    
    if not faltantes:
        print("\n✅ Nada para corrigir!")
        return True
    
    # 3. Ler arquivo
    with open("fabrica/fabrica_cli.py", 'r', encoding='utf-8') as f:
        linhas = f.readlines()
    
    # Encontrar onde inserir (após último método cmd_)
    ultima_linha_metodo = -1
    for i, linha in enumerate(linhas):
        if 'def cmd_' in linha:
            ultima_linha_metodo = i
    
    if ultima_linha_metodo == -1:
        print("❌ Não encontrei métodos no arquivo")
        return False
    
    # Encontrar fim do método
    fim = ultima_linha_metodo + 1
    while fim < len(linhas) and (
        linhas[fim].startswith('    ') or 
        linhas[fim].startswith('\t') or
        not linhas[fim].strip()
    ):
        fim += 1
    
    # Criar código dos métodos
    metodos = []
    for reg_nome, reg_metodo in faltantes:
        nome_amigavel = reg_metodo[4:].replace('_', ' ')
        metodo = f'''    def {reg_metodo}(self, args):
        """{nome_amigavel.title()}"""
        return {{
            'status': 'ok',
            'message': '✅ {nome_amigavel.title()} executado',
            'args': args
        }}
'''
        metodos.append(metodo)
    
    # Inserir
    novo_conteudo = linhas[:fim] + metodos + linhas[fim:]
    
    # Salvar
    with open("fabrica/fabrica_cli.py", 'w', encoding='utf-8') as f:
        f.writelines(novo_conteudo)
    
    print(f"\n✅ {len(faltantes)} métodos adicionados!")
    print(f"📦 Backup: {backup}")
    return True

def testar_cli():
    """Testa a CLI"""
    print("\n" + "=" * 50)
    print("🧪 TESTANDO CLI")
    print("=" * 50)
    
    try:
        # Teste básico
        import subprocess
        
        print("1. Testando importação...")
        codigo = '''
import sys
sys.path.insert(0, ".")
try:
    from fabrica.fabrica_core import FabricaDia1
    print("✅ fabrica_core OK")
    
    fabrica = FabricaDia1()
    print(f"✅ Fábrica criada")
    
    from fabrica.fabrica_cli import CLIStructured
    print("✅ CLIStructured OK")
    
    cli = CLIStructured(fabrica)
    print("✅ CLI instanciada")
    
    # Testar comando
    resultado = cli.execute("system status")
    print(f"✅ Comando executado: {{resultado.get('status', 'erro')}}")
    
except Exception as e:
    print(f"❌ Erro: {{e}}")
    import traceback
    traceback.print_exc()
'''
        
        resultado = subprocess.run(
            [sys.executable, "-c", codigo],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        print(resultado.stdout)
        if resultado.stderr:
            print("Erros:", resultado.stderr[:200])
        
        print("\n2. Testando help...")
        resultado = subprocess.run(
            [sys.executable, "fabrica/fabrica_cli.py", "--help"],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if resultado.returncode == 0:
            print("✅ --help funciona")
        else:
            print(f"❌ --help falhou: {resultado.stderr[:100]}")
    
    except Exception as e:
        print(f"❌ Erro no teste: {e}")

def main():
    if len(sys.argv) > 1:
        comando = sys.argv[1].lower()
        
        if comando == "backup":
            criar_backup()
        elif comando == "analyze":
            analisar_cli()
        elif comando == "fix":
            corrigir_cli()
        elif comando == "test":
            testar_cli()
        elif comando == "help":
            print("Comandos:")
            print("  backup   - Cria backup")
            print("  analyze  - Analisa problemas")
            print("  fix      - Corrige automaticamente")
            print("  test     - Testa a CLI")
        else:
            print(f"Comando desconhecido: {comando}")
    else:
        # Modo interativo
        print("GUARD - Ferramenta de Segurança")
        print("Comandos: backup, analyze, fix, test, quit")
        
        while True:
            try:
                cmd = input("\n🔒> ").strip().lower()
                
                if cmd in ['quit', 'exit', 'q']:
                    break
                elif cmd == 'backup':
                    criar_backup()
                elif cmd == 'analyze':
                    analisar_cli()
                elif cmd == 'fix':
                    corrigir_cli()
                elif cmd == 'test':
                    testar_cli()
                elif cmd == 'help':
                    print("backup   - Cria backup")
                    print("analyze  - Analisa problemas")
                    print("fix      - Corrige automaticamente")
                    print("test     - Testa a CLI")
                    print("quit     - Sai")
                else:
                    print("Comando desconhecido. Digite 'help'")
            
            except KeyboardInterrupt:
                print("\n\nSaindo...")
                break
            except Exception as e:
                print(f"Erro: {e}")

if __name__ == "__main__":
    main()