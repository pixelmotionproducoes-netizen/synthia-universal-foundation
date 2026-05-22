"""
🧬 HARVESTER - Coleta DNA funcional
"""
import ast
import hashlib
from pathlib import Path

class DNAHarvester:
    """Coleta material genético do projeto"""
    
    def coletar(self, projeto_path: str, relatorio: dict) -> dict:
        """Coleta DNA reutilizável"""
        caminho = Path(projeto_path)
        
        dna = {
            "funcoes_uteis": [],
            "classes_validas": [],
            "imports_ativos": [],
            "padroes_encontrados": [],
            "configs_uteis": []
        }
        
        # Varre arquivos Python
        for arquivo in caminho.rglob("*.py"):
            try:
                with open(arquivo, 'r') as f:
                    conteudo = f.read()
                
                arvore = ast.parse(conteudo)
                
                # Funções
                for node in ast.walk(arvore):
                    if isinstance(node, ast.FunctionDef):
                        dna["funcoes_uteis"].append({
                            "nome": node.name,
                            "arquivo": str(arquivo.relative_to(caminho))
                        })
                    
                    elif isinstance(node, ast.ClassDef):
                        dna["classes_validas"].append({
                            "nome": node.name,
                            "arquivo": str(arquivo.relative_to(caminho))
                        })
            except:
                pass
        
        # Hash do DNA
        dna_hash = hashlib.md5(str(dna).encode()).hexdigest()
        dna["hash"] = dna_hash[:16]
        
        return dna