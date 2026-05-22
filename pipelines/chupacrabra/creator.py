"""
👶 CREATOR - Cria projeto filho
"""
import json
import shutil
from pathlib import Path
from datetime import datetime

class OffspringCreator:
    """Cria projeto filho a partir do DNA"""
    
    def criar_filho(self, dna: dict, recomendacoes: dict, projeto_pai: str) -> dict:
        """Cria novo projeto ressuscitado"""
        
        # Gera ID único
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filho_id = f"synthia_{timestamp}_{dna['hash'][:6]}"
        
        # Cria diretório
        pasta_filho = Path("chupacabra_filhos") / filho_id
        pasta_filho.mkdir(parents=True, exist_ok=True)
        
        # Cria estrutura básica
        self._criar_estrutura(pasta_filho, dna, recomendacoes)
        
        # Cria metadados
        metadados = {
            "id": filho_id,
            "nome": filho_id.replace("_", " ").title(),
            "pasta": str(pasta_filho),
            "pai": projeto_pai,
            "data_criacao": datetime.now().isoformat(),
            "dna_hash": dna["hash"],
            "modelo_ia": recomendacoes.get("modelo", "ollama:llama3"),
            "recomendacoes": recomendacoes.get("sugestoes", []),
            "funcoes_herdadas": len(dna.get("funcoes_uteis", [])),
            "classes_herdadas": len(dna.get("classes_validas", []))
        }
        
        # Salva metadados
        with open(pasta_filho / "chupacabra_manifest.json", "w") as f:
            json.dump(metadados, f, indent=2)
        
        return metadados
    
    def _criar_estrutura(self, pasta: Path, dna: dict, recomendacoes: dict):
        """Cria estrutura do projeto filho"""
        
        # README
        readme = f"""# 🧬 {pasta.name.upper()}

## PROJETO RESSUSCITADO POR CHUPACABRA

**Projeto Pai:** {dna.get('projeto_pai', 'Desconhecido')}
**Data de Criação:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**DNA Hash:** {dna.get('hash', 'N/A')}

### 🧬 HERANÇA GENÉTICA
- Funções herdadas: {len(dna.get('funcoes_uteis', []))}
- Classes herdadas: {len(dna.get('classes_validas', []))}
- Padrões detectados: {len(dna.get('padroes_encontrados', []))}

### 🤖 RECOMENDAÇÕES DA IA
{chr(10).join(f'- {r}' for r in recomendacoes.get('sugestoes', ['Nenhuma']))}

### 🚀 COMO USAR
```bash
cd {pasta.name}
python main.py