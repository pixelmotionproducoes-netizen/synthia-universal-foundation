#!/usr/bin/env python3
"""
🐉 CHUPACABRA - Ressuscitador de Projetos
Synthia Universal Foundation
"""
import sys
import asyncio
from pathlib import Path
import json
from datetime import datetime

# Imports internos
from autopsy import ProjectAutopsy
from harvester import DNAHarvester
from creator import OffspringCreator
from connector import AI_Connector

class Chupacabra:
    """Pipeline principal Chupacabra"""
    
    def __init__(self):
        print("""
        ╔══════════════════════════════════════════╗
        ║           🐉 CHUPACABRA v1.0             ║
        ║    Synthia Universal Foundation          ║
        ╚══════════════════════════════════════════╝
        """)
        
        self.autopsy = ProjectAutopsy()
        self.harvester = DNAHarvester()
        self.creator = OffspringCreator()
        self.ai = AI_Connector()
    
    async def ressuscitar(self, projeto_morto: str, modelo_ia: str = None):
        """Ressuscita um projeto morto"""
        
        print(f"\n🔍 [1/4] ANALISANDO: {projeto_morto}")
        relatorio = self.autopsy.examinar(projeto_morto)
        
        if relatorio["vital_signs"] == "none":
            print("💀 Projeto sem vida - abortando")
            return None
        
        print(f"🧬 [2/4] EXTRAINDO DNA")
        dna = self.harvester.coletar(projeto_morto, relatorio)
        
        print(f"🤖 [3/4] CONSULTANDO IA")
        recomendacoes = await self.ai.consultar(relatorio, dna, modelo_ia)
        
        print(f"👶 [4/4] CRIANDO FILHO")
        filho = self.creator.criar_filho(dna, recomendacoes, projeto_morto)
        
        return filho

def main():
    """CLI Principal"""
    if len(sys.argv) < 2:
        print("""
        🐉 USO: chupacabra <projeto_morto> [modelo_ia]
        
        📦 EXEMPLOS:
          chupacabra ./api_morta
          chupacabra ./app_quebrada ollama:llama3
          chupacabra ./lib_antiga openai:gpt-4
        
        🎯 MODELOS:
          ollama:llama3    (padrão)
          ollama:codellama
          openai:gpt-4
          anthropic:claude
        """)
        sys.exit(1)
    
    # Cria pipeline
    chupa = Chupacabra()
    
    # Pega argumentos
    projeto = sys.argv[1]
    modelo = sys.argv[2] if len(sys.argv) > 2 else "ollama:llama3"
    
    # Executa
    resultado = asyncio.run(chupa.ressuscitar(projeto, modelo))
    
    # Resultado
    if resultado:
        print(f"""
        ╔══════════════════════════════════════════╗
        ║          ✅ RESSURREIÇÃO CONCLUÍDA       ║
        ╚══════════════════════════════════════════╝
        
        🧬 FILHO: {resultado['nome']}
        📁 PASTA: {resultado['pasta']}
        🧬 DNA: {resultado['dna_hash'][:8]}...
        🤖 IA: {resultado['modelo_ia']}
        
        🚀 PARA EXECUTAR:
          cd {resultado['pasta']}
          python main.py
        
        📋 PARA VER DETALHES:
          cat {resultado['pasta']}/DNA_REPORT.md
        """)
    else:
        print("❌ Falha na ressurreição")

if __name__ == "__main__":
    main()