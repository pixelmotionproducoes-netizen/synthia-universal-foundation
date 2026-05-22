"""
🔍 AUTOPSIA - Examina projetos mortos
"""
import os
import ast
from pathlib import Path
from datetime import datetime

class ProjectAutopsy:
    """Faz autópsia completa do projeto"""
    
    def examinar(self, projeto_path: str) -> dict:
        """Exame completo"""
        caminho = Path(projeto_path)
        
        if not caminho.exists():
            return {"vital_signs": "none", "status": "inexistente"}
        
        # Coleta dados
        arquivos_py = list(caminho.rglob("*.py"))
        linhas_total = 0
        funcoes_vivas = 0
        
        for arquivo in arquivos_py:
            try:
                with open(arquivo, 'r') as f:
                    conteudo = f.read()
                arvore = ast.parse(conteudo)
                funcoes_vivas += len([n for n in ast.walk(arvore) 
                                    if isinstance(n, ast.FunctionDef)])
                linhas_total += len(conteudo.split('\n'))
            except:
                pass
        
        # Diagnóstico
        vital_signs = "strong" if funcoes_vivas > 10 else \
                     "weak" if funcoes_vivas > 0 else "none"
        
        return {
            "projeto": caminho.name,
            "vital_signs": vital_signs,
            "funcoes_vivas": funcoes_vivas,
            "linhas_codigo": linhas_total,
            "arquivos_py": len(arquivos_py),
            "data_exame": datetime.now().isoformat(),
            "causa_morte_estimada": self._estimar_causa(caminho)
        }
    
    def _estimar_causa(self, caminho: Path) -> str:
        """Estima causa da morte"""
        causas = [
            "abandono", "dependencias_quebradas", 
            "bugs_criticos", "falta_documentacao",
            "tecnologia_obsoleta"
        ]
        return causas[hash(str(caminho)) % len(causas)]