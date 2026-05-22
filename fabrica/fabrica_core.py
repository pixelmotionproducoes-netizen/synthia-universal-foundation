#!/usr/bin/env python3
"""
🏭 FABRICA DIA 1 - Núcleo da Fábrica de Automação Synthia
Sistema central para integração e processamento de recursos
"""

import os
import json
import uuid
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
import inspect
import importlib.util

class FabricaDia1:
    """
    Núcleo da fábrica de automação Synthia
    
    Funcionalidades:
    - Integração de recursos (scripts, APIs, dados)
    - Processamento automático
    - Gerenciamento de recursos integrados
    - Sistema de plugins
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Inicializa a fábrica
        
        Args:
            config_path: Caminho para arquivo de configuração
        """
        self.resources = {}  # ID -> Resource data
        self.plugins = {}    # Plugin name -> Plugin instance
        self.processors = {} # Processor type -> Processor function
        self.history = []    # Histórico de operações
        
        # Configuração
        self.config = {
            'auto_discover': True,
            'max_file_size_mb': 100,
            'allowed_extensions': ['.py', '.js', '.json', '.yaml', '.md', '.txt'],
            'resource_timeout': 30,
            'log_level': 'INFO'
        }
        
        # Carrega configuração personalizada se fornecida
        if config_path and Path(config_path).exists():
            self._load_config(config_path)
        
        # Registra processadores padrão
        self._register_default_processors()
        
        # Inicializa plugins
        self._discover_plugins()
        
        print(f"🏭 Fábrica Dia 1 inicializada | Recursos: 0 | Plugins: {len(self.plugins)}")
    
    def _load_config(self, config_path: str):
        """Carrega configuração de arquivo"""
        try:
            with open(config_path, 'r') as f:
                user_config = json.load(f)
                self.config.update(user_config)
        except Exception as e:
            print(f"⚠️  Erro ao carregar configuração: {e}")
    
    def _register_default_processors(self):
        """Registra processadores padrão da fábrica"""
        
        # Processador de scripts Python
        def process_python_script(filepath: str, content: str) -> Dict:
            """Processa script Python"""
            return {
                'type': 'python_script',
                'functions': self._extract_python_functions(content),
                'classes': self._extract_python_classes(content),
                'imports': self._extract_python_imports(content),
                'lines': len(content.split('\n')),
                'complexity': 'medium'  # Simplificado
            }
        
        # Processador de arquivos JSON
        def process_json_file(filepath: str, content: str) -> Dict:
            """Processa arquivo JSON"""
            try:
                data = json.loads(content)
                return {
                    'type': 'json_data',
                    'keys': list(data.keys()) if isinstance(data, dict) else ['array'],
                    'size': len(content),
                    'valid': True
                }
            except:
                return {'type': 'json_data', 'valid': False}
        
        # Processador de markdown
        def process_markdown(filepath: str, content: str) -> Dict:
            """Processa arquivo markdown"""
            lines = content.split('\n')
            headings = [l for l in lines if l.startswith('#')]
            code_blocks = content.count('```')
            
            return {
                'type': 'markdown',
                'headings': len(headings),
                'code_blocks': code_blocks,
                'lines': len(lines),
                'has_toc': any('Table of Contents' in l or 'TOC' in l for l in lines)
            }
        
        # Registrar processadores
        self.processors['.py'] = process_python_script
        self.processors['.json'] = process_json_file
        self.processors['.md'] = process_markdown
        self.processors['.txt'] = lambda fp, c: {'type': 'text', 'lines': len(c.split('\n'))}
        self.processors['.yaml'] = lambda fp, c: {'type': 'yaml', 'lines': len(c.split('\n'))}
        self.processors['.yml'] = lambda fp, c: {'type': 'yaml', 'lines': len(c.split('\n'))}
    
    def _discover_plugins(self):
        """Descobre plugins automaticamente"""
        # Por enquanto sem plugins externos
        # Futuramente: escanear diretório de plugins
        pass
    
    def arrastar_e_processar(self, resource_path: str, **kwargs) -> Dict:
        """
        Método principal: arrasta e processa um recurso
        
        Args:
            resource_path: Caminho do recurso a integrar
            **kwargs: Opções adicionais
            
        Returns:
            Dicionário com resultado da integração
        """
        print(f"🎯 Processando recurso: {resource_path}")
        
        try:
            path = Path(resource_path)
            
            # Verifica se arquivo existe
            if not path.exists():
                return {
                    'status': 'erro',
                    'error': f'Arquivo não encontrado: {resource_path}',
                    'timestamp': datetime.now().isoformat()
                }
            
            # Verifica tamanho
            file_size = path.stat().st_size
            if file_size > self.config['max_file_size_mb'] * 1024 * 1024:
                return {
                    'status': 'erro',
                    'error': f'Arquivo muito grande: {file_size/(1024*1024):.1f}MB',
                    'timestamp': datetime.now().isoformat()
                }
            
            # Lê conteúdo
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    content = f.read()
            except:
                # Tenta ler como binário se UTF-8 falhar
                with open(path, 'rb') as f:
                    content = f.read().decode('latin-1')
            
            # Determina tipo e processa
            file_ext = path.suffix.lower()
            resource_id = self._generate_resource_id(path, content)
            
            # Processa baseado na extensão
            if file_ext in self.processors:
                processed_data = self.processors[file_ext](str(path), content)
            else:
                processed_data = {
                    'type': 'unknown',
                    'extension': file_ext,
                    'size': file_size
                }
            
            # Cria registro do recurso
            resource_data = {
                'id': resource_id,
                'path': str(path.absolute()),
                'name': path.name,
                'size': file_size,
                'extension': file_ext,
                'processed_data': processed_data,
                'integrated_at': datetime.now().isoformat(),
                'status': 'integrado',
                'metadata': {
                    'hash': hashlib.md5(content.encode()).hexdigest(),
                    'last_modified': datetime.fromtimestamp(path.stat().st_mtime).isoformat()
                }
            }
            
            # Adiciona à fábrica
            self.resources[resource_id] = resource_data
            self.history.append({
                'action': 'arrastar_e_processar',
                'resource_id': resource_id,
                'timestamp': datetime.now().isoformat(),
                'success': True
            })
            
            print(f"✅ Recurso integrado: {path.name} → ID: {resource_id}")
            
            return {
                'status': 'integrado',
                'id': resource_id,
                'tipo': processed_data.get('type', 'unknown'),
                'resource': resource_data,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            error_msg = f"Erro ao processar {resource_path}: {str(e)}"
            print(f"❌ {error_msg}")
            
            self.history.append({
                'action': 'arrastar_e_processar',
                'resource_path': resource_path,
                'timestamp': datetime.now().isoformat(),
                'success': False,
                'error': str(e)
            })
            
            return {
                'status': 'erro',
                'error': error_msg,
                'timestamp': datetime.now().isoformat()
            }
    
    def status(self, resource_id: Optional[str] = None) -> Dict:
        """
        Retorna status da fábrica ou de um recurso específico
        
        Args:
            resource_id: ID do recurso (None para status geral)
            
        Returns:
            Dicionário com status
        """
        if resource_id:
            # Status de recurso específico
            if resource_id in self.resources:
                return self.resources[resource_id]
            else:
                return {'error': f'Recurso não encontrado: {resource_id}'}
        else:
            # Status geral da fábrica
            resource_types = {}
            for resource in self.resources.values():
                r_type = resource['processed_data'].get('type', 'unknown')
                resource_types[r_type] = resource_types.get(r_type, 0) + 1
            
            return {
                'total_resources': len(self.resources),
                'resource_types': resource_types,
                'plugins_loaded': len(self.plugins),
                'last_operations': self.history[-10:] if self.history else [],
                'config': {
                    'auto_discover': self.config['auto_discover'],
                    'max_file_size_mb': self.config['max_file_size_mb']
                }
            }
    
    def listar_recursos(self, tipo: Optional[str] = None) -> List[Dict]:
        """
        Lista recursos integrados, opcionalmente filtrados por tipo
        
        Args:
            tipo: Tipo de recurso para filtrar
            
        Returns:
            Lista de recursos
        """
        if tipo:
            return [
                {k: v for k, v in r.items() if k != 'processed_data'}
                for r in self.resources.values()
                if r['processed_data'].get('type') == tipo
            ]
        else:
            return [
                {k: v for k, v in r.items() if k != 'processed_data'}
                for r in self.resources.values()
            ]
    
    def remover_recurso(self, resource_id: str) -> Dict:
        """
        Remove um recurso da fábrica
        
        Args:
            resource_id: ID do recurso
            
        Returns:
            Resultado da remoção
        """
        if resource_id in self.resources:
            removed = self.resources.pop(resource_id)
            self.history.append({
                'action': 'remover_recurso',
                'resource_id': resource_id,
                'timestamp': datetime.now().isoformat(),
                'success': True
            })
            
            return {
                'status': 'removido',
                'resource_id': resource_id,
                'resource_name': removed['name']
            }
        else:
            return {
                'status': 'erro',
                'error': f'Recurso não encontrado: {resource_id}'
            }
    
    def buscar_recursos(self, query: str) -> List[Dict]:
        """
        Busca recursos por query
        
        Args:
            query: Termo de busca
            
        Returns:
            Lista de recursos que correspondem
        """
        results = []
        query_lower = query.lower()
        
        for resource_id, resource in self.resources.items():
            # Busca no nome
            if query_lower in resource['name'].lower():
                results.append(resource)
                continue
            
            # Busca no caminho
            if query_lower in resource['path'].lower():
                results.append(resource)
                continue
            
            # Busca em metadados
            metadata_str = json.dumps(resource.get('metadata', {})).lower()
            if query_lower in metadata_str:
                results.append(resource)
                continue
        
        return results
    
    def executar_recurso(self, resource_id: str, args: Optional[Dict] = None) -> Dict:
        """
        Executa um recurso integrado
        
        Args:
            resource_id: ID do recurso
            args: Argumentos para execução
            
        Returns:
            Resultado da execução
        """
        if resource_id not in self.resources:
            return {'error': f'Recurso não encontrado: {resource_id}'}
        
        resource = self.resources[resource_id]
        
        # Verifica se é executável
        if resource['extension'] != '.py':
            return {'error': f'Recurso não executável: {resource["extension"]}'}
        
        try:
            # Tenta importar e executar
            module_name = f"fabrica_resource_{resource_id.replace('-', '_')}"
            spec = importlib.util.spec_from_file_location(
                module_name, 
                resource['path']
            )
            
            if spec and spec.loader:
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
                
                # Tenta encontrar função main
                if hasattr(module, 'main'):
                    result = module.main(**(args or {}))
                    return {
                        'status': 'executado',
                        'result': result,
                        'resource_id': resource_id
                    }
                else:
                    return {
                        'status': 'nao_executavel',
                        'message': 'Nenhuma função main encontrada',
                        'resource_id': resource_id
                    }
            else:
                return {'error': 'Não foi possível carregar módulo'}
                
        except Exception as e:
            return {
                'error': f'Erro na execução: {str(e)}',
                'resource_id': resource_id
            }
    
    def exportar_fabrica(self, output_path: str) -> Dict:
        """
        Exporta estado da fábrica para arquivo
        
        Args:
            output_path: Caminho para salvar exportação
            
        Returns:
            Resultado da exportação
        """
        try:
            export_data = {
                'fabrica_version': '1.0',
                'exported_at': datetime.now().isoformat(),
                'resources': self.resources,
                'config': self.config,
                'history': self.history[-100:]  # Últimas 100 operações
            }
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, default=str)
            
            return {
                'status': 'exportado',
                'output_path': output_path,
                'resources_exported': len(self.resources)
            }
            
        except Exception as e:
            return {'error': f'Erro na exportação: {str(e)}'}
    
    def importar_fabrica(self, input_path: str) -> Dict:
        """
        Importa estado da fábrica de arquivo
        
        Args:
            input_path: Caminho do arquivo de importação
            
        Returns:
            Resultado da importação
        """
        try:
            with open(input_path, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            # Verifica versão
            if import_data.get('fabrica_version') != '1.0':
                return {'error': 'Versão incompatível'}
            
            # Importa recursos
            self.resources.update(import_data.get('resources', {}))
            
            # Adiciona ao histórico
            self.history.append({
                'action': 'importar_fabrica',
                'input_path': input_path,
                'timestamp': datetime.now().isoformat(),
                'resources_imported': len(import_data.get('resources', {}))
            })
            
            return {
                'status': 'importado',
                'resources_imported': len(import_data.get('resources', {})),
                'input_path': input_path
            }
            
        except Exception as e:
            return {'error': f'Erro na importação: {str(e)}'}
    
    # ==================== MÉTODOS AUXILIARES ====================
    
    def _generate_resource_id(self, path: Path, content: str) -> str:
        """Gera ID único para recurso"""
        # Combina hash do conteúdo com timestamp
        content_hash = hashlib.md5(content.encode()).hexdigest()[:8]
        timestamp = datetime.now().strftime("%H%M%S")
        
        return f"res_{content_hash}_{timestamp}"
    
    def _extract_python_functions(self, content: str) -> List[str]:
        """Extrai funções de código Python"""
        import ast
        
        try:
            tree = ast.parse(content)
            functions = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append(node.name)
            
            return functions
        except:
            return []
    
    def _extract_python_classes(self, content: str) -> List[str]:
        """Extrai classes de código Python"""
        import ast
        
        try:
            tree = ast.parse(content)
            classes = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    classes.append(node.name)
            
            return classes
        except:
            return []
    
    def _extract_python_imports(self, content: str) -> List[str]:
        """Extrai imports de código Python"""
        import ast
        
        try:
            tree = ast.parse(content)
            imports = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for name in node.names:
                        imports.append(name.name)
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ''
                    for name in node.names:
                        imports.append(f"{module}.{name.name}")
            
            return imports
        except:
            return []

# ==================== FUNÇÕES DE UTILIDADE ====================

def criar_fabrica_rapida(config: Optional[Dict] = None) -> FabricaDia1:
    """
    Cria uma instância rápida da fábrica com configuração opcional
    
    Args:
        config: Configuração personalizada
        
    Returns:
        Instância da fábrica
    """
    fabrica = FabricaDia1()
    
    if config:
        fabrica.config.update(config)
    
    return fabrica

def testar_fabrica_basica():
    """Teste básico da fábrica"""
    print("🧪 Testando Fábrica Dia 1...")
    
    fabrica = FabricaDia1()
    
    # Cria arquivo de teste
    import tempfile
    with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
        f.write('''
def hello():
    return "Hello Synthia!"

def calculate(a, b):
    return a + b

if __name__ == "__main__":
    print(hello())
''')
        test_file = f.name
    
    try:
        # Testa integração
        result = fabrica.arrastar_e_processar(test_file)
        print(f"✅ Integração: {result.get('status')}")
        
        # Testa status
        status = fabrica.status()
        print(f"✅ Status: {status.get('total_resources')} recursos")
        
        # Testa listagem
        recursos = fabrica.listar_recursos()
        print(f"✅ Listagem: {len(recursos)} recursos listados")
        
        # Limpa
        import os
        os.unlink(test_file)
        
        return True
        
    except Exception as e:
        print(f"❌ Teste falhou: {e}")
        return False

# ==================== EXECUÇÃO DIRETA ====================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='🏭 Fábrica Dia 1 - Núcleo de Automação')
    
    parser.add_argument('--test', action='store_true', help='Executar testes básicos')
    parser.add_argument('--integrate', type=str, help='Integrar arquivo específico')
    parser.add_argument('--list', action='store_true', help='Listar recursos')
    parser.add_argument('--status', action='store_true', help='Mostrar status')
    
    args = parser.parse_args()
    
    if args.test:
        testar_fabrica_basica()
    
    elif args.integrate:
        fabrica = FabricaDia1()
        result = fabrica.arrastar_e_processar(args.integrate)
        print(json.dumps(result, indent=2))
    
    elif args.list:
        fabrica = FabricaDia1()
        recursos = fabrica.listar_recursos()
        print(f"📋 Recursos integrados ({len(recursos)}):")
        for recurso in recursos:
            print(f"  • {recurso['name']} ({recurso['id']})")
    
    elif args.status:
        fabrica = FabricaDia1()
        status = fabrica.status()
        print(json.dumps(status, indent=2))
    
    else:
        # Modo interativo
        fabrica = FabricaDia1()
        print("🏭 Fábrica Dia 1 pronta para uso!")
        print("Comandos disponíveis:")
        print("  fabrica.arrastar_e_processar('caminho/arquivo.py')")
        print("  fabrica.status()")
        print("  fabrica.listar_recursos()")
        print("  fabrica.exportar_fabrica('export.json')")