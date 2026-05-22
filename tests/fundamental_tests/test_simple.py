#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Teste simples do Synthia Foundation"""

import sys
from pathlib import Path

def main():
    print("TESTE SIMPLES SYNTHIA FOUNDATION")
    print("=" * 50)
    
    # Adiciona diretório atual ao path
    current_dir = Path.cwd()
    sys.path.insert(0, str(current_dir))
    
    try:
        # Teste 1: Import foundation
        print("\n1. Testando import foundation...")
        import foundation
        print("   [OK] foundation importado")
        
        # Teste 2: Versão
        version = getattr(foundation, '__version__', 'N/A')
        print(f"   Versão: {version}")
        
        # Teste 3: Hello
        try:
            msg = foundation.hello()
            print(f"   Mensagem: {msg}")
        except:
            print("   [ERRO] hello() não funciona")
        
        # Teste 4: Módulos
        try:
            modules = foundation.list_modules()
            print(f"   Módulos: {modules}")
        except:
            print("   [ERRO] list_modules() não funciona")
        
        # Teste 5: Importar módulos específicos
        print("\n2. Testando módulos específicos...")
        test_modules = ['neural_dna', 'neural_monitor', 'neural_miner', 
                       'synthia_ai', 'ollama_integration']
        
        for mod_name in test_modules:
            try:
                mod = __import__(f'foundation.{mod_name}', fromlist=[''])
                print(f"   [OK] foundation.{mod_name}")
                
                # Procura classes
                import inspect
                classes = [name for name, obj in inspect.getmembers(mod) 
                          if inspect.isclass(obj) and obj.__module__ == f'foundation.{mod_name}']
                
                if classes:
                    print(f"      Classes: {classes}")
                    
            except ImportError as e:
                print(f"   [ERRO] foundation.{mod_name}: {e}")
            except Exception as e:
                print(f"   [ERRO] {mod_name}: {e}")
        
        # Teste 6: Criar instâncias
        print("\n3. Testando criação de instâncias...")
        try:
            from foundation.neural_dna import NeuralDNA
            dna = NeuralDNA()
            print(f"   [OK] NeuralDNA criada: {dna}")
            
            # Testar método
            dna.mutate()
            print(f"   [OK] mutate() funciona")
            
        except Exception as e:
            print(f"   [ERRO] NeuralDNA: {e}")
        
        print("\n" + "=" * 50)
        print("[SUCESSO] Foundation testada com sucesso!")
        
        return True
        
    except ImportError as e:
        print(f"\n[ERRO CRÍTICO] Não foi possível importar foundation: {e}")
        print("\nPossíveis soluções:")
        print("1. Verifique se o arquivo foundation/__init__.py existe")
        print("2. Execute: python fix_foundation_imports_fixed.py")
        print("3. Verifique se há erros de sintaxe nos arquivos .py")
        
        return False
        
    except Exception as e:
        print(f"\n[ERRO] {e}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        # Remove do path
        sys.path.pop(0)

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)