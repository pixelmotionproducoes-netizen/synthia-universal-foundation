# teste_completo_pasta_baguncada.py - VERSÃO SIMPLIFICADA
import subprocess
from pathlib import Path
import sys

def testar_scanner_diretamente():
    """Testa o scanner diretamente no terminal"""
    print("\n🧪 TESTANDO SCANNER DIRETAMENTE")
    print("=" * 60)
    
    # Vá para a pasta do scanner
    scanner_dir = Path("tools/scanners")
    scanner_file = scanner_dir / "scanner_omnibus.py"
    
    if not scanner_file.exists():
        print(f"❌ Arquivo não encontrado: {scanner_file}")
        return False
    
    print(f"📁 Diretório: {scanner_dir.resolve()}")
    print(f"📄 Arquivo: {scanner_file.name}")
    
    # Teste 1: Ajuda
    print("\n1. Testando --help...")
    comando = [sys.executable, "scanner_omnibus.py", "--help"]
    
    try:
        resultado = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            cwd=scanner_dir,
            timeout=10
        )
        
        if resultado.returncode == 0:
            print("✅ --help funcionou!")
            # Mostra primeira linha
            if resultado.stdout:
                linhas = resultado.stdout.strip().split('\n')
                if linhas:
                    print(f"   📄 {linhas[0]}")
            return True
        else:
            print(f"❌ Falha no --help")
            print(f"   Código: {resultado.returncode}")
            if resultado.stderr:
                print(f"   Erro: {resultado.stderr[:200]}")
            return False
            
    except Exception as e:
        print(f"💥 Exceção: {e}")
        return False

def executar_teste_simples(caminho_pasta: str):
    """Executa um teste simples do scanner"""
    print(f"\n🎯 TESTE SIMPLES EM: {caminho_pasta}")
    print("=" * 60)
    
    scanner_dir = Path("tools/scanners")
    
    # Comando básico
    comando = [sys.executable, "scanner_omnibus.py", caminho_pasta, "--quick"]
    
    print(f"🔧 Comando: {' '.join(comando)}")
    print(f"📁 Executando em: {scanner_dir.resolve()}")
    
    try:
        # Executa com output em tempo real
        processo = subprocess.Popen(
            comando,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
            universal_newlines=True,
            cwd=scanner_dir
        )
        
        print("\n📤 SAÍDA DO SCANNER:")
        print("-" * 40)
        
        # Lê e mostra output em tempo real
        while True:
            output = processo.stdout.readline()
            if output:
                print(f"   {output.strip()}")
            
            error = processo.stderr.readline()
            if error:
                print(f"   🔴 {error.strip()}")
            
            if processo.poll() is not None:
                break
        
        # Pega saída restante
        stdout_restante, stderr_restante = processo.communicate()
        
        if stdout_restante:
            for linha in stdout_restante.strip().split('\n'):
                if linha.strip():
                    print(f"   {linha.strip()}")
        
        if stderr_restante:
            print(f"\n📝 ERROS:")
            for linha in stderr_restante.strip().split('\n'):
                if linha.strip():
                    print(f"   🔴 {linha.strip()}")
        
        print("-" * 40)
        print(f"\n📊 Código de saída: {processo.returncode}")
        
        return processo.returncode == 0
        
    except Exception as e:
        print(f"💥 ERRO NA EXECUÇÃO: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🔧 SYNTHIA SCANNER - TESTE SIMPLIFICADO")
    print("=" * 60)
    
    # Primeiro, testa o básico
    if not testar_scanner_diretamente():
        print("\n❌ Scanner básico falhou. Verifique:")
        print("   1. Arquivo existe?")
        print("   2. Dependências instaladas? (python-magic-bin, chardet, pyyaml)")
        print("   3. Python pode ler o arquivo?")
        
        # Verifica dependências
        print("\n🔍 VERIFICANDO DEPENDÊNCIAS:")
        for modulo in ['magic', 'chardet', 'yaml']:
            try:
                __import__(modulo)
                print(f"   ✅ {modulo}")
            except ImportError:
                print(f"   ❌ {modulo} (pip install {modulo})")
        
        sys.exit(1)
    
    # Se --help funcionou, faz teste completo
    print("\n✅ Scanner básico OK! Prosseguindo...")
    
    # Pasta para teste
    pasta_padrao = str(Path.cwd())
    entrada = input(f"\n📁 Pasta para teste [Enter para '{pasta_padrao}']: ").strip()
    caminho_pasta = entrada if entrada else pasta_padrao
    
    if not Path(caminho_pasta).exists():
        print(f"❌ Pasta não existe: {caminho_pasta}")
        sys.exit(1)
    
    # Executa teste
    sucesso = executar_teste_simples(caminho_pasta)
    
    print(f"\n{'='*60}")
    if sucesso:
        print("🎉 TESTE CONCLUÍDO COM SUCESSO!")
        print("\n💡 Próximos passos:")
        print("   1. Teste com --format json para dados completos")
        print("   2. Execute o teste_completo original novamente")
    else:
        print("❌ TESTE FALHOU")
        print("\n🔧 Para diagnóstico manual:")
        print(f"   cd tools\\scanners")
        print(f"   python scanner_omnibus.py \"{caminho_pasta}\" --verbose")
    
    print("=" * 60)
    input("\nPressione Enter para sair...")