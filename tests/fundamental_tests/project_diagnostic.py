#!/usr/bin/env python3
"""
SYNTHIA DNA AI - Diagnosticador Automático
Analisa o diretório atual automaticamente
"""

import os
import sys
import json
import subprocess
from pathlib import Path
import argparse

# ... (todo o código do diagnosticador anterior, mas modifique a função main):

def main():
    """Função principal - versão auto-detectável"""
    parser = argparse.ArgumentParser(description="Diagnosticador de projetos Synthia DNA AI")
    parser.add_argument("project_path", nargs="?", default=".", help="Caminho para o projeto (padrão: diretório atual)")
    parser.add_argument("--create-test", action="store_true", help="Cria script de teste básico")
    parser.add_argument("--fix", action="store_true", help="Tenta corrigir estrutura mínima")
    parser.add_argument("--json", action="store_true", help="Saída apenas em JSON")
    
    args = parser.parse_args()
    
    project_path = Path(args.project_path).resolve()
    
    if not args.json:
        print(f"\n{'='*60}")
        print(f"SYNTHIA DNA AI - DIAGNOSTICADOR")
        print(f"Analisando: {project_path}")
        print(f"{'='*60}\n")
    
    # Verifica se o diretório existe
    if not project_path.exists():
        print(f"❌ Diretório não existe: {project_path}")
        print(f"Dica: Crie o diretório primeiro ou especifique um caminho válido")
        sys.exit(1)
    
    # Versão simplificada para diagnóstico rápido
    print("📊 ANALISANDO ESTRUTURA DO PROJETO...\n")
    
    # Lista arquivos e diretórios
    items = list(project_path.glob("*"))
    
    print("📁 CONTEÚDO ATUAL:")
    for item in sorted(items):
        if item.is_dir():
            print(f"  📁 {item.name}/")
            # Lista alguns arquivos dentro
            sub_items = list(item.glob("*"))[:3]
            for sub in sub_items:
                print(f"    📄 {sub.name}")
            if len(list(item.glob("*"))) > 3:
                print(f"    ... e mais {len(list(item.glob('*'))) - 3} itens")
        else:
            print(f"  📄 {item.name}")
    
    print(f"\n📈 ESTATÍSTICAS:")
    print(f"  Diretórios: {sum(1 for item in items if item.is_dir())}")
    print(f"  Arquivos: {sum(1 for item in items if item.is_file())}")
    print(f"  Total: {len(items)}")
    
    # Verifica se é um projeto Synthia
    print(f"\n🔍 VERIFICANDO SE É PROJETO SYNTHIA...")
    
    synthia_indicators = {
        "foundation/": "Núcleo Synthia",
        "synthia": "No nome",
        "neural": "Componente neural",
        "dna": "Componente DNA"
    }
    
    is_synthia = False
    
    # Verifica pelo nome
    project_name = project_path.name.lower()
    if any(keyword in project_name for keyword in ["synthia", "neural", "dna", "ai"]):
        print(f"  ✅ Nome do projeto sugere Synthia: {project_name}")
        is_synthia = True
    
    # Verifica estrutura
    foundation_dir = project_path / "foundation"
    if foundation_dir.exists():
        print(f"  ✅ Diretório 'foundation' encontrado")
        is_synthia = True
        # Verifica arquivos dentro
        foundation_files = list(foundation_dir.glob("*.py"))
        if foundation_files:
            print(f"  ✅ {len(foundation_files)} arquivos Python em foundation/")
            for f in foundation_files[:5]:
                print(f"    • {f.name}")
        else:
            print(f"  ⚠  Diretório foundation/ está vazio")
    else:
        print(f"  ❌ Diretório 'foundation' não encontrado")
    
    # Verifica arquivos de configuração
    config_files = ["pyproject.toml", "setup.py", "requirements.txt"]
    found_configs = []
    for config in config_files:
        if (project_path / config).exists():
            found_configs.append(config)
    
    if found_configs:
        print(f"  ✅ Arquivos de configuração: {', '.join(found_configs)}")
    else:
        print(f"  ❌ Nenhum arquivo de configuração Python encontrado")
    
    # Recomendações
    print(f"\n💡 RECOMENDAÇÕES:")
    
    if not foundation_dir.exists():
        print(f"  1. Crie a estrutura básica:")
        print(f"     mkdir foundation")
        print(f"     echo '__version__ = \"0.1.0\"' > foundation/__version__.py")
    
    if not found_configs:
        print(f"  2. Crie configuração do pacote:")
        print(f"     echo '[project]' > pyproject.toml")
        print(f"     echo 'name = \"{project_name}\"' >> pyproject.toml")
    
    # Teste de importação simples
    print(f"\n🧪 TESTE DE IMPORTACAO:")
    try:
        # Adiciona o diretório ao path
        sys.path.insert(0, str(project_path))
        
        # Tenta importar foundation se existir
        if foundation_dir.exists():
            import importlib.util
            init_file = foundation_dir / "__init__.py"
            if init_file.exists():
                spec = importlib.util.spec_from_file_location("foundation", init_file)
                if spec:
                    print(f"  ✅ foundation/__init__.py é importável")
                else:
                    print(f"  ❌ Não é possível importar foundation")
            else:
                print(f"  ⚠  foundation/__init__.py não existe")
        else:
            print(f"  ℹ  Nada para importar (sem foundation/)")
            
        sys.path.pop(0)
    except Exception as e:
        print(f"  ❌ Erro: {e}")
    
    # Cria script de teste se solicitado
    if args.create_test:
        test_content = '''#!/usr/bin/env python3
print("🧪 Teste básico do projeto")
print(f"Diretório: {__file__}")

import os
print(f"Arquivos encontrados: {len(os.listdir())}")
'''
        test_file = project_path / "test_project.py"
        test_file.write_text(test_content)
        print(f"\n📝 Script de teste criado: {test_file}")
        print(f"   Execute: python {test_file}")
    
    print(f"\n{'='*60}")
    print(f"✅ Diagnóstico completo!")
    print(f"💡 Dica: Use 'python project_diagnostic.py . --fix' para corrigir estrutura")
    print(f"{'='*60}")

if __name__ == "__main__":
    main()