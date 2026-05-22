# Teste b sico da F brica 
import sys 
from fabrica.fabrica_core import FabricaDia1 
 
print("?? TESTANDO FµBRICA") 
fabrica = FabricaDia1() 
 
# Teste 1: Inicializa‡Æo 
print("? 1. F brica inicializada") 
 
# Teste 2: Adicionar recurso 
import tempfile 
with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f: 
    f.write('print("teste")') 
    test_file = f.name 
 
resultado = fabrica.arrastar_e_processar(test_file) 
if resultado.get('status') == 'integrado': 
    print("? 2. Recurso integrado") 
else: 
    print(f"? 2. Falha: {resultado.get('error')}") 
 
import os 
os.unlink(test_file) 
 
# Teste 3: Listar recursos 
recursos = fabrica.listar_recursos() 
print(f"? 3. Recursos listados: {len(recursos)}") 
 
