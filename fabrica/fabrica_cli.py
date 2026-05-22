# fabrica_cli.py - Interface estruturada que gera dashboards automaticamente
import os
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional
import webbrowser

class CLIStructured:
    """CLI modular que organiza comandos e gera dashboards"""
    
    def __init__(self, fabrica_core):
        self.fabrica = fabrica_core
        self.modules = {}
        self.command_history = []
        self.dashboard_data = {
            'stats': {},
            'recent_actions': [],
            'resource_health': {},
            'system_status': 'operational'
        }
        
        # Registra módulos padrão
        self._register_default_modules()
    
    def _register_default_modules(self):
        """Registra todos os módulos da CLI"""
        self.modules = {
            # Módulo de recursos
            'resource': {
                'description': 'Gerenciar recursos da fábrica',
                'commands': {
                    'add': self.cmd_resource_add,
                    'list': self.cmd_resource_list,
                    'info': self.cmd_resource_info,
                    'remove': self.cmd_resource_remove
                }
            },
            
            # Módulo de integração
            'integrate': {
                'description': 'Integrar novos recursos',
                'commands': {
                    'from': self.cmd_integrate_from,
                    'auto': self.cmd_integrate_auto,
                    'scan': self.cmd_integrate_scan
                }
            },
            
            # Módulo de dashboard
            'dashboard': {
                'description': 'Visualizar status da fábrica',
                'commands': {
                    'show': self.cmd_dashboard_show,
                    'generate': self.cmd_dashboard_generate,
                    'open': self.cmd_dashboard_open
                }
            },
            
            # Módulo de sistema
            'system': {
                'description': 'Controle do sistema',
                'commands': {
                    'status': self.cmd_system_status,
                    'health': self.cmd_system_health,
                    'logs': self.cmd_system_logs
                }
            },
            
            # Módulo de projetos
            'project': {
                'description': 'Gerenciar projetos',
                'commands': {
                    'create': self.cmd_project_create,
                    'build': self.cmd_project_build,
                    'deploy': self.cmd_project_deploy
                }
            }
        }
    
    def parse_command(self, raw_command: str) -> Dict:
        """
        Parser inteligente que entende comandos naturais
        Suporta:
          synthia resource add python script.py
          synthia integrate from api https://...
          synthia dashboard show --realtime
        """
        parts = raw_command.strip().split()
        
        if not parts:
            return {'error': 'Comando vazio'}
        
        # Remove 'synthia' se presente
        if parts[0] == 'synthia':
            parts = parts[1:]
        
        if not parts:
            return {'help': True}
        
        module_name = parts[0]
        command_name = parts[1] if len(parts) > 1 else None
        args = parts[2:] if len(parts) > 2 else []
        
        return {
            'module': module_name,
            'command': command_name,
            'args': args,
            'raw': raw_command,
            'timestamp': datetime.now().isoformat()
        }
    
    def execute(self, parsed_command: Dict) -> Dict:
        """Executa o comando parseado"""
        module_name = parsed_command['module']
        command_name = parsed_command['command']
        args = parsed_command['args']
        
        # Registra no histórico
        self.command_history.append(parsed_command)
        
        # Comando especial: help
        if module_name == 'help' or not command_name:
            return self._generate_help(module_name)
        
        # Verifica se módulo existe
        if module_name not in self.modules:
            return {
                'error': f'Módulo não encontrado: {module_name}',
                'available_modules': list(self.modules.keys())
            }
        
        module = self.modules[module_name]
        
        # Verifica se comando existe no módulo
        if command_name not in module['commands']:
            return {
                'error': f'Comando não encontrado: {command_name}',
                'available_commands': list(module['commands'].keys())
            }
        
        # Executa o comando
        try:
            result = module['commands'][command_name](args)
            
            # Atualiza dashboard data
            self._update_dashboard_data(parsed_command, result)
            
            # Gera log estruturado
            self._log_action(parsed_command, result)
            
            return result
            
        except Exception as e:
            return {'error': str(e), 'type': 'execution_error'}
    
    # ========== COMANDOS DOS MÓDULOS ==========
    
    def cmd_resource_add(self, args: List[str]) -> Dict:
        """Adiciona um recurso à fábrica"""
        if not args:
            return {'error': 'Especifique o recurso', 'example': 'synthia resource add python script.py'}
        
        resource_path = args[0]
        print(f"🎯 Adicionando recurso: {resource_path}")
        
        # Usa a fábrica core para processar
        result = self.fabrica.arrastar_e_processar(resource_path)
        
        return {
            'action': 'resource_add',
            'resource': resource_path,
            'result': result,
            'next_step': f"Use: synthia resource info {result.get('id', 'ID')}"
        }
    
    def cmd_resource_list(self, args: List[str]) -> Dict:
        """Lista todos os recursos integrados"""
        resources = self.fabrica.status()
        
        formatted = []
        for resource_id, data in resources.items():
            formatted.append({
                'id': resource_id,
                'type': data.get('tipo', 'unknown'),
                'functions': data.get('funcoes', []),
                'endpoint': data.get('endpoint', 'N/A')
            })
        
        return {
            'action': 'resource_list',
            'count': len(resources),
            'resources': formatted,
            'suggestion': 'synthia dashboard generate --html'
        }
    
    def cmd_dashboard_show(self, args: List[str]) -> Dict:
        """Mostra dashboard em tempo real no terminal"""
        resources = self.fabrica.status()
        
        # Dashboard ASCII no terminal
        dashboard_text = f"""
{'='*60}
🏭 DASHBOARD SYNTHIA - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*60}

📊 ESTATÍSTICAS:
   • Recursos integrados: {len(resources)}
   • Comandos hoje: {len([c for c in self.command_history if c['timestamp'].startswith(datetime.now().strftime('%Y-%m-%d'))])}
   • Sistema: {self.dashboard_data['system_status']}

🔧 RECURSOS ATIVOS:
"""
        
        for i, (resource_id, data) in enumerate(resources.items()):
            if i < 5:  # Mostra só os 5 primeiros
                tipo = data.get('tipo', 'unknown')
                endpoint = data.get('endpoint', '')
                funcoes = data.get('funcoes', [])
                
                dashboard_text += f"   [{i+1}] {resource_id:20} | {tipo:15} | {endpoint[:30]:30}\n"
                if funcoes:
                    dashboard_text += f"        📌 Funções: {', '.join(funcoes[:3])}\n"
        
        if len(resources) > 5:
            dashboard_text += f"   ... e mais {len(resources) - 5} recursos\n"
        
        dashboard_text += f"""
🔄 ÚLTIMAS AÇÕES:
"""
        
        for action in self.dashboard_data['recent_actions'][-3:]:
            dashboard_text += f"   • {action['module']}.{action['command']} - {action['timestamp'][11:19]}\n"
        
        dashboard_text += f"""
💡 SUGESTÕES:
   1. synthia dashboard generate --html  (gera dashboard web)
   2. synthia integrate scan .           (escaneia diretório)
   3. synthia project create meus_app    (cria novo projeto)
{'='*60}
"""
        
        print(dashboard_text)
        
        return {
            'action': 'dashboard_show',
            'resources_count': len(resources),
            'dashboard_text': dashboard_text
        }
    
    def cmd_dashboard_generate(self, args: List[str]) -> Dict:
        """Gera dashboard HTML automaticamente"""
        print("🎨 Gerando dashboard HTML...")
        
        html_content = self._generate_html_dashboard()
        
        # Salva arquivo
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"synthia_dashboard_{timestamp}.html"
        
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        print(f"✅ Dashboard salvo como: {filename}")
        print(f"🌐 Abra no navegador ou use: synthia dashboard open")
        
        return {
            'action': 'dashboard_generate',
            'filename': filename,
            'size': len(html_content),
            'open_command': f"synthia dashboard open"
        }
    
    def cmd_dashboard_open(self, args: List[str]) -> Dict:
        """Abre o dashboard no navegador"""
        # Procura o dashboard mais recente
        dashboards = list(Path('.').glob('synthia_dashboard_*.html'))
        
        if not dashboards:
            # Gera um novo se não existir
            result = self.cmd_dashboard_generate([])
            filename = result['filename']
        else:
            # Pega o mais recente
            dashboards.sort(key=os.path.getmtime, reverse=True)
            filename = dashboards[0].name
        
        # Abre no navegador
        abs_path = os.path.abspath(filename)
        webbrowser.open(f'file://{abs_path}')
        
        return {
            'action': 'dashboard_open',
            'filename': filename,
            'url': f'file://{abs_path}',
            'message': 'Dashboard aberto no navegador'
        }
    
    def cmd_integrate_auto(self, args: List[str]) -> Dict:
        """Integra automaticamente tudo em um diretório"""
        path = args[0] if args else '.'
        
        print(f"🔍 Escaneando diretório: {path}")
        
        results = []
        for item in Path(path).iterdir():
            if item.is_file():
                if item.suffix == '.py':
                    result = self.fabrica.arrastar_e_processar(str(item))
                    results.append({
                        'file': item.name,
                        'result': result.get('status', 'error'),
                        'id': result.get('id', 'N/A')
                    })
        
        return {
            'action': 'integrate_auto',
            'scanned_path': path,
            'files_found': len(results),
            'integrated': [r for r in results if r['result'] == 'integrado'],
            'failed': [r for r in results if r['result'] != 'integrado']
        }
    
    # ========== GERADOR DE DASHBOARD HTML ==========
    
    def _generate_html_dashboard(self) -> str:
        """Gera dashboard HTML completo automaticamente"""
        resources = self.fabrica.status()
        
        html = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🏭 Dashboard Synthia</title>
    <style>
        * {{ margin: 0; padding: 0; box-sizing: border-box; }}
        body {{ 
            font-family: 'Segoe UI', system-ui, sans-serif; 
            background: linear-gradient(135deg, #0a0a0a 0%, #1a1a2e 100%);
            color: #e0e0e0;
            min-height: 100vh;
            padding: 20px;
        }}
        .container {{ 
            max-width: 1400px; 
            margin: 0 auto; 
            display: grid;
            grid-template-columns: 300px 1fr;
            gap: 20px;
        }}
        .sidebar {{ 
            background: rgba(30, 30, 46, 0.9);
            border-radius: 15px;
            padding: 25px;
            backdrop-filter: blur(10px);
            border: 1px solid rgba(100, 100, 150, 0.2);
        }}
        .main-content {{ 
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 20px;
        }}
        .card {{ 
            background: rgba(40, 40, 60, 0.8);
            border-radius: 12px;
            padding: 20px;
            border: 1px solid rgba(80, 120, 200, 0.3);
            transition: transform 0.3s, box-shadow 0.3s;
        }}
        .card:hover {{ 
            transform: translateY(-5px);
            box-shadow: 0 10px 30px rgba(0, 100, 255, 0.2);
            border-color: rgba(100, 150, 255, 0.5);
        }}
        h1 {{ 
            color: #4fc3f7; 
            margin-bottom: 10px;
            font-size: 2.2em;
        }}
        h2 {{ 
            color: #64ffda; 
            margin: 20px 0 15px 0;
            font-size: 1.5em;
            border-bottom: 2px solid rgba(100, 255, 218, 0.3);
            padding-bottom: 8px;
        }}
        .stats-grid {{ 
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 15px;
            margin: 20px 0;
        }}
        .stat-box {{ 
            background: rgba(50, 50, 70, 0.6);
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            border: 1px solid rgba(100, 100, 150, 0.2);
        }}
        .stat-value {{ 
            font-size: 2em; 
            font-weight: bold; 
            color: #ff6b6b;
            margin: 5px 0;
        }}
        .resource-list {{ 
            max-height: 400px;
            overflow-y: auto;
        }}
        .resource-item {{ 
            background: rgba(60, 60, 80, 0.5);
            margin: 10px 0;
            padding: 15px;
            border-radius: 8px;
            border-left: 4px solid #4fc3f7;
        }}
        .resource-type {{ 
            display: inline-block;
            background: rgba(79, 195, 247, 0.2);
            color: #4fc3f7;
            padding: 3px 10px;
            border-radius: 12px;
            font-size: 0.85em;
            margin-right: 10px;
        }}
        .command-history {{ 
            font-family: 'Courier New', monospace;
            background: rgba(20, 20, 30, 0.7);
            padding: 15px;
            border-radius: 8px;
            margin-top: 10px;
            max-height: 200px;
            overflow-y: auto;
        }}
        .command-item {{ 
            color: #a5d6a7;
            margin: 5px 0;
            padding: 5px;
            border-bottom: 1px dashed rgba(165, 214, 167, 0.2);
        }}
        .timestamp {{ 
            color: #ffcc80; 
            font-size: 0.9em;
        }}
        .health-indicator {{ 
            width: 12px;
            height: 12px;
            border-radius: 50%;
            display: inline-block;
            margin-right: 8px;
        }}
        .healthy {{ background: #4caf50; }}
        .warning {{ background: #ff9800; }}
        .critical {{ background: #f44336; }}
        .action-buttons {{ 
            margin-top: 25px;
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }}
        .btn {{ 
            background: linear-gradient(135deg, #2196f3 0%, #1976d2 100%);
            color: white;
            border: none;
            padding: 12px 20px;
            border-radius: 8px;
            cursor: pointer;
            font-weight: bold;
            transition: all 0.3s;
            flex: 1;
            min-width: 120px;
        }}
        .btn:hover {{ 
            background: linear-gradient(135deg, #1976d2 0%, #0d47a1 100%);
            transform: scale(1.05);
        }}
        .btn-secondary {{ 
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
        }}
        ::-webkit-scrollbar {{ width: 8px; }}
        ::-webkit-scrollbar-track {{ background: rgba(255, 255, 255, 0.05); }}
        ::-webkit-scrollbar-thumb {{ background: rgba(100, 150, 255, 0.5); border-radius: 4px; }}
        .refresh-info {{ 
            color: #90a4ae; 
            font-size: 0.9em; 
            margin-top: 20px;
            text-align: center;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="sidebar">
            <h1>🏭 Synthia</h1>
            <p style="color: #b0bec5; margin-bottom: 25px;">Fábrica de Automação Inteligente</p>
            
            <div class="stats-grid">
                <div class="stat-box">
                    <div>Recursos</div>
                    <div class="stat-value">{len(resources)}</div>
                    <div style="font-size: 0.9em; color: #90a4ae;">Integrados</div>
                </div>
                <div class="stat-box">
                    <div>Comandos</div>
                    <div class="stat-value">{len(self.command_history)}</div>
                    <div style="font-size: 0.9em; color: #90a4ae;">Executados</div>
                </div>
                <div class="stat-box">
                    <div>Status</div>
                    <div>
                        <span class="health-indicator healthy"></span>
                        <span class="stat-value" style="font-size: 1.5em;">Ativo</span>
                    </div>
                </div>
            </div>
            
            <h2>Sistema</h2>
            <div style="margin-bottom: 15px;">
                <div><span class="health-indicator healthy"></span> Núcleo: Operacional</div>
                <div><span class="health-indicator healthy"></span> Integrador: Ativo</div>
                <div><span class="health-indicator healthy"></span> Memória: Estável</div>
            </div>
            
            <div class="action-buttons">
                <button class="btn" onclick="refreshDashboard()">🔄 Atualizar</button>
                <button class="btn btn-secondary" onclick="showHelp()">❓ Ajuda</button>
                <button class="btn btn-secondary" onclick="exportData()">📤 Exportar</button>
            </div>
            
            <div class="refresh-info">
                Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}<br>
                Atualize a página para dados em tempo real
            </div>
        </div>
        
        <div class="main-content">
            <div class="card">
                <h2>📊 Visão Geral</h2>
                <p>Dashboard gerado automaticamente pela fábrica Synthia. Todos os dados são coletados em tempo real dos recursos integrados.</p>
                
                <div style="margin: 20px 0; padding: 15px; background: rgba(0, 150, 255, 0.1); border-radius: 8px;">
                    <strong>🚀 Próximos Passos Sugeridos:</strong>
                    <ul style="margin-top: 10px; padding-left: 20px;">
                        <li>Integre mais recursos com <code>synthia resource add</code></li>
                        <li>Gere um novo projeto com <code>synthia project create</code></li>
                        <li>Escaneie um diretório com <code>synthia integrate scan</code></li>
                    </ul>
                </div>
            </div>
            
            <div class="card">
                <h2>🔧 Recursos Integrados</h2>
                <div class="resource-list">
        """
        
        # Lista de recursos
        for i, (resource_id, data) in enumerate(resources.items()):
            tipo = data.get('tipo', 'unknown')
            endpoint = data.get('endpoint', '')
            funcoes = data.get('funcoes', [])
            
            tipo_display = {
                'python_script': '🐍 Python',
                'api_endpoint': '🌐 API',
                'cli_command': '💻 CLI',
                'unknown': '❓ Desconhecido'
            }.get(tipo, tipo)
            
            html += f"""
                    <div class="resource-item">
                        <strong>{resource_id}</strong>
                        <span class="resource-type">{tipo_display}</span>
                        <div style="margin-top: 8px; font-size: 0.9em; color: #b0bec5;">
                            {endpoint if endpoint else 'Local script'}
                        </div>
            """
            
            if funcoes:
                html += f"""
                        <div style="margin-top: 8px;">
                            <em>Funções disponíveis:</em>
                            <div style="display: flex; flex-wrap: wrap; gap: 5px; margin-top: 5px;">
                """
                for func in funcoes[:5]:  # Mostra até 5 funções
                    html += f"""<span style="background: rgba(100, 255, 218, 0.1); padding: 2px 8px; border-radius: 10px; font-size: 0.85em;">{func}</span>"""
                if len(funcoes) > 5:
                    html += f"""<span style="color: #90a4ae;">+{len(funcoes)-5} mais</span>"""
                html += "</div></div>"
            
            html += "</div>"
        
        html += """
                </div>
            </div>
            
            <div class="card">
                <h2>🔄 Histórico de Comandos</h2>
                <div class="command-history">
        """
        
        # Histórico de comandos
        for cmd in self.command_history[-10:]:  # Últimos 10 comandos
            html += f"""
                    <div class="command-item">
                        <span class="timestamp">{cmd['timestamp'][11:19]}</span>
                        <code>synthia {cmd['module']} {cmd['command']} {' '.join(cmd['args'][:3])}{'...' if len(cmd['args']) > 3 else ''}</code>
                    </div>
            """
        
        html += """
                </div>
            </div>
            
            <div class="card">
                <h2>⚙️ Ações Rápidas</h2>
                <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-top: 15px;">
                    <button class="btn" onclick="runCommand('resource list')">📋 Listar Recursos</button>
                    <button class="btn" onclick="runCommand('dashboard generate')">🎨 Gerar Dashboard</button>
                    <button class="btn" onclick="runCommand('system status')">📊 Status Sistema</button>
                    <button class="btn" onclick="runCommand('integrate auto .')">🔍 Auto-Integrar</button>
                </div>
                
                <div style="margin-top: 20px; padding: 15px; background: rgba(255, 193, 7, 0.1); border-radius: 8px;">
                    <strong>💡 Dica Rápida:</strong>
                    <p style="margin-top: 8px; font-size: 0.95em;">
                        Use <code>synthia [módulo] [comando] --help</code> para ajuda específica.
                        Exemplo: <code>synthia resource --help</code>
                    </p>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        function refreshDashboard() {{
            location.reload();
        }}
        
        function showHelp() {{
            alert('Comandos disponíveis:\\n\\n' +
                  '• synthia resource [add|list|info|remove]\\n' +
                  '• synthia integrate [from|auto|scan]\\n' +
                  '• synthia dashboard [show|generate|open]\\n' +
                  '• synthia system [status|health|logs]\\n' +
                  '\\nUse --help após qualquer comando para mais informações.');
        }}
        
        function exportData() {{
            const data = {{
                resources: {json.dumps(list(resources.keys()), indent=2)},
                stats: {{
                    total_resources: {len(resources)},
                    total_commands: {len(self.command_history)},
                    generated_at: '{datetime.now().isoformat()}'
                }}
            }};
            
            const blob = new Blob([JSON.stringify(data, null, 2)], {{type: 'application/json'}});
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = 'synthia_export.json';
            a.click();
            URL.revokeObjectURL(url);
        }}
        
        function runCommand(command) {{
            alert(`Executando: synthia ${{command}}\\n\\n(No terminal real: synthia ${{command}})`);
        }}
        
        // Auto-refresh a cada 60 segundos
        setTimeout(refreshDashboard, 60000);
        
        console.log('🏭 Dashboard Synthia carregado com sucesso!');
        console.log('Recursos integrados:', {len(resources)});
    </script>
</body>
</html>
"""
        
        return html
    
    # ========== UTILITÁRIOS ==========
    
    def _generate_help(self, module_name=None):
        """Gera help automático"""
        if not module_name:
            # Help geral
            help_text = "🏭 SYNTHIA - Sistema de Automação Inteligente\n\n"
            help_text += "MÓDULOS DISPONÍVEIS:\n"
            
            for mod_name, mod_data in self.modules.items():
                help_text += f"  {mod_name:12} - {mod_data['description']}\n"
            
            help_text += "\nUSO: synthia [módulo] [comando] [argumentos]\n"
            help_text += "EXEMPLOS:\n"
            help_text += "  synthia resource add python script.py\n"
            help_text += "  synthia dashboard show\n"
            help_text += "  synthia integrate auto .\n"
            help_text += "\nPara ajuda específica: synthia [módulo] --help"
            
            return {'help': help_text}
        
        else:
            # Help de módulo específico
            if module_name in self.modules:
                mod = self.modules[module_name]
                help_text = f"📚 AJUDA DO MÓDULO: {module_name}\n\n"
                help_text += f"{mod['description']}\n\n"
                help_text += "COMANDOS:\n"
                
                for cmd_name, cmd_func in mod['commands'].items():
                    help_text += f"  {cmd_name:15} - {cmd_func.__doc__ or 'Sem descrição'}\n"
                
                return {'help': help_text}
            else:
                return {'error': f'Módulo não encontrado: {module_name}'}
    
    def _update_dashboard_data(self, command: Dict, result: Dict):
        """Atualiza dados do dashboard"""
        # Atualiza ações recentes
        self.dashboard_data['recent_actions'].append({
            'module': command['module'],
            'command': command['command'],
            'timestamp': command['timestamp'],
            'success': 'error' not in result
        })
        
        # Mantém só as últimas 50 ações
        if len(self.dashboard_data['recent_actions']) > 50:
            self.dashboard_data['recent_actions'] = self.dashboard_data['recent_actions'][-50:]
    
    def _log_action(self, command: Dict, result: Dict):
        """Registra ação em log estruturado"""
        log_entry = {
            'timestamp': command['timestamp'],
            'command': command['raw'],
            'result': 'success' if 'error' not in result else 'error',
            'details': result
        }
        
        # Salva em arquivo JSON (append)
        log_file = 'synthia_commands.log.json'
        try:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(log_entry, ensure_ascii=False) + '\n')
        except:
            pass  # Não quebra se não conseguir salvar log

# ========== INTERFACE DO USUÁRIO ==========

def main():
    """Função principal da CLI"""
    from fabrica_dia1 import FabricaDia1  # Importa a fábrica core
    
    print("="*60)
    print("🏭 SYNTHIA - Fábrica de Automação Inteligente")
    print("="*60)
    print("Digite comandos (ex: 'resource add script.py')")
    print("Ou 'help' para ajuda, 'exit' para sair")
    print("-"*60)
    
    # Inicializa fábrica e CLI
    fabrica_core = FabricaDia1()
    cli = CLIStructured(fabrica_core)
    
    # Modo interativo
    while True:
        try:
            # Prompt colorido
            user_input = input("\n🤖 synthia> ").strip()
            
            if user_input.lower() in ['exit', 'quit', 'q']:
                print("\n👋 Até logo! Dashboard salvo automaticamente.")
                # Gera dashboard final
                cli.cmd_dashboard_generate([])
                break
            
            if user_input.lower() in ['help', '?', '']:
                result = cli.execute({'module': 'help', 'command': None, 'args': []})
                if 'help' in result:
                    print(result['help'])
                continue
            
            # Parse e executa
            parsed = cli.parse_command(user_input)
            result = cli.execute(parsed)
            
            # Mostra resultado
            if 'help' in result:
                print(result['help'])
            elif 'error' in result:
                print(f"❌ Erro: {result['error']}")
                if 'available_modules' in result:
                    print(f"   Módulos disponíveis: {', '.join(result['available_modules'])}")
            elif 'action' in result:
                # Sucesso - mostra resumo
                action = result['action']
                if action == 'resource_add':
                    print(f"✅ Recurso integrado: {result.get('resource')}")
                    if 'result' in result and 'id' in result['result']:
                        print(f"   ID: {result['result']['id']}")
                elif action == 'resource_list':
                    print(f"📋 Recursos encontrados: {result.get('count', 0)}")
                    for res in result.get('resources', [])[:5]:
                        print(f"   • {res['id']} ({res['type']})")
                elif action == 'dashboard_generate':
                    print(f"🎨 Dashboard gerado: {result.get('filename')}")
                elif action == 'dashboard_open':
                    print(f"🌐 {result.get('message', 'Dashboard aberto')}")
                else:
                    print(f"✅ Comando executado: {action}")
            
            # Mostra sempre a sugestão se houver
            if 'suggestion' in result:
                print(f"💡 Sugestão: {result['suggestion']}")
            
        except KeyboardInterrupt:
            print("\n\n⚠️  Interrompido. Use 'exit' para sair graciosamente.")
        except Exception as e:
            print(f"💥 Erro inesperado: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main(), aguarde nao escreva nada