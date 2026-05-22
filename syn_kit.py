# syn_kit.py - Kit Universal de Utilidades para Synthia
import os
import sys
import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import traceback

class SynKit:
    """Kit universal com utilitários reutilizáveis"""
    
    @staticmethod
    def safe_backup(filepath: str, tag: str = "auto") -> str:
        """Cria backup seguro de qualquer arquivo"""
        if not os.path.exists(filepath):
            return ""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = f"{filepath}.backup_{tag}_{timestamp}"
        
        try:
            shutil.copy2(filepath, backup_file)
            print(f"📦 Backup: {backup_file}")
            return backup_file
        except Exception as e:
            print(f"❌ Erro no backup: {e}")
            return ""
    
    @staticmethod
    def analyze_py_file(filepath: str) -> Dict:
        """Analisa arquivo Python em busca de problemas"""
        result = {
            'file': filepath,
            'exists': False,
            'lines': 0,
            'missing_methods': [],
            'syntax_ok': False
        }
        
        if not os.path.exists(filepath):
            return result
        
        result['exists'] = True
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                lines = content.split('\n')
                result['lines'] = len(lines)
            
            # Verificar sintaxe
            compile(content, filepath, 'exec')
            result['syntax_ok'] = True
            
            # Verificar métodos que são chamados mas não definidos
            import re
            
            # Métodos registrados (padrão: 'nome': self.metodo)
            registered = re.findall(r"'(\w+)':\s*self\.(cmd_\w+)", content)
            
            # Métodos definidos
            defined = re.findall(r'def (cmd_\w+)', content)
            
            # Encontrar faltantes
            for reg_name, reg_method in registered:
                if reg_method not in defined:
                    result['missing_methods'].append({
                        'name': reg_method,
                        'called_as': reg_name,
                        'fix_suggestion': f"def {reg_method}(self, args): return {{'status': 'ok'}}"
                    })
            
            return result
            
        except SyntaxError as e:
            result['error'] = f"Sintaxe: {e}"
            return result
        except Exception as e:
            result['error'] = f"Análise: {e}"
            return result
    
    @staticmethod
    def create_minimal_panel(data: Dict) -> str:
        """Cria painel HTML mínimo"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>Synthia Panel</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        .panel {{ background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
        .status {{ padding: 10px; margin: 10px 0; border-radius: 5px; }}
        .ok {{ background: #d4edda; color: #155724; }}
        .error {{ background: #f8d7da; color: #721c24; }}
        .warning {{ background: #fff3cd; color: #856404; }}
        .stats {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; }}
        .stat-box {{ padding: 15px; text-align: center; background: #e9ecef; border-radius: 5px; }}
    </style>
</head>
<body>
    <div class="panel">
        <h1>🏭 Synthia Universal Foundation</h1>
        <p>Painel mínimo | {timestamp}</p>
        
        <div class="stats">
            <div class="stat-box">
                <h3>Arquivos</h3>
                <p>{data.get('file_count', 0)}</p>
            </div>
            <div class="stat-box">
                <h3>Status</h3>
                <p>{data.get('status', 'unknown')}</p>
            </div>
            <div class="stat-box">
                <h3>Última Atualização</h3>
                <p>{timestamp}</p>
            </div>
        </div>
        
        <h2>Status do Sistema</h2>
        """
        
        # Adicionar status específicos
        for item in data.get('status_items', []):
            status_class = item.get('type', 'ok')
            html += f"""
            <div class="status {status_class}">
                <strong>{item.get('title', 'Item')}:</strong>
                {item.get('message', '')}
            </div>
            """
        
        html += f"""
        <h2>Ações</h2>
        <button onclick="location.reload()">🔄 Atualizar</button>
        <button onclick="alert('Painel mínimo funcionando!')">ℹ️ Info</button>
        
        <h2>Dados do Sistema</h2>
        <pre>{json.dumps(data, indent=2, ensure_ascii=False)}</pre>
    </div>
    
    <script>
        // Auto-refresh a cada 30 segundos
        setTimeout(() => location.reload(), 30000);
        console.log('Painel Synthia carregado');
    </script>
</body>
</html>"""
        
        return html

# Funções rápidas (atalhos)
def backup_file(filepath: str) -> str:
    """Atalho para backup rápido"""
    return SynKit.safe_backup(filepath, "quick")

def check_cli_health() -> Dict:
    """Verifica saúde da CLI"""
    return SynKit.analyze_py_file("fabrica/fabrica_cli.py")

if __name__ == "__main__":
    print("🔧 SynKit - Kit Universal de Utilitários")
    print("Comandos disponíveis via importação")