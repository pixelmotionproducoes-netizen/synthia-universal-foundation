scanner_omnibus.py
#!/usr/bin/env python3
"""
📊 SCANNER OMNIBUS - Analisador Universal de Diretórios

Script modular e reutilizável para análise qualitativa e quantitativa
de estruturas de pastas e arquivos, mesmo em ambientes caóticos.

Recursos:
- Análise hierárquica completa
- Detecção de padrões e anomalias
- Relatórios estruturados em múltiplos formatos
- Estatísticas avançadas por tipo de arquivo
- Sugestões de organização automática
"""

import os
import sys
import json
import yaml
import csv
import hashlib
import mimetypes
from pathlib import Path
from datetime import datetime
from collections import defaultdict, Counter
from dataclasses import dataclass, asdict
from typing import Dict, List, Tuple, Optional, Any
import re
import magic  # python-magic-bin para Windows ou python-magic para Linux
import chardet  # Para detectar encoding

# Configurações
try:
    import magic
    MAGIC_AVAILABLE = True
except ImportError:
    MAGIC_AVAILABLE = False
    print("⚠️  libmagic não disponível. Instale: pip install python-magic-bin")

try:
    import chardet
    CHARDET_AVAILABLE = True
except ImportError:
    CHARDET_AVAILABLE = False
    print("⚠️  chardet não disponível. Instale: pip install chardet")

# ==================== ESTRUTURAS DE DADOS ====================

@dataclass
class FileMetadata:
    """Metadados completos de um arquivo"""
    path: str
    name: str
    size: int
    extension: str
    mime_type: str
    created: datetime
    modified: datetime
    accessed: datetime
    encoding: Optional[str] = None
    line_count: Optional[int] = None
    word_count: Optional[int] = None
    char_count: Optional[int] = None
    hash_md5: Optional[str] = None
    hash_sha256: Optional[str] = None
    is_binary: bool = False
    permissions: str = ""
    depth: int = 0
    tags: List[str] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []

@dataclass
class DirectoryStats:
    """Estatísticas de um diretório"""
    path: str
    total_files: int
    total_dirs: int
    total_size: int
    max_depth: int
    file_types: Dict[str, int]
    size_by_type: Dict[str, int]
    oldest_file: Optional[FileMetadata]
    newest_file: Optional[FileMetadata]
    largest_file: Optional[FileMetadata]
    duplicate_files: List[List[str]]
    anomaly_detected: bool = False
    anomalies: List[str] = None
    
    def __post_init__(self):
        if self.anomalies is None:
            self.anomalies = []

@dataclass 
class ProjectStructure:
    """Análise estrutural de um projeto"""
    root: str
    timestamp: datetime
    directory_tree: Dict
    tech_stack: Dict[str, List[str]]
    build_files: List[str]
    config_files: List[str]
    test_files: List[str]
    documentation_files: List[str]
    potential_issues: List[str]
    organization_score: float  # 0-100
    recommendations: List[str]
    
# ==================== SCANNER PRINCIPAL ====================

class SynthiaScanner:
    """Scanner universal para análise de diretórios"""
    
    def __init__(self, root_path: str):
        self.root = Path(root_path).resolve()
        self.scan_results = {}
        self.cache = {}
        
        # Padrões para detecção
        self.patterns = {
            'code_extensions': {
                '.py', '.js', '.ts', '.java', '.cpp', '.c', '.h', '.cs', '.go', 
                '.rb', '.php', '.swift', '.kt', '.rs', '.scala', '.lua'
            },
            'config_extensions': {
                '.json', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.conf',
                '.env', '.properties', '.xml'
            },
            'build_files': {
                'package.json', 'requirements.txt', 'pom.xml', 'build.gradle',
                'Makefile', 'CMakeLists.txt', 'dockerfile', 'docker-compose.yml',
                '.gitignore', '.dockerignore'
            },
            'documentation': {
                'readme.md', 'readme.txt', 'readme', 'license', 'changelog.md',
                'contributing.md', 'docs/', '.md', '.txt', '.rst'
            },
            'test_patterns': {
                'test_', '_test.', 'spec.', '.spec.', 'test/', 'tests/'
            },
            'anomaly_patterns': [
                r'node_modules', r'\.git', r'\.vscode', r'__pycache__',
                r'\.DS_Store', r'thumbs\.db', r'desktop\.ini'
            ]
        }
        
        # Configuração do scanner
        self.config = {
            'max_depth': 20,
            'scan_hidden': False,
            'calculate_hashes': True,
            'detect_encoding': True,
            'analyze_content': True,
            'find_duplicates': True,
            'skip_patterns': [r'node_modules', r'\.git', r'__pycache__']
        }
    
    # ========== MÉTODOS DE SCAN ==========
    
    def scan_comprehensive(self) -> Dict[str, Any]:
        """Executa análise completa do diretório"""
        print(f"🔍 Iniciando scan completo em: {self.root}")
        
        results = {
            'scan_info': self._get_scan_info(),
            'directory_stats': self._analyze_directory_structure(),
            'file_analysis': self._analyze_files(),
            'project_detection': self._detect_project_type(),
            'quality_metrics': self._calculate_quality_metrics(),
            'anomalies': self._detect_anomalies(),
            'recommendations': self._generate_recommendations(),
            'summary': self._generate_summary()
        }
        
        return results
    
    def _get_scan_info(self) -> Dict:
        """Informações gerais do scan"""
        return {
            'root_path': str(self.root),
            'scan_timestamp': datetime.now().isoformat(),
            'scanner_version': '1.0.0',
            'config': self.config
        }
    
    def _analyze_directory_structure(self) -> Dict:
        """Analisa estrutura de diretórios"""
        print("  📁 Analisando estrutura de diretórios...")
        
        stats = {
            'total_directories': 0,
            'total_files': 0,
            'total_size_bytes': 0,
            'depth_levels': defaultdict(int),
            'file_type_distribution': defaultdict(int),
            'size_by_type': defaultdict(int),
            'directory_sizes': [],
            'largest_directories': [],
            'directory_tree': self._build_directory_tree(),
            'timeline': self._analyze_file_timeline()
        }
        
        for root, dirs, files in os.walk(self.root):
            # Pula diretórios baseado em padrões
            dirs[:] = [d for d in dirs if not self._should_skip(d)]
            
            depth = root[len(str(self.root)):].count(os.sep)
            stats['depth_levels'][depth] += 1
            
            for file in files:
                if self._should_skip(file):
                    continue
                    
                file_path = Path(root) / file
                try:
                    file_size = file_path.stat().st_size
                    stats['total_files'] += 1
                    stats['total_size_bytes'] += file_size
                    
                    # Tipo de arquivo
                    ext = file_path.suffix.lower()
                    stats['file_type_distribution'][ext] += 1
                    stats['size_by_type'][ext] += file_size
                    
                except (OSError, PermissionError):
                    continue
        
        stats['total_directories'] = sum(stats['depth_levels'].values())
        
        # Ordena diretórios por tamanho
        stats['directory_sizes'] = sorted(
            stats['directory_sizes'],
            key=lambda x: x['size'],
            reverse=True
        )[:10]
        
        return stats
    
    def _analyze_files(self) -> Dict:
        """Análise detalhada de arquivos"""
        print("  📄 Analisando arquivos individuais...")
        
        analysis = {
            'metadata': [],
            'by_extension': defaultdict(list),
            'largest_files': [],
            'oldest_files': [],
            'newest_files': [],
            'potential_code_files': [],
            'config_files': [],
            'documentation_files': [],
            'duplicates': []
        }
        
        file_metadata_list = []
        
        for file_path in self.root.rglob('*'):
            if not file_path.is_file() or self._should_skip(file_path.name):
                continue
                
            try:
                metadata = self._extract_file_metadata(file_path)
                file_metadata_list.append(metadata)
                
                analysis['metadata'].append(asdict(metadata))
                analysis['by_extension'][metadata.extension].append(str(file_path))
                
                # Categorização
                if self._is_potential_code(file_path):
                    analysis['potential_code_files'].append(str(file_path))
                elif self._is_config_file(file_path):
                    analysis['config_files'].append(str(file_path))
                elif self._is_documentation(file_path):
                    analysis['documentation_files'].append(str(file_path))
                    
            except Exception as e:
                print(f"    ⚠️  Erro ao analisar {file_path}: {e}")
        
        # Encontra arquivos notáveis
        if file_metadata_list:
            analysis['largest_files'] = sorted(
                file_metadata_list, 
                key=lambda x: x.size, 
                reverse=True
            )[:10]
            
            analysis['oldest_files'] = sorted(
                file_metadata_list,
                key=lambda x: x.created
            )[:10]
            
            analysis['newest_files'] = sorted(
                file_metadata_list,
                key=lambda x: x.modified,
                reverse=True
            )[:10]
        
        # Detecta duplicados
        if self.config['find_duplicates']:
            analysis['duplicates'] = self._find_duplicate_files(file_metadata_list)
        
        return analysis
    
    def _extract_file_metadata(self, file_path: Path) -> FileMetadata:
        """Extrai metadados completos de um arquivo"""
        stat = file_path.stat()
        
        # Informações básicas
        metadata = FileMetadata(
            path=str(file_path),
            name=file_path.name,
            size=stat.st_size,
            extension=file_path.suffix.lower(),
            mime_type=self._detect_mime_type(file_path),
            created=datetime.fromtimestamp(stat.st_ctime),
            modified=datetime.fromtimestamp(stat.st_mtime),
            accessed=datetime.fromtimestamp(stat.st_atime),
            depth=str(file_path).count(os.sep) - str(self.root).count(os.sep),
            permissions=oct(stat.st_mode)[-3:]
        )
        
        # Detecção de encoding
        if self.config['detect_encoding'] and CHARDET_AVAILABLE:
            try:
                with open(file_path, 'rb') as f:
                    raw_data = f.read(1024)
                    result = chardet.detect(raw_data)
                    metadata.encoding = result['encoding']
                    metadata.is_binary = result['encoding'] is None
            except:
                pass
        
        # Análise de conteúdo para arquivos de texto
        if (self.config['analyze_content'] and 
            not metadata.is_binary and 
            metadata.size < 10_000_000):  # Limite 10MB
            
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    metadata.line_count = content.count('\n') + 1
                    metadata.word_count = len(content.split())
                    metadata.char_count = len(content)
                    
                    # Adiciona tags baseadas no conteúdo
                    metadata.tags = self._extract_tags_from_content(content, file_path)
            except:
                pass
        
        # Cálculo de hashes
        if self.config['calculate_hashes'] and metadata.size < 100_000_000:  # Limite 100MB
            try:
                metadata.hash_md5 = self._calculate_hash(file_path, 'md5')
                metadata.hash_sha256 = self._calculate_hash(file_path, 'sha256')
            except:
                pass
        
        return metadata
    
    def _detect_project_type(self) -> Dict:
        """Detecta tipo de projeto e tecnologias"""
        print("  🔧 Detectando tipo de projeto...")
        
        detection = {
            'project_type': 'unknown',
            'tech_stack': defaultdict(list),
            'build_systems': [],
            'frameworks': [],
            'languages': [],
            'confidence_score': 0
        }
        
        # Padrões de detecção
        tech_patterns = {
            'python': ['.py', 'requirements.txt', 'setup.py', 'Pipfile'],
            'javascript': ['.js', '.ts', 'package.json', 'node_modules/'],
            'java': ['.java', '.class', 'pom.xml', 'build.gradle'],
            'go': ['.go', 'go.mod', 'go.sum'],
            'rust': ['.rs', 'Cargo.toml'],
            'php': ['.php', 'composer.json'],
            'ruby': ['.rb', 'Gemfile'],
            'c++': ['.cpp', '.h', 'CMakeLists.txt', 'Makefile']
        }
        
        framework_patterns = {
            'django': ['manage.py', 'wsgi.py'],
            'flask': ['app.py', 'flask_app.py'],
            'react': ['package.json:react'],
            'vue': ['package.json:vue'],
            'angular': ['package.json:@angular'],
            'spring': ['pom.xml:spring']
        }
        
        # Varredura
        detected_techs = set()
        
        for file_path in self.root.rglob('*'):
            if not file_path.is_file():
                continue
                
            file_name = file_path.name.lower()
            file_ext = file_path.suffix.lower()
            
            # Detecta linguagens
            for lang, patterns in tech_patterns.items():
                for pattern in patterns:
                    if pattern.startswith('.') and file_ext == pattern:
                        detected_techs.add(lang)
                    elif pattern in str(file_path).lower():
                        detected_techs.add(lang)
            
            # Detecta frameworks (simplificado)
            if file_name == 'package.json':
                try:
                    with open(file_path, 'r') as f:
                        pkg = json.load(f)
                        deps = {**pkg.get('dependencies', {}), **pkg.get('devDependencies', {})}
                        
                        for framework, pattern in framework_patterns.items():
                            if any(pkg_name in deps for pkg_name in pattern.split(':')):
                                detection['frameworks'].append(framework)
                except:
                    pass
        
        detection['languages'] = list(detected_techs)
        
        # Calcula score de confiança
        if detection['languages']:
            detection['confidence_score'] = min(100, len(detection['languages']) * 20)
            detection['project_type'] = detection['languages'][0]
        
        return detection
    
    def _calculate_quality_metrics(self) -> Dict:
        """Calcula métricas de qualidade da organização"""
        print("  📊 Calculando métricas de qualidade...")
        
        metrics = {
            'organization_score': 0,
            'complexity_metrics': {},
            'file_organization': {},
            'naming_conventions': {},
            'structure_quality': {}
        }
        
        # Coleta dados
        total_files = 0
        naming_issues = 0
        deep_nesting = 0
        
        for root, dirs, files in os.walk(self.root):
            # Profundidade excessiva
            depth = root.count(os.sep) - str(self.root).count(os.sep)
            if depth > 5:
                deep_nesting += 1
            
            # Nomeação de arquivos
            for file in files:
                total_files += 1
                
                # Verifica padrões ruins
                bad_patterns = [' ', '..', '(', ')', '&', '%', '$', '#', '@', '!']
                if any(pattern in file for pattern in bad_patterns):
                    naming_issues += 1
                
                # Verifica extensões múltiplas
                if file.count('.') > 2:
                    naming_issues += 1
        
        # Cálculo de scores
        if total_files > 0:
            naming_score = max(0, 100 - (naming_issues / total_files * 100))
        else:
            naming_score = 100
        
        structure_score = 100 - min(100, deep_nesting * 10)
        
        metrics['organization_score'] = int((naming_score + structure_score) / 2)
        metrics['naming_conventions'] = {
            'total_files': total_files,
            'naming_issues': naming_issues,
            'score': naming_score
        }
        metrics['structure_quality'] = {
            'deep_nesting_count': deep_nesting,
            'score': structure_score
        }
        
        return metrics
    
    def _detect_anomalies(self) -> Dict:
        """Detecta anomalias e potenciais problemas"""
        print("  ⚠️  Detectando anomalias...")
        
        anomalies = {
            'security_issues': [],
            'performance_issues': [],
            'organization_issues': [],
            'potential_problems': [],
            'empty_directories': [],
            'large_files': [],
            'duplicate_files': [],
            'binary_files_in_code': []
        }
        
        # Varredura para anomalias
        for root, dirs, files in os.walk(self.root):
            # Diretórios vazios
            if not dirs and not files:
                anomalies['empty_directories'].append(root)
            
            # Arquivos muito grandes
            for file in files:
                file_path = Path(root) / file
                try:
                    size = file_path.stat().st_size
                    
                    if size > 100_000_000:  # > 100MB
                        anomalies['large_files'].append({
                            'path': str(file_path),
                            'size_mb': size / (1024 * 1024)
                        })
                    
                    # Binários em diretórios de código
                    if ('.git' not in str(file_path) and 
                        any(ext in str(file_path) for ext in self.patterns['code_extensions']) and
                        self._is_binary_file(file_path)):
                        anomalies['binary_files_in_code'].append(str(file_path))
                        
                except (OSError, PermissionError):
                    pass
        
        # Padrões de segurança
        security_patterns = [
            (r'(password|secret|key|token)\s*[=:]\s*[\'"][^\'"]+[\'"]', 'Hardcoded secret'),
            (r'https?://[^\s]*\.(onion|local)', 'Potential internal URL exposure'),
            (r'127\.0\.0\.1|localhost', 'Localhost reference in code'),
        ]
        
        # Verifica arquivos de código
        for file_path in self.root.rglob('*.py'):
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    for pattern, description in security_patterns:
                        if re.search(pattern, content, re.IGNORECASE):
                            anomalies['security_issues'].append({
                                'file': str(file_path),
                                'issue': description,
                                'line': content[:100]  # Primeira linha
                            })
            except:
                pass
        
        return anomalies
    
    def _generate_recommendations(self) -> List[str]:
        """Gera recomendações baseadas na análise"""
        recommendations = []
        
        # Análise básica para recomendações
        if not self._has_readme():
            recommendations.append("📝 Adicionar arquivo README.md com documentação")
        
        if self._has_large_binaries():
            recommendations.append("🗜️  Considerar compressão ou remoção de arquivos binários grandes")
        
        if self._has_duplicate_files():
            recommendations.append("🔄 Remover arquivos duplicados para economizar espaço")
        
        if self._has_deep_nesting():
            recommendations.append("📂 Simplificar estrutura muito aninhada (profundidade > 5)")
        
        if not self._has_gitignore():
            recommendations.append("🚫 Adicionar arquivo .gitignore para arquivos temporários")
        
        if self._has_potential_secrets():
            recommendations.append("🔒 Revisar possíveis segredos hardcoded no código")
        
        return recommendations
    
    def _generate_summary(self) -> Dict:
        """Gera resumo executivo da análise"""
        return {
            'total_analysis_time': datetime.now().isoformat(),
            'overall_status': 'complete',
            'key_findings': {
                'total_files': self.scan_results.get('directory_stats', {}).get('total_files', 0),
                'total_size_mb': self.scan_results.get('directory_stats', {}).get('total_size_bytes', 0) / (1024 * 1024),
                'project_type': self.scan_results.get('project_detection', {}).get('project_type', 'unknown'),
                'organization_score': self.scan_results.get('quality_metrics', {}).get('organization_score', 0),
                'anomalies_found': len(self.scan_results.get('anomalies', {}).get('security_issues', [])) +
                                  len(self.scan_results.get('anomalies', {}).get('performance_issues', [])),
                'recommendations_count': len(self.scan_results.get('recommendations', []))
            },
            'next_steps': [
                "Review security issues",
                "Implement recommendations",
                "Consider restructuring if score < 70",
                "Document findings"
            ]
        }
    
    # ========== MÉTODOS AUXILIARES ==========
    
    def _should_skip(self, name: str) -> bool:
        """Determina se deve pular arquivo/diretório"""
        if not self.config['scan_hidden'] and name.startswith('.'):
            return True
        
        for pattern in self.config['skip_patterns']:
            if re.search(pattern, name, re.IGNORECASE):
                return True
        
        return False
    
    def _detect_mime_type(self, file_path: Path) -> str:
        """Detecta MIME type do arquivo"""
        if MAGIC_AVAILABLE:
            try:
                mime = magic.from_file(str(file_path), mime=True)
                return mime
            except:
                pass
        
        # Fallback para mimetypes do Python
        mime_type, _ = mimetypes.guess_type(str(file_path))
        return mime_type or 'application/octet-stream'
    
    def _calculate_hash(self, file_path: Path, algorithm: str) -> str:
        """Calcula hash do arquivo"""
        hash_func = getattr(hashlib, algorithm)()
        
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_func.update(chunk)
        
        return hash_func.hexdigest()
    
    def _is_binary_file(self, file_path: Path) -> bool:
        """Verifica se arquivo é binário"""
        try:
            with open(file_path, 'rb') as f:
                chunk = f.read(1024)
                return b'\x00' in chunk
        except:
            return False
    
    def _is_potential_code(self, file_path: Path) -> bool:
        """Verifica se arquivo é potencial código"""
        return file_path.suffix.lower() in self.patterns['code_extensions']
    
    def _is_config_file(self, file_path: Path) -> bool:
        """Verifica se é arquivo de configuração"""
        return (file_path.suffix.lower() in self.patterns['config_extensions'] or
                file_path.name.lower() in self.patterns['build_files'])
    
    def _is_documentation(self, file_path: Path) -> bool:
        """Verifica se é documentação"""
        name_lower = file_path.name.lower()
        return any(pattern in name_lower for pattern in self.patterns['documentation'])
    
    def _extract_tags_from_content(self, content: str, file_path: Path) -> List[str]:
        """Extrai tags do conteúdo do arquivo"""
        tags = []
        
        # Tags baseadas em padrões
        patterns = {
            'TODO': r'TODO:|FIXME:|XXX:',
            'IMPORTANT': r'IMPORTANT:|NOTE:|WARNING:',
            'DEPRECATED': r'@deprecated|deprecated\(|# deprecated',
            'API': r'@api|def api_|class API',
            'TEST': r'def test_|class Test|it\(|describe\('
        }
        
        for tag, pattern in patterns.items():
            if re.search(pattern, content, re.IGNORECASE):
                tags.append(tag.lower())
        
        # Tags baseadas em extensão
        ext = file_path.suffix.lower()
        if ext in ['.py']:
            tags.append('python')
        elif ext in ['.js', '.ts']:
            tags.append('javascript')
        elif ext in ['.java']:
            tags.append('java')
        
        return tags
    
    def _find_duplicate_files(self, metadata_list: List[FileMetadata]) -> List[List[str]]:
        """Encontra arquivos duplicados por hash"""
        hash_groups = defaultdict(list)
        
        for metadata in metadata_list:
            if metadata.hash_md5:
                hash_groups[metadata.hash_md5].append(metadata.path)
        
        # Retorna apenas grupos com mais de 1 arquivo
        return [paths for paths in hash_groups.values() if len(paths) > 1]
    
    def _build_directory_tree(self, max_depth: int = 5) -> Dict:
        """Constrói árvore de diretórios"""
        def build_tree(path: Path, depth: int = 0) -> Dict:
            if depth > max_depth:
                return {'name': path.name, 'type': 'directory', 'truncated': True}
            
            tree = {
                'name': path.name,
                'type': 'directory',
                'children': []
            }
            
            try:
                for item in path.iterdir():
                    if self._should_skip(item.name):
                        continue
                    
                    if item.is_dir():
                        tree['children'].append(build_tree(item, depth + 1))
                    else:
                        tree['children'].append({
                            'name': item.name,
                            'type': 'file',
                            'size': item.stat().st_size
                        })
            except PermissionError:
                tree['permission_error'] = True
            
            return tree
        
        return build_tree(self.root)
    
    def _analyze_file_timeline(self) -> List[Dict]:
        """Analiza timeline de modificações"""
        timeline = []
        
        for file_path in self.root.rglob('*'):
            if not file_path.is_file() or self._should_skip(file_path.name):
                continue
            
            try:
                stat = file_path.stat()
                timeline.append({
                    'path': str(file_path.relative_to(self.root)),
                    'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    'size': stat.st_size
                })
            except:
                pass
        
        return sorted(timeline, key=lambda x: x['modified'], reverse=True)[:50]
    
    # ========== VERIFICAÇÕES PARA RECOMENDAÇÕES ==========
    
    def _has_readme(self) -> bool:
        """Verifica se tem README"""
        readme_patterns = ['readme.md', 'readme.txt', 'readme', 'README.md']
        for pattern in readme_patterns:
            if (self.root / pattern).exists():
                return True
        return False
    
    def _has_gitignore(self) -> bool:
        """Verifica se tem .gitignore"""
        return (self.root / '.gitignore').exists()
    
    def _has_large_binaries(self) -> bool:
        """Verifica se tem binários grandes"""
        for file_path in self.root.rglob('*'):
            if file_path.is_file():
                try:
                    if file_path.stat().st_size > 50_000_000:  # 50MB
                        return True
                except:
                    pass
        return False
    
    def _has_duplicate_files(self) -> bool:
        """Verifica se tem arquivos duplicados"""
        # Implementação simplificada
        seen_sizes = {}
        for file_path in self.root.rglob('*'):
            if file_path.is_file():
                try:
                    size = file_path.stat().st_size
                    if size in seen_sizes:
                        return True
                    seen_sizes[size] = file_path
                except:
                    pass
        return False
    
    def _has_deep_nesting(self) -> bool:
        """Verifica aninhamento profundo"""
        max_depth = 0
        for root, dirs, _ in os.walk(self.root):
            depth = root.count(os.sep) - str(self.root).count(os.sep)
            max_depth = max(max_depth, depth)
        return max_depth > 5
    
    def _has_potential_secrets(self) -> bool:
        """Verifica possíveis segredos"""
        secret_patterns = [
            r'password\s*=\s*[\'"][^\'"]+[\'"]',
            r'api_key\s*=\s*[\'"][^\'"]+[\'"]',
            r'token\s*=\s*[\'"][^\'"]+[\'"]',
            r'secret\s*=\s*[\'"][^\'"]+[\'"]'
        ]
        
        for file_path in self.root.rglob('*.py'):
            try:
                with open(file_path, 'r') as f:
                    content = f.read()
                    for pattern in secret_patterns:
                        if re.search(pattern, content, re.IGNORECASE):
                            return True
            except:
                pass
        
        return False
    
    # ========== MÉTODOS DE EXPORTAÇÃO ==========
    
    def export_results(self, format: str = 'json', output_dir: str = None) -> str:
        """Exporta resultados em diferentes formatos"""
        if not self.scan_results:
            self.scan_comprehensive()
        
        output_dir = Path(output_dir or self.root / 'synthia_scan_results')
        output_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        base_name = f"synthia_scan_{self.root.name}_{timestamp}"
        
        if format.lower() == 'json':
            output_path = output_dir / f"{base_name}.json"
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(self.scan_results, f, indent=2, default=str)
        
        elif format.lower() == 'yaml':
            output_path = output_dir / f"{base_name}.yaml"
            with open(output_path, 'w', encoding='utf-8') as f:
                yaml.dump(self.scan_results, f, default_flow_style=False)
        
        elif format.lower() == 'html':
            output_path = output_dir / f"{base_name}.html"
            html_content = self._generate_html_report()
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
        
        elif format.lower() == 'csv':
            output_path = output_dir / f"{base_name}_summary.csv"
            self._export_to_csv(output_path)
        
        print(f"✅ Resultados exportados: {output_path}")
        return str(output_path)
    
    def _generate_html_report(self) -> str:
        """Gera relatório HTML interativo"""
        # Implementação simplificada - pode ser expandida
        html_template = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Synthia Scan Report - {self.root.name}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ background: #2c3e50; color: white; padding: 20px; border-radius: 5px; }}
                .metric {{ background: #f8f9fa; padding: 15px; margin: 10px 0; border-left: 4px solid #3498db; }}
                .issue {{ color: #e74c3c; }}
                .recommendation {{ color: #27ae60; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🏭 Synthia Scan Report</h1>
                <p>Diretório: {self.root}</p>
                <p>Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <div class="metric">
                <h2>📊 Resumo Executivo</h2>
                <p>Score de Organização: <strong>{self.scan_results.get('quality_metrics', {}).get('organization_score', 0)}/100</strong></p>
                <p>Total de Arquivos: {self.scan_results.get('directory_stats', {}).get('total_files', 0)}</p>
                <p>Tamanho Total: {self.scan_results.get('directory_stats', {}).get('total_size_bytes', 0) / (1024*1024):.2f} MB</p>
            </div>
            
            <div class="metric">
                <h2>⚠️ Anomalias Detectadas</h2>
                <ul>
        """
        
        anomalies = self.scan_results.get('anomalies', {})
        for category, items in anomalies.items():
            if items:
                html_template += f'<li>{category}: {len(items)} encontrados</li>'
        
        html_template += """
                </ul>
            </div>
            
            <div class="metric">
                <h2>💡 Recomendações</h2>
                <ul>
        """
        
        for rec in self.scan_results.get('recommendations', []):
            html_template += f'<li class="recommendation">{rec}</li>'
        
        html_template += """
                </ul>
            </div>
            
            <script>
                // Dados completos disponíveis no console
                console.log('Scan completo disponível como objeto window.scanData');
                window.scanData = """ + json.dumps(self.scan_results, default=str) + """;
            </script>
        </body>
        </html>
        """
        
        return html_template
    
    def _export_to_csv(self, output_path: Path):
        """Exporta resumo para CSV"""
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Cabeçalho
            writer.writerow(['Metric', 'Value', 'Category'])
            
            # Dados
            stats = self.scan_results.get('directory_stats', {})
            writer.writerow(['Total Files', stats.get('total_files', 0), 'Statistics'])
            writer.writerow(['Total Size (MB)', stats.get('total_size_bytes', 0) / (1024*1024), 'Statistics'])
            writer.writerow(['Directory Count', stats.get('total_directories', 0), 'Statistics'])
            
            metrics = self.scan_results.get('quality_metrics', {})
            writer.writerow(['Organization Score', metrics.get('organization_score', 0), 'Quality'])
            
            anomalies = self.scan_results.get('anomalies', {})
            for category, items in anomalies.items():
                writer.writerow([f'{category} Count', len(items), 'Anomalies'])
    
    def print_summary(self):
        """Imprime resumo no terminal"""
        if not self.scan_results:
            self.scan_comprehensive()
        
        summary = self.scan_results.get('summary', {}).get('key_findings', {})
        
        print("\n" + "="*60)
        print("📋 RESUMO DA ANÁLISE - SYNTHIA SCANNER")
        print("="*60)
        print(f"📁 Diretório: {self.root}")
        print(f"📅 Data: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("-"*60)
        print(f"📊 Arquivos totais: {summary.get('total_files', 0):,}")
        print(f"🗂️  Tamanho total: {summary.get('total_size_mb', 0):.2f} MB")
        print(f"🔧 Tipo de projeto: {summary.get('project_type', 'unknown')}")
        print(f"⭐ Score organização: {summary.get('organization_score', 0)}/100")
        print(f"⚠️  Anomalias encontradas: {summary.get('anomalies_found', 0)}")
        print(f"💡 Recomendações: {summary.get('recommendations_count', 0)}")
        print("="*60)
        
        # Status baseado no score
        score = summary.get('organization_score', 0)
        if score >= 80:
            print("✅ Status: EXCELENTE - Estrutura bem organizada")
        elif score >= 60:
            print("⚠️  Status: REGULAR - Algumas melhorias necessárias")
        else:
            print("❌ Status: CRÍTICO - Reestruturação recomendada")
        
        print("="*60)

# ==================== INTERFACE CLI ====================

def main():
    """Função principal da CLI"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='🔍 Synthia Scanner Universal - Analisador de Diretórios',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemplos:
  %(prog)s .                       # Scaneia diretório atual
  %(prog)s /caminho/projeto --json # Exporta como JSON
  %(prog)s . --html --no-scan      # Gera HTML sem escanear novamente
  %(prog)s . --csv --output ./reports  # Exporta CSV para diretório específico
        """
    )
    
    parser.add_argument('path', nargs='?', default='.',
                       help='Caminho do diretório para escanear (padrão: .)')
    
    parser.add_argument('--format', '-f', choices=['json', 'yaml', 'html', 'csv', 'all'],
                       default='json', help='Formato de saída (padrão: json)')
    
    parser.add_argument('--output', '-o', 
                       help='Diretório de saída para relatórios')
    
    parser.add_argument('--max-depth', type=int, default=20,
                       help='Profundidade máxima de varredura (padrão: 20)')
    
    parser.add_argument('--scan-hidden', action='store_true',
                       help='Incluir arquivos e diretórios ocultos')
    
    parser.add_argument('--no-hashes', action='store_true',
                       help='Não calcular hashes de arquivos')
    
    parser.add_argument('--quick', action='store_true',
                       help='Modo rápido (análise superficial)')
    
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Modo verboso com mais detalhes')
    
    args = parser.parse_args()
    
    # Inicializa scanner
    scanner = SynthiaScanner(args.path)
    
    # Configura opções
    scanner.config['max_depth'] = args.max_depth
    scanner.config['scan_hidden'] = args.scan_hidden
    scanner.config['calculate_hashes'] = not args.no_hashes
    scanner.config['analyze_content'] = not args.quick
    
    # Executa scan
    print(f"🚀 Iniciando Synthia Scanner em: {args.path}")
    print(f"⚙️  Configuração: Profundidade={args.max_depth}, "
          f"Ocultos={'Sim' if args.scan_hidden else 'Não'}, "
          f"Modo={'Rápido' if args.quick else 'Completo'}")
    
    try:
        scanner.scan_comprehensive()
        
        # Exibe resumo
        scanner.print_summary()
        
        # Exporta resultados
        if args.format == 'all':
            formats = ['json', 'html', 'csv']
            for fmt in formats:
                scanner.export_results(fmt, args.output)
        else:
            output_file = scanner.export_results(args.format, args.output)
            
            if args.verbose:
                print(f"\n📁 Arquivo salvo: {output_file}")
        
        print("\n✅ Análise concluída com sucesso!")
        
    except KeyboardInterrupt:
        print("\n\n⏹️  Scan interrompido pelo usuário")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro durante o scan: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()