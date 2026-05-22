#!/usr/bin/env python3
"""
🚀 TESTE INSTANTÂNEO SYNTHIA DNA AI v2.0
Testa a fundação completa AGORA MESMO
"""

import sys
import os
from pathlib import Path

print("\n" + "="*70)
print("🧪 TESTE INSTANTÂNEO SYNTHIA DNA AI v2.0")
print("="*70)

# Adiciona o diretório atual ao path
sys.path.insert(0, str(Path(__file__).parent))

# 1. Testar importação básica
print("\n1️⃣ Testando importação do foundation...")
try:
    import foundation
    print("✅ foundation importado com sucesso!")
    print(f"   Versão: {foundation.__version__}")
    print(f"   Autor: {foundation.__author__}")
    
    # Listar o que foi importado
    print(f"   Módulos disponíveis: {len(foundation.__all__)}")
    for module in foundation.__all__[:5]:
        print(f"     • {module}")
    
except ImportError as e:
    print(f"❌ Erro na importação: {e}")
    print("💡 Criando __init__.py automaticamente...")
    
    # Criar __init__.py se não existir
    init_path = Path("foundation") / "__init__.py"
    if not init_path.exists():
        init_path.parent.mkdir(exist_ok=True)
        init_path.write_text('''
# Synthia DNA AI Foundation
__version__ = "1.0.0"
print("✅ foundation/__init__.py criado")
''')
    print("✅ foundation/__init__.py criado. Tente novamente.")
    sys.exit(1)

# 2. Testar SynthiaNeuralDNA (seu código)
print("\n2️⃣ Testando SynthiaNeuralDNA (seu código monstrão)...")
try:
    from foundation.neural_dna import SynthiaNeuralDNA
    
    dna = SynthiaNeuralDNA("SYNTHIA_TEST_v1.0")
    print(f"✅ DNA criado com ID: {dna.dna_id}")
    print(f"   Genes neurais: {len(dna.neural_genes)}")
    
    # Mostrar alguns genes
    print("\n   🧬 AMOSTRA DE GENES:")
    for i, (gene_type, gene) in enumerate(list(dna.neural_genes.items())[:3]):
        print(f"     • {gene_type.name}: {gene.neural_architecture} "
              f"(Accuracy: {gene.accuracy_score:.2%})")
    
except Exception as e:
    print(f"❌ Erro no DNA: {e}")
    import traceback
    traceback.print_exc()

# 3. Testar SynthiaAIFoundation (novo código)
print("\n3️⃣ Testando SynthiaAIFoundation (sistema completo)...")
try:
    from foundation.synthia_ai import SynthiaAIFoundation
    
    # Criar fundação
    foundation_path = Path("SYNTHIA_TEST_FOUNDATION")
    synthia = SynthiaAIFoundation(foundation_path, "SYNTHIA_TEST")
    
    print(f"✅ Fundação criada!")
    print(f"   ID: {synthia.foundation_id}")
    print(f"   Status: {synthia.status.status}")
    
    # Testar análise simples
    print("\n4️⃣ Testando análise inteligente...")
    
    # Criar código de teste
    test_code = '''
def exemplo_seguro():
    """Função segura com boas práticas"""
    return 42

def exemplo_perigoso():
    # CÓDIGO PERIGOSO
    x = eval("2+2")  # RISCO!
    import os
    os.system("dir")  # RISCO!
    return x
'''
    
    # Salvar em arquivo temporário
    test_file = Path("test_code.py")
    test_file.write_text(test_code, encoding="utf-8")
    
    # Analisar com DNA
    print("   🔍 Analisando código com DNA neural...")
    result = dna.analyze_with_neural_genes(test_code)
    
    print(f"   ✅ Análise concluída!")
    print(f"     Nível de risco: {result.get('risk_level', 'UNKNOWN')}")
    print(f"     Score de qualidade: {result.get('quality_score', 0)*100:.1f}%")
    
    # Mostrar algumas recomendações
    recommendations = result.get('recommendations', [])
    if recommendations:
        print(f"\n     💡 Recomendações ({len(recommendations)}):")
        for rec in recommendations[:2]:
            print(f"       • {rec}")
    
    # Limpar
    test_file.unlink()
    
except Exception as e:
    print(f"❌ Erro na fundação: {e}")
    import traceback
    traceback.print_exc()

# 4. Teste de mutação
print("\n5️⃣ Testando mutação do DNA...")
try:
    if 'dna' in locals():
        print("   DNA antes da mutação:")
        for gene_type, gene in list(dna.neural_genes.items())[:2]:
            print(f"     {gene_type.name}: LR={gene.learning_rate:.6f}")
        
        dna.mutate(mutation_rate=0.1)
        
        print("\n   DNA após mutação:")
        for gene_type, gene in list(dna.neural_genes.items())[:2]:
            print(f"     {gene_type.name}: LR={gene.learning_rate:.6f}")
        
        print("✅ Mutação testada com sucesso!")
        
except Exception as e:
    print(f"❌ Erro na mutação: {e}")

# 5. Status final
print("\n" + "="*70)
print("📊 STATUS FINAL DO TESTE")
print("="*70)

# Verificar o que funciona
modules_working = []

if 'foundation' in locals():
    modules_working.append("✅ foundation package")
if 'dna' in locals():
    modules_working.append(f"✅ SynthiaNeuralDNA ({len(dna.neural_genes)} genes)")
if 'synthia' in locals():
    modules_working.append(f"✅ SynthiaAIFoundation ({synthia.status.status})")

if modules_working:
    print("\n🎉 MÓDULOS FUNCIONAIS:")
    for module in modules_working:
        print(f"   {module}")
else:
    print("\n⚠️  Nenhum módulo funcionando corretamente")

print(f"\n📍 Diretório atual: {Path.cwd()}")
print(f"🐍 Python: {sys.version}")

print("\n" + "="*70)
print("🚀 PRÓXIMOS PASSOS:")
print("="*70)
print("1. Instale numpy: pip install numpy")
print("2. Teste completo: python -m pytest tests/")
print("3. Use a CLI: python synthia_cli.py --help")
print("4. Explore: cd foundation && python -c 'import neural_dna; help(neural_dna)'")

print("\n🎯 PARA TESTAR RÁPIDO AGORA:")
print("python -c \"from foundation.neural_dna import SynthiaNeuralDNA; ")
print("dna = SynthiaNeuralDNA(); ")
print("print(f'✅ DNA: {dna.dna_id} com {len(dna.neural_genes)} genes')\"")

print("\n" + "="*70)
print("🧬 SYNTHIA DNA AI PRONTO PARA EVOLUIR!")
print("="*70)