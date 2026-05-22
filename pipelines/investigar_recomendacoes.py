# Crie investigar_recomendacoes.py
import tempfile
from pathlib import Path
import sys
sys.path.insert(0, '.')

from foundation.synthia_ai import SynthiaAIFoundation

print("🔍 INVESTIGANDO RECOMENDAÇÕES DE SEGURANÇA")
print("=" * 60)

# Criar diretório temporário
temp_dir = Path(tempfile.mkdtemp())
foundation = SynthiaAIFoundation(temp_dir)

# Caminho do arquivo de teste
test_file = Path("tests/test_data/risky_code.py")

if test_file.exists():
    print(f"📄 Arquivo encontrado: {test_file}")
    
    # Tentar ler com diferentes encodings
    for encoding in ['utf-8', 'latin-1', 'cp1252']:
        try:
            with open(test_file, 'r', encoding=encoding) as f:
                code = f.read()
            print(f"✅ Lido com encoding: {encoding}")
            break
        except UnicodeDecodeError:
            continue
    
    print("\n🧠 Analisando código com DNA neural...")
    
    try:
        analysis = foundation.neural_dna.analyze_with_neural_genes(code)
        
        print(f"\n📋 TOTAL de recomendações: {len(analysis.get('recommendations', []))}")
        
        if analysis.get('recommendations'):
            print("\n📝 TODAS AS RECOMENDAÇÕES:")
            for i, rec in enumerate(analysis['recommendations'], 1):
                print(f"  {i:2}. {rec[:80]}{'...' if len(rec) > 80 else ''}")
        
        # Buscar por segurança
        print("\n🔎 BUSCA POR TERMOS DE SEGURANÇA:")
        termos = ["SEGURANÇA", "RISCO", "SECURITY", "RISK", "VULNERABILIDADE", "VULNERABILITY"]
        
        encontradas = []
        for rec in analysis.get('recommendations', []):
            rec_upper = rec.upper()
            for termo in termos:
                if termo in rec_upper:
                    encontradas.append(rec)
                    print(f"  ✅ '{termo}' encontrado em: {rec[:60]}...")
                    break
        
        print(f"\n📊 Resultado: {len(encontradas)} recomendação(ões) de segurança encontrada(s)")
        
    except Exception as e:
        print(f"❌ Erro na análise: {type(e).__name__}: {e}")
        
else:
    print(f"❌ Arquivo não encontrado: {test_file}")
    print("   Procurando em outras localizações...")
    
    # Listar possíveis locais
    import os
    for root, dirs, files in os.walk("tests"):
        for file in files:
            if "risky" in file.lower() or "security" in file.lower():
                print(f"   • {os.path.join(root, file)}")

print("\n" + "=" * 60)
print("💡 CONCLUSÃO: Se NENHUMA recomendação for encontrada,")
print("   o teste sempre falhará. Precisamos:")
print("   1. Garantir que o arquivo risky_code.py exista")
print("   2. Garantir que a análise gere recomendações")
print("   3. OU ajustar o teste para o cenário real")
print("=" * 60)