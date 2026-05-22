#!/usr/bin/env python3
"""
NEURAL MINER - Mineração com IA na fundação
"""

import numpy as np
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Tuple, Optional
import json
import re
import ast
from dataclasses import dataclass, field
from enum import Enum
from .neural_dna import SynthiaNeuralDNA, NeuralGeneType


class MiningCategory(Enum):
    """Categorias de mineração"""
    DATA_PROCESSING = "DATA_PROCESSING"
    WEB_SCRAPING = "WEB_SCRAPING"
    GUI_APPLICATION = "GUI_APPLICATION"
    API_SERVER = "API_SERVER"
    AUTOMATION = "AUTOMATION"
    MONITORING = "MONITORING"
    MACHINE_LEARNING = "MACHINE_LEARNING"
    UTILITIES = "UTILITIES"
    TESTING = "TESTING"
    UNKNOWN = "UNKNOWN"


@dataclass
class CodeDiscovery:
    """Descoberta de código"""
    file_path: Path
    category: MiningCategory
    confidence: float
    features: Dict[str, Any]
    patterns: List[str]
    complexity: float
    potential_uses: List[str]
    
    def to_dict(self) -> Dict:
        return {
            "file": str(self.file_path),
            "category": self.category.value,
            "confidence": self.confidence,
            "features": self.features,
            "patterns": self.patterns,
            "complexity": self.complexity,
            "potential_uses": self.potential_uses
        }


class NeuralMiner:
    """Minerador com IA embutida na fundação"""
    
    def __init__(self, neural_dna: SynthiaNeuralDNA, miner_id: str = "SYNTHIA_NEURAL_MINER"):
        self.neural_dna = neural_dna
        self.miner_id = miner_id
        
        # Padrões de mineração
        self.mining_patterns = self._load_mining_patterns()
        
        # Mapeamento de templates
        self.template_mapping = self._load_template_mapping()
        
        # Motor de descoberta
        self.discovery_engine = DiscoveryEngine(neural_dna)
        
        # Histórico de mineração
        self.mining_history = []
        self.discoveries_cache = {}
        
        # Estatísticas
        self.stats = {
            "total_files_mined": 0,
            "total_discoveries": 0,
            "categories_found": set(),
            "last_mining": None
        }
        
        print(f"⛏️  Minerador {miner_id} inicializado")
    
    def _load_mining_patterns(self) -> Dict:
        """Carrega padrões de mineração com IA"""
        return {
            "code_patterns": {
                "data_processing": [
                    "pandas", "numpy", "polars", "dask", "csv", "json", "parquet",
                    "process_data", "transform", "clean", "aggregate", "merge",
                    "groupby", "pivot", "filter", "sort", "join"
                ],
                "web_scraping": [
                    "requests", "beautifulsoup", "selenium", "scrapy", "lxml",
                    "crawl", "scrape", "extract", "parse", "spider", "crawler",
                    "html", "xpath", "css", "selector"
                ],
                "gui_apps": [
                    "pyqt", "tkinter", "wxpython", "kivy", "pygame", "dearpygui",
                    "gui", "qwidget", "qmainwindow", "button", "label", "dialog",
                    "window", "frame", "layout"
                ],
                "apis": [
                    "flask", "fastapi", "django", "sanic", "tornado", "aiohttp",
                    "rest", "api", "endpoint", "route", "get", "post", "put",
                    "delete", "jsonify", "response", "request"
                ],
                "automation": [
                    "schedule", "apscheduler", "cron", "task", "automate",
                    "script", "batch", "workflow", "pipeline", "orchestration",
                    "trigger", "event", "schedule", "periodic"
                ],
                "monitoring": [
                    "logging", "loguru", "structlog", "monitor", "alert",
                    "metric", "grafana", "prometheus", "statsd", "influxdb",
                    "check", "watch", "track", "audit", "report"
                ],
                "machine_learning": [
                    "tensorflow", "pytorch", "sklearn", "keras", "xgboost",
                    "lightgbm", "catboost", "transformers", "opencv",
                    "train", "predict", "model", "neural", "network",
                    "accuracy", "precision", "recall", "f1"
                ],
                "testing": [
                    "pytest", "unittest", "nose", "coverage", "mock",
                    "test_", "fixture", "assert", "setup", "teardown",
                    "parameterize", "mark", "skip", "xfail"
                ],
                "utilities": [
                    "os", "sys", "pathlib", "shutil", "glob", "re",
                    "datetime", "time", "collections", "itertools",
                    "functools", "typing", "json", "yaml", "config"
                ]
            },
            "structure_patterns": {
                "modular": ["src/", "lib/", "utils/", "core/", "common/", "shared/"],
                "tests": ["tests/", "test_", "_test.py", "spec.py", "fixtures/"],
                "config": ["config/", "settings.", ".env", "conf/", "configuration/"],
                "docs": ["docs/", "README", "DOCS", "documentation/", "examples/"],
                "data": ["data/", "datasets/", "input/", "output/", "processed/"],
                "models": ["models/", "model/", "weights/", "checkpoints/"],
                "scripts": ["scripts/", "bin/", "tools/", "cli/"],
                "notebooks": ["notebooks/", ".ipynb", "experiments/"]
            },
            "naming_patterns": {
                "data_processing": ["processor", "transformer", "cleaner", "aggregator"],
                "api": ["router", "controller", "handler", "service", "resource"],
                "gui": ["window", "dialog", "panel", "view", "widget"],
                "ml": ["trainer", "predictor", "classifier", "regressor", "encoder"]
            }
        }
    
    def _load_template_mapping(self) -> Dict:
        """Carrega mapeamento para templates"""
        return {
            "DATA_PROCESSING": {
                "name": "DATA_PROCESSOR_TEMPLATE",
                "description": "Template for data processing pipelines",
                "suggested_structure": [
                    "data_loader.py",
                    "data_cleaner.py", 
                    "data_transformer.py",
                    "data_saver.py",
                    "config.yaml"
                ],
                "common_libraries": ["pandas", "numpy", "pyarrow", "dask"]
            },
            "WEB_SCRAPING": {
                "name": "WEB_SCRAPER_TEMPLATE", 
                "description": "Template for web scraping applications",
                "suggested_structure": [
                    "spider.py",
                    "parser.py",
                    "storage.py",
                    "proxy_manager.py",
                    "rate_limiter.py"
                ],
                "common_libraries": ["requests", "beautifulsoup4", "scrapy", "selenium"]
            },
            "GUI_APPLICATION": {
                "name": "PYQT_APP_TEMPLATE",
                "description": "Template for PyQt GUI applications",
                "suggested_structure": [
                    "main_window.py",
                    "widgets/",
                    "dialogs/",
                    "styles/",
                    "resources.qrc"
                ],
                "common_libraries": ["PyQt5", "PySide2", "qdarkstyle"]
            },
            "API_SERVER": {
                "name": "FASTAPI_SERVER_TEMPLATE",
                "description": "Template for FastAPI REST APIs",
                "suggested_structure": [
                    "main.py",
                    "routers/",
                    "models/",
                    "schemas/",
                    "dependencies.py"
                ],
                "common_libraries": ["fastapi", "uvicorn", "pydantic", "sqlalchemy"]
            },
            "AUTOMATION": {
                "name": "AUTOMATION_TEMPLATE",
                "description": "Template for automation scripts",
                "suggested_structure": [
                    "scheduler.py",
                    "tasks/",
                    "triggers/",
                    "monitors/",
                    "logs/"
                ],
                "common_libraries": ["schedule", "APScheduler", "celery", "redis"]
            },
            "MONITORING": {
                "name": "MONITORING_TEMPLATE",
                "description": "Template for monitoring systems",
                "suggested_structure": [
                    "monitor.py",
                    "alerters/",
                    "metrics/",
                    "dashboards/",
                    "reporters/"
                ],
                "common_libraries": ["prometheus_client", "grafana", "influxdb", "statsd"]
            },
            "MACHINE_LEARNING": {
                "name": "ML_PIPELINE_TEMPLATE",
                "description": "Template for machine learning pipelines",
                "suggested_structure": [
                    "data_pipeline.py",
                    "model_training.py",
                    "model_evaluation.py",
                    "inference.py",
                    "experiment_tracker.py"
                ],
                "common_libraries": ["scikit-learn", "pytorch", "tensorflow", "mlflow"]
            }
        }
    
    def intelligent_mining(self, target_path: Path, deep_analysis: bool = False) -> Dict:
        """Mineração inteligente com IA"""
        
        print(f"⛏️  Mineração inteligente em: {target_path}")
        
        mining_results = {
            "miner_id": self.miner_id,
            "target_path": str(target_path),
            "timestamp": datetime.now().isoformat(),
            "deep_analysis": deep_analysis,
            "discoveries": [],
            "patterns_found": [],
            "potential_templates": [],
            "ai_insights": [],
            "quality_assessment": {},
            "structure_analysis": {},
            "recommendations": [],
            "status": "IN_PROGRESS"
        }
        
        try:
            self.stats["last_mining"] = datetime.now().isoformat()
            
            # 1. Análise neural inicial
            neural_analysis = self._perform_neural_analysis(target_path)
            mining_results["neural_analysis"] = neural_analysis
            
            # 2. Descoberta de funcionalidades
            discoveries = self.discovery_engine.discover_functionalities(target_path, deep_analysis)
            mining_results["discoveries"] = discoveries
            
            # 3. Análise de estrutura
            structure_analysis = self._analyze_structure(target_path)
            mining_results["structure_analysis"] = structure_analysis
            
            # 4. Detecção de padrões com IA
            patterns = self._detect_patterns_with_ai(target_path, discoveries)
            mining_results["patterns_found"] = patterns
            
            # 5. Análise de complexidade
            complexity_analysis = self._analyze_complexity(target_path)
            mining_results["complexity_analysis"] = complexity_analysis
            
            # 6. Geração de templates sugeridos
            templates = self._suggest_templates(discoveries, patterns, structure_analysis)
            mining_results["potential_templates"] = templates
            
            # 7. Avaliação de qualidade neural
            quality = self._assess_quality_with_ai(target_path, discoveries, patterns)
            mining_results["quality_assessment"] = quality
            
            # 8. Extração de insights
            insights = self._extract_ai_insights(discoveries, patterns, neural_analysis, quality)
            mining_results["ai_insights"] = insights
            
            # 9. Geração de recomendações
            recommendations = self._generate_mining_recommendations(
                discoveries, patterns, templates, quality, insights
            )
            mining_results["recommendations"] = recommendations
            
            # 10. Análise de oportunidades
            opportunities = self._analyze_opportunities(discoveries, patterns, templates)
            mining_results["opportunity_analysis"] = opportunities
            
            # Atualizar estatísticas
            self.stats["total_files_mined"] += structure_analysis.get("total_files", 0)
            self.stats["total_discoveries"] += len(discoveries)
            self.stats["categories_found"].update([d.get("category", "") for d in discoveries])
            
            mining_results["status"] = "COMPLETED"
            mining_results["stats"] = {
                "files_mined": structure_analysis.get("total_files", 0),
                "discoveries_found": len(discoveries),
                "patterns_detected": len(patterns),
                "templates_suggested": len(templates),
                "categories_found": len(self.stats["categories_found"])
            }
            
            # Armazenar no histórico
            self.mining_history.append(mining_results)
            
            # Manter histórico limitado
            if len(self.mining_history) > 100:
                self.mining_history = self.mining_history[-100:]
            
        except Exception as e:
            error_msg = f"Mining error: {str(e)}"
            print(f"⚠️ {error_msg}")
            mining_results["status"] = "FAILED"
            mining_results["error"] = error_msg
        
        return mining_results
    
    def _perform_neural_analysis(self, target_path: Path) -> Dict:
        """Realiza análise neural do target"""
        neural_analysis = {
            "code_analysis": {},
            "pattern_analysis": {},
            "security_scan": {},
            "summary": {}
        }
        
        try:
            # Analisar arquivos Python principais
            python_files = list(target_path.rglob("*.py"))[:10]  # Limitar para performance
            
            for file_path in python_files[:5]:  # Analisar apenas 5 arquivos
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        code_content = f.read()
                    
                    # Análise neural do código
                    analysis = self.neural_dna.analyze_with_neural_genes(code_content)
                    
                    neural_analysis["code_analysis"][str(file_path.relative_to(target_path))] = {
                        "security": analysis.get("risk_level", "UNKNOWN"),
                        "quality": analysis.get("quality_score", 0),
                        "recommendations": analysis.get("recommendations", [])[:3]
                    }
                    
                except Exception as e:
                    print(f"⚠️ Error analyzing {file_path}: {e}")
                    continue
            
            # Resumo da análise
            if neural_analysis["code_analysis"]:
                quality_scores = [v["quality"] for v in neural_analysis["code_analysis"].values()]
                neural_analysis["summary"]["avg_quality"] = np.mean(quality_scores) if quality_scores else 0
                
                security_levels = [1 if "CRITICAL" in v["security"] or "HIGH" in v["security"] else 0 
                                 for v in neural_analysis["code_analysis"].values()]
                neural_analysis["summary"]["risk_percentage"] = np.mean(security_levels) if security_levels else 0
        
        except Exception as e:
            neural_analysis["error"] = str(e)
        
        return neural_analysis
    
    def _analyze_structure(self, target_path: Path) -> Dict:
        """Analisa estrutura do projeto"""
        structure = {
            "total_files": 0,
            "python_files": 0,
            "directory_structure": {},
            "common_patterns": [],
            "missing_patterns": [],
            "structure_quality": 0.0
        }
        
        try:
            if target_path.is_dir():
                # Mapear estrutura
                for item in target_path.rglob("*"):
                    if item.is_file():
                        structure["total_files"] += 1
                        if item.suffix == '.py':
                            structure["python_files"] += 1
                    
                    # Registrar estrutura de diretórios
                    if item.is_dir():
                        rel_path = str(item.relative_to(target_path))
                        if rel_path not in structure["directory_structure"]:
                            structure["directory_structure"][rel_path] = {
                                "file_count": 0,
                                "python_files": 0,
                                "subdirectories": []
                            }
                
                # Verificar padrões comuns
                expected_patterns = self.mining_patterns["structure_patterns"]
                
                for pattern_type, patterns in expected_patterns.items():
                    pattern_found = False
                    for pattern in patterns:
                        if pattern.endswith('/'):  # Diretório
                            dir_pattern = pattern.rstrip('/')
                            if any(dir_pattern in dir_name for dir_name in structure["directory_structure"].keys()):
                                pattern_found = True
                                structure["common_patterns"].append(f"{pattern_type}: {pattern}")
                                break
                        else:  # Arquivo
                            if any(pattern in file_name for file_name in structure["directory_structure"].keys()):
                                pattern_found = True
                                structure["common_patterns"].append(f"{pattern_type}: {pattern}")
                                break
                    
                    if not pattern_found and pattern_type in ["tests", "docs"]:
                        structure["missing_patterns"].append(pattern_type)
                
                # Calcular qualidade da estrutura
                quality_factors = []
                
                # Fator de organização
                dir_count = len(structure["directory_structure"])
                if dir_count > 0:
                    org_factor = min(dir_count / 10, 1.0)
                    quality_factors.append(org_factor)
                
                # Fator de padrões
                pattern_factor = len(structure["common_patterns"]) / len(expected_patterns)
                quality_factors.append(pattern_factor)
                
                # Fator de completude
                missing_factor = 1.0 - (len(structure["missing_patterns"]) / len(expected_patterns))
                quality_factors.append(missing_factor)
                
                structure["structure_quality"] = np.mean(quality_factors) if quality_factors else 0.0
        
        except Exception as e:
            structure["error"] = str(e)
        
        return structure
    
    def _detect_patterns_with_ai(self, target_path: Path, discoveries: List) -> List[Dict]:
        """Detecta padrões usando IA"""
        patterns = []
        
        try:
            # Usar gene de reconhecimento de padrões
            pattern_gene = self.neural_dna.neural_genes[NeuralGeneType.PATTERN_RECOGNITION]
            
            # Analisar arquivos Python
            python_files = list(target_path.rglob("*.py"))[:20]  # Limitar para performance
            
            for file_path in python_files:
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        code = f.read()
                    
                    # Extrair features para o gene
                    features = self._extract_pattern_features(code, file_path)
                    
                    # Redimensionar para o input do gene
                    if features.size > 0:
                        # Achatatar e redimensionar
                        flat_features = features.flatten()
                        if len(flat_features) > np.prod(pattern_gene.input_shape):
                            # Amostrar se muito grande
                            indices = np.linspace(0, len(flat_features)-1, np.prod(pattern_gene.input_shape)).astype(int)
                            input_features = flat_features[indices].reshape(pattern_gene.input_shape)
                        else:
                            # Preencher se muito pequeno
                            input_features = np.zeros(pattern_gene.input_shape)
                            flat_len = min(len(flat_features), np.prod(pattern_gene.input_shape))
                            input_features.flat[:flat_len] = flat_features[:flat_len]
                        
                        # Predição do gene neural
                        prediction = pattern_gene.predict(input_features)
                        
                        # Interpretar padrões encontrados
                        detected_patterns = self._interpret_pattern_prediction(prediction, code)
                        
                        if detected_patterns:
                            pattern_entry = {
                                "file": str(file_path.relative_to(target_path)),
                                "patterns": detected_patterns,
                                "confidence": float(pattern_gene.accuracy_score),
                                "prediction_vector": prediction.tolist()
                            }
                            patterns.append(pattern_entry)
                    
                except Exception as e:
                    print(f"⚠️ Pattern detection error in {file_path}: {e}")
                    continue
            
            # Agrupar padrões similares
            patterns = self._group_similar_patterns(patterns)
            
        except Exception as e:
            patterns.append({
                "error": f"Pattern detection failed: {e}",
                "status": "ERROR"
            })
        
        return patterns
    
    def _extract_pattern_features(self, code: str, file_path: Path) -> np.ndarray:
        """Extrai features para detecção de padrões"""
        features = []
        
        # Features baseadas em imports
        import_patterns = [
            ("data", ["pandas", "numpy", "polars", "dask"]),
            ("web", ["requests", "beautifulsoup", "selenium", "scrapy"]),
            ("gui", ["pyqt", "tkinter", "wx", "kivy"]),
            ("api", ["flask", "fastapi", "django", "sanic"]),
            ("ml", ["tensorflow", "pytorch", "sklearn", "keras"]),
            ("db", ["sqlalchemy", "psycopg2", "pymongo", "redis"]),
            ("test", ["pytest", "unittest", "mock", "coverage"]),
            ("async", ["asyncio", "aiohttp", "asyncpg", "trio"])
        ]
        
        code_lower = code.lower()
        
        for category, libs in import_patterns:
            count = sum(code_lower.count(lib.lower()) for lib in libs)
            features.append(count)
        
        # Features estruturais
        lines = code.splitlines()
        features.append(len(lines))
        features.append(code.count("def "))
        features.append(code.count("class "))
        features.append(code.count("import "))
        features.append(code.count("from "))
        
        # Features de complexidade
        features.append(code.count("if "))
        features.append(code.count("for "))
        features.append(code.count("while "))
        features.append(code.count("try:"))
        features.append(code.count("except"))
        
        # Features de nomeação
        file_stem = file_path.stem.lower()
        naming_patterns = ["test", "util", "helper", "manager", "handler", "service"]
        features.extend([1 if pattern in file_stem else 0 for pattern in naming_patterns])
        
        return np.array(features, dtype=np.float32)
    
    def _interpret_pattern_prediction(self, prediction: np.ndarray, code: str) -> List[str]:
        """Interpreta predição de padrões"""
        detected_patterns = []
        
        # Mapear índices de predição para padrões
        pattern_mapping = [
            "data_processing",
            "web_scraping", 
            "gui_application",
            "api_server",
            "automation",
            "monitoring",
            "machine_learning",
            "testing",
            "utilities",
            "configuration"
        ]
        
        # Encontrar padrões com alta confiança
        threshold = 0.6
        for i, score in enumerate(prediction):
            if i < len(pattern_mapping) and score > threshold:
                detected_patterns.append(pattern_mapping[i])
        
        # Verificar padrões adicionais no código
        code_lower = code.lower()
        
        # Padrões específicos
        specific_patterns = {
            "database": ["sql", "query", "select", "insert", "update", "delete"],
            "networking": ["socket", "http", "https", "url", "request", "response"],
            "concurrency": ["thread", "process", "pool", "queue", "lock", "semaphore"],
            "serialization": ["json", "yaml", "pickle", "xml", "csv"],
            "logging": ["log", "debug", "info", "warning", "error"]
        }
        
        for pattern, keywords in specific_patterns.items():
            if any(keyword in code_lower for keyword in keywords):
                if pattern not in detected_patterns:
                    detected_patterns.append(pattern)
        
        return detected_patterns
    
    def _group_similar_patterns(self, patterns: List[Dict]) -> List[Dict]:
        """Agrupa padrões similares"""
        if not patterns:
            return patterns
        
        # Agrupar por padrões similares
        pattern_groups = {}
        
        for pattern in patterns:
            pattern_key = tuple(sorted(pattern.get("patterns", [])))
            
            if pattern_key not in pattern_groups:
                pattern_groups[pattern_key] = {
                    "patterns": list(pattern_key),
                    "files": [],
                    "confidence": 0.0,
                    "count": 0
                }
            
            pattern_groups[pattern_key]["files"].append(pattern["file"])
            pattern_groups[pattern_key]["confidence"] = max(
                pattern_groups[pattern_key]["confidence"],
                pattern.get("confidence", 0)
            )
            pattern_groups[pattern_key]["count"] += 1
        
        # Converter de volta para lista
        grouped_patterns = []
        for pattern_key, group_data in pattern_groups.items():
            grouped_patterns.append({
                "patterns": group_data["patterns"],
                "file_count": group_data["count"],
                "files": group_data["files"][:5],  # Limitar a 5 arquivos
                "confidence": group_data["confidence"]
            })
        
        return grouped_patterns
    
    def _analyze_complexity(self, target_path: Path) -> Dict:
        """Analisa complexidade do código"""
        complexity = {
            "cyclomatic_complexity": 0.0,
            "cognitive_complexity": 0.0,
            "halstead_metrics": {},
            "maintainability_index": 0.0,
            "summary": ""
        }
        
        try:
            python_files = list(target_path.rglob("*.py"))[:10]
            complexities = []
            
            for file_path in python_files[:5]:
                try:
                    file_complexity = self._calculate_file_complexity(file_path)
                    complexities.append(file_complexity)
                except:
                    continue
            
            if complexities:
                # Calcular médias
                avg_cyclomatic = np.mean([c.get("cyclomatic", 0) for c in complexities])
                avg_cognitive = np.mean([c.get("cognitive", 0) for c in complexities])
                avg_maintainability = np.mean([c.get("maintainability", 0) for c in complexities])
                
                complexity["cyclomatic_complexity"] = avg_cyclomatic
                complexity["cognitive_complexity"] = avg_cognitive
                complexity["maintainability_index"] = avg_maintainability
                
                # Interpretar
                if avg_cyclomatic < 10:
                    complexity["summary"] = "LOW_COMPLEXITY"
                elif avg_cyclomatic < 20:
                    complexity["summary"] = "MODERATE_COMPLEXITY"
                elif avg_cyclomatic < 30:
                    complexity["summary"] = "HIGH_COMPLEXITY"
                else:
                    complexity["summary"] = "VERY_HIGH_COMPLEXITY"
        
        except Exception as e:
            complexity["error"] = str(e)
        
        return complexity
    
    def _calculate_file_complexity(self, file_path: Path) -> Dict:
        """Calcula complexidade de um arquivo"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                code = f.read()
            
            # Métricas simplificadas
            lines = code.splitlines()
            
            # Complexidade ciclomática simplificada
            decision_points = (
                code.count("if ") + code.count("elif ") + 
                code.count("for ") + code.count("while ") +
                code.count("except ") + code.count("case ")
            )
            
            # Complexidade cognitiva simplificada
            nesting_level = 0
            max_nesting = 0
            for line in lines:
                indent = len(line) - len(line.lstrip())
                if indent > nesting_level:
                    nesting_level = indent
                    max_nesting = max(max_nesting, nesting_level // 4)
                elif indent < nesting_level:
                    nesting_level = indent
            
            cognitive = decision_points + max_nesting * 2
            
            # Índice de manutenibilidade simplificado
            lines_of_code = len([l for l in lines if l.strip()])
            comments = len([l for l in lines if l.strip().startswith("#")])
            comment_ratio = comments / max(lines_of_code, 1)
            
            maintainability = max(0, 100 - decision_points - max_nesting * 5 + comment_ratio * 20)
            
            return {
                "cyclomatic": decision_points + 1,  # +1 para a função base
                "cognitive": cognitive,
                "maintainability": min(max(maintainability, 0), 100),
                "lines_of_code": lines_of_code,
                "comment_ratio": comment_ratio
            }
            
        except:
            return {"cyclomatic": 0, "cognitive": 0, "maintainability": 0}
    
    def _suggest_templates(self, discoveries: List, patterns: List, structure: Dict) -> List[Dict]:
        """Sugere templates baseados nas descobertas"""
        templates = []
        
        try:
            # Mapear categorias para templates
            category_count = {}
            for discovery in discoveries:
                category = discovery.get("category", "UNKNOWN")
                category_count[category] = category_count.get(category, 0) + 1
            
            # Encontrar categorias dominantes
            dominant_categories = [
                cat for cat, count in category_count.items() 
                if count >= 2 and cat != "UNKNOWN"
            ]
            
            for category in dominant_categories:
                if category in self.template_mapping:
                    template_info = self.template_mapping[category].copy()
                    
                    # Personalizar baseado nas descobertas
                    category_discoveries = [
                        d for d in discoveries 
                        if d.get("category") == category
                    ]
                    
                    template_info.update({
                        "based_on_category": category,
                        "discovery_count": len(category_discoveries),
                        "confidence": min(len(category_discoveries) / 5, 1.0),
                        "suggested_improvements": self._suggest_improvements(category_discoveries),
                        "matching_patterns": [
                            p["patterns"] for p in patterns 
                            if any(pat in str(p).lower() for pat in category.lower().split("_"))
                        ][:3]
                    })
                    
                    templates.append(template_info)
            
            # Sugerir templates baseados em padrões estruturais
            structure_quality = structure.get("structure_quality", 0)
            if structure_quality < 0.5:
                templates.append({
                    "name": "PROJECT_STRUCTURE_TEMPLATE",
                    "description": "Template for improving project structure",
                    "based_on": "LOW_STRUCTURE_QUALITY",
                    "confidence": 1.0 - structure_quality,
                    "suggested_improvements": [
                        "Add missing test directory",
                        "Organize code into modules",
                        "Add documentation structure"
                    ]
                })
        
        except Exception as e:
            templates.append({
                "error": f"Template suggestion failed: {e}",
                "status": "ERROR"
            })
        
        return templates
    
    def _suggest_improvements(self, discoveries: List) -> List[str]:
        """Sugere melhorias baseadas nas descobertas"""
        improvements = []
        
        if not discoveries:
            return improvements
        
        # Análise de características comuns
        all_features = []
        for discovery in discoveries:
            features = discovery.get("features", {})
            all_features.append(features)
        
        # Verificar imports faltantes
        common_imports = set()
        for features in all_features:
            imports = features.get("imports", [])
            common_imports.update(imports)
        
        if len(common_imports) > 0:
            improvements.append(f"Centralize imports: {', '.join(list(common_imports)[:3])}")
        
        # Verificar padrões de complexidade
        complexity_scores = [d.get("complexity", 0) for d in discoveries]
        avg_complexity = np.mean(complexity_scores) if complexity_scores else 0
        
        if avg_complexity > 0.7:
            improvements.append("Refactor high complexity code")
        
        return improvements
    
    def _assess_quality_with_ai(self, target_path: Path, discoveries: List, patterns: List) -> Dict:
        """Avalia qualidade usando IA"""
        quality = {
            "overall_score": 0.0,
            "categories": {},
            "issues": [],
            "strengths": [],
            "recommendations": []
        }
        
        try:
            quality_factors = []
            
            # 1. Fator de descobertas
            if discoveries:
                discovery_confidence = np.mean([d.get("confidence", 0) for d in discoveries])
                quality_factors.append(discovery_confidence * 0.3)
                quality["categories"]["discovery_quality"] = discovery_confidence
            
            # 2. Fator de padrões
            if patterns:
                pattern_confidence = np.mean([p.get("confidence", 0) for p in patterns])
                quality_factors.append(pattern_confidence * 0.2)
                quality["categories"]["pattern_quality"] = pattern_confidence
            
            # 3. Fator de estrutura
            structure_files = list(target_path.rglob("*"))
            if structure_files:
                # Verificar organização
                dir_count = len([f for f in structure_files if f.is_dir()])
                file_count = len([f for f in structure_files if f.is_file()])
                
                org_factor = min(dir_count / max(file_count, 1) * 10, 1.0)
                quality_factors.append(org_factor * 0.2)
                quality["categories"]["organization"] = org_factor
            
            # 4. Fator de documentação
            doc_files = list(target_path.glob("README*")) + list(target_path.glob("*.md"))
            doc_factor = min(len(doc_files) * 0.3, 1.0)
            quality_factors.append(doc_factor * 0.15)
            quality["categories"]["documentation"] = doc_factor
            
            # 5. Fator de testes
            test_files = list(target_path.rglob("test_*.py")) + list(target_path.rglob("*_test.py"))
            test_factor = min(len(test_files) * 0.2, 1.0)
            quality_factors.append(test_factor * 0.15)
            quality["categories"]["testing"] = test_factor
            
            # Calcular score geral
            if quality_factors:
                quality["overall_score"] = np.mean(quality_factors)
            
            # Identificar issues
            if quality["overall_score"] < 0.5:
                quality["issues"].append("LOW_OVERALL_QUALITY")
            
            if quality["categories"].get("documentation", 0) < 0.3:
                quality["issues"].append("INSUFFICIENT_DOCUMENTATION")
            
            if quality["categories"].get("testing", 0) < 0.2:
                quality["issues"].append("INSUFFICIENT_TESTING")
            
            # Identificar strengths
            if quality["overall_score"] > 0.7:
                quality["strengths"].append("HIGH_OVERALL_QUALITY")
            
            if quality["categories"].get("discovery_quality", 0) > 0.7:
                quality["strengths"].append("WELL_STRUCTURED_DISCOVERIES")
            
            if quality["categories"].get("pattern_quality", 0) > 0.7:
                quality["strengths"].append("CLEAR_CODE_PATTERNS")
            
            # Gerar recomendações
            if "LOW_OVERALL_QUALITY" in quality["issues"]:
                quality["recommendations"].append("Focus on improving overall code quality")
            
            if "INSUFFICIENT_DOCUMENTATION" in quality["issues"]:
                quality["recommendations"].append("Add README and code documentation")
            
            if "INSUFFICIENT_TESTING" in quality["issues"]:
                quality["recommendations"].append("Implement test suite")
        
        except Exception as e:
            quality["error"] = str(e)
        
        return quality
    
    def _extract_ai_insights(self, discoveries: List, patterns: List, 
                             neural_analysis: Dict, quality: Dict) -> List[str]:
        """Extrai insights inteligentes baseados em IA"""
        
        insights = []
        
        try:
            # Insights baseados em descobertas
            if discoveries:
                categories = [d.get("category", "UNKNOWN") for d in discoveries]
                unique_categories = set(categories) - {"UNKNOWN"}
                
                if unique_categories:
                    insights.append(
                        f"🧠 IA IDENTIFICOU: {len(unique_categories)} categorias de funcionalidades: " +
                        ", ".join(list(unique_categories)[:5])
                    )
                
                # Verificar diversidade
                if len(discoveries) > 10:
                    insights.append(
                        "🧠 IA INSIGHT: Código multifuncional - Forte candidato para arquitetura modular"
                    )
                
                # Verificar qualidade das descobertas
                avg_confidence = np.mean([d.get("confidence", 0) for d in discoveries])
                if avg_confidence > 0.8:
                    insights.append("🧠 IA AVALIA: Descobertas de alta confiança")
                elif avg_confidence < 0.4:
                    insights.append("🧠 IA AVALIA: Descobertas de baixa confiança - Revisar código")
            
            # Insights baseados em padrões
            if patterns:
                unique_patterns = set()
                for pattern in patterns:
                    unique_patterns.update(pattern.get("patterns", []))
                
                insights.append(f"🧠 IA DETECTOU: {len(unique_patterns)} padrões arquiteturais distintos")
                
                # Verificar padrões de qualidade
                quality_patterns = {"test", "util", "service", "handler", "manager"}
                found_quality_patterns = unique_patterns.intersection(quality_patterns)
                
                if found_quality_patterns:
                    insights.append(
                        f"🧠 IA INSIGHT: Padrões de qualidade encontrados: {', '.join(found_quality_patterns)}"
                    )
            
            # Insights da análise neural
            neural_summary = neural_analysis.get("summary", {})
            avg_quality = neural_summary.get("avg_quality", 0)
            
            if avg_quality > 0.8:
                insights.append("🧠 IA AVALIA: Qualidade de código EXCELENTE")
            elif avg_quality > 0.6:
                insights.append("🧠 IA AVALIA: Qualidade de código BOA")
            elif avg_quality > 0.4:
                insights.append("🧠 IA AVALIA: Qualidade de código REGULAR")
            else:
                insights.append("🧠 IA AVALIA: Qualidade de código BAIXA - Necessita atenção")
            
            # Insights de qualidade
            overall_quality = quality.get("overall_score", 0)
            if overall_quality > 0.7:
                insights.append("🧠 IA AVALIA: Projeto bem estruturado e documentado")
            elif overall_quality < 0.4:
                insights.append("🧠 IA AVALIA: Projeto necessita melhorias estruturais")
            
            # Insights sobre oportunidades
            if discoveries and patterns:
                template_potential = min(len(discoveries) / 10, 1.0) * min(len(patterns) / 5, 1.0)
                if template_potential > 0.6:
                    insights.append("🧠 IA IDENTIFICA: Alto potencial para geração de templates")
            
        except Exception as e:
            insights.append(f"⚠️ Erro na extração de insights: {e}")
        
        return insights
    
    def _generate_mining_recommendations(self, discoveries: List, patterns: List,
                                         templates: List, quality: Dict, insights: List) -> List[str]:
        """Gera recomendações de mineração"""
        recommendations = []
        
        try:
            # Recomendações baseadas em qualidade
            if quality.get("overall_score", 0) < 0.5:
                recommendations.append("🎯 PRIORIDADE: Melhorar qualidade geral do código")
            
            # Recomendações baseadas em descobertas
            if discoveries:
                low_confidence_discoveries = [d for d in discoveries if d.get("confidence", 0) < 0.4]
                if low_confidence_discoveries:
                    recommendations.append("🔍 Revisar descobertas de baixa confiança")
            
            # Recomendações baseadas em templates
            if templates:
                recommendations.append("🏗️  Implementar templates sugeridos para padronização")
            
            # Recomendações baseadas em padrões
            if patterns:
                complex_patterns = [p for p in patterns if len(p.get("patterns", [])) > 3]
                if complex_patterns:
                    recommendations.append("⚙️  Simplificar padrões arquiteturais complexos")
            
            # Recomendações gerais
            if not discoveries:
                recommendations.append("📝 Adicionar documentação para facilitar mineração")
            
            if not patterns:
                recommendations.append("🔄 Refatorar código para identificar padrões mais claros")
        
        except Exception as e:
            recommendations.append(f"⚠️ Erro na geração de recomendações: {e}")
        
        return recommendations
    
    def _analyze_opportunities(self, discoveries: List, patterns: List, templates: List) -> Dict:
        """Analisa oportunidades de melhoria"""
        opportunities = {
            "template_opportunities": len(templates),
            "refactoring_opportunities": 0,
            "optimization_opportunities": 0,
            "documentation_opportunities": 0,
            "testing_opportunities": 0,
            "total_opportunities": 0
        }
        
        try:
            # Oportunidades de refatoração
            if discoveries:
                complex_discoveries = [d for d in discoveries if d.get("complexity", 0) > 0.7]
                opportunities["refactoring_opportunities"] = len(complex_discoveries)
            
            # Oportunidades de otimização
            if patterns:
                repeated_patterns = [p for p in patterns if p.get("file_count", 0) > 3]
                opportunities["optimization_opportunities"] = len(repeated_patterns)
            
            # Oportunidades de documentação
            if discoveries:
                undocumented_discoveries = [d for d in discoveries 
                                          if not d.get("features", {}).get("has_docstrings", False)]
                opportunities["documentation_opportunities"] = len(undocumented_discoveries) // 2
            
            # Oportunidades de teste
            if discoveries:
                testable_discoveries = [d for d in discoveries 
                                       if d.get("category") not in ["UTILITIES", "UNKNOWN"]]
                opportunities["testing_opportunities"] = len(testable_discoveries)
            
            # Total
            opportunities["total_opportunities"] = sum(
                opportunities[k] for k in opportunities 
                if k.endswith("_opportunities") and k != "total_opportunities"
            )
        
        except Exception as e:
            opportunities["error"] = str(e)
        
        return opportunities
    
    def get_mining_stats(self) -> Dict:
        """Retorna estatísticas do minerador"""
        return {
            "miner_id": self.miner_id,
            "total_files_mined": self.stats["total_files_mined"],
            "total_discoveries": self.stats["total_discoveries"],
            "unique_categories": len(self.stats["categories_found"]),
            "last_mining": self.stats["last_mining"],
            "history_size": len(self.mining_history)
        }
    
    def save_mining_results(self, filepath: str):
        """Salva resultados de mineração"""
        results_data = {
            "miner_id": self.miner_id,
            "save_date": datetime.now().isoformat(),
            "total_mining_sessions": len(self.mining_history),
            "recent_results": self.mining_history[-10:] if self.mining_history else [],
            "stats": self.stats
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(results_data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Resultados de mineração salvos em: {filepath}")


class DiscoveryEngine:
    """Motor de descoberta com IA"""
    
    def __init__(self, neural_dna: SynthiaNeuralDNA):
        self.neural_dna = neural_dna
        self.discovery_cache = {}
        self.pattern_cache = {}
    
    def discover_functionalities(self, target_path: Path, deep: bool = False) -> List[Dict]:
        """Descobre funcionalidades usando IA"""
        
        functionalities = []
        
        try:
            # Analisar arquivos Python
            python_files = list(target_path.rglob("*.py"))
            if not deep:
                python_files = python_files[:20]  # Limitar para performance
            
            for file_path in python_files:
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        code = f.read()
                    
                    # Usar IA para descobrir funcionalidades
                    functionality = self._analyze_functionality(code, file_path, target_path)
                    
                    if functionality and functionality.get("category") != "UNKNOWN":
                        functionalities.append(functionality)
                    
                except Exception as e:
                    print(f"⚠️ Error analyzing {file_path}: {e}")
                    continue
            
            # Agrupar funcionalidades similares
            grouped = self._group_similar_functionalities(functionalities)
            
            return grouped
            
        except Exception as e:
            return [{
                "error": str(e), 
                "status": "DISCOVERY_FAILED",
                "category": "UNKNOWN"
            }]
    
    def _analyze_functionality(self, code: str, file_path: Path, base_path: Path) -> Dict:
        """Analisa funcionalidade do código com IA"""
        
        # Extrair características
        features = {
            "imports": self._extract_imports(code),
            "functions": self._extract_function_names(code),
            "classes": self._extract_class_names(code),
            "patterns": self._detect_code_patterns(code),
            "complexity": self._calculate_complexity(code),
            "has_docstrings": self._has_docstrings(code),
            "has_type_hints": self._has_type_hints(code),
            "line_count": len(code.splitlines())
        }
        
        # Classificar funcionalidade usando IA
        functionality_type = self._classify_functionality(features)
        
        # Avaliar qualidade com gene neural
        quality_gene = self.neural_dna.neural_genes[NeuralGeneType.QUALITY_PREDICTION]
        
        # Criar features para predição de qualidade
        quality_features = np.zeros(quality_gene.input_shape[0] if isinstance(quality_gene.input_shape, tuple) else 20)
        
        # Preencher features
        quality_features[0] = features["line_count"] / 1000
        quality_features[1] = len(features["functions"]) / max(features["line_count"] / 10, 1)
        quality_features[2] = len(features["classes"]) / max(features["line_count"] / 20, 1)
        quality_features[3] = 1 if features["has_docstrings"] else 0
        quality_features[4] = 1 if features["has_type_hints"] else 0
        quality_features[5] = features["complexity"] / 10
        
        # Fazer predição
        quality_score = quality_gene.predict(quality_features.reshape(1, -1))[0]
        
        # Calcular confiança
        confidence = self._calculate_confidence(features, functionality_type)
        
        # Identificar usos potenciais
        potential_uses = self._identify_potential_uses(features, functionality_type)
        
        return {
            "file": str(file_path.relative_to(base_path)),
            "category": functionality_type,
            "confidence": float(confidence),
            "features": features,
            "quality_score": float(quality_score),
            "potential_uses": potential_uses,
            "complexity": features["complexity"]
        }
    
    def _extract_imports(self, code: str) -> List[str]:
        """Extrai imports do código"""
        imports = []
        
        try:
            # Usar AST para análise precisa
            tree = ast.parse(code)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    for alias in node.names:
                        imports.append(f"{module}.{alias.name}" if module else alias.name)
        
        except:
            # Fallback para regex
            import_pattern = r'^\s*(?:from\s+(\S+)\s+import|import\s+(\S+))'
            lines = code.splitlines()
            for line in lines:
                match = re.search(import_pattern, line)
                if match:
                    if match.group(1):  # from X import Y
                        imports.append(match.group(1))
                    elif match.group(2):  # import X
                        imports.append(match.group(2))
        
        return imports
    
    def _extract_function_names(self, code: str) -> List[str]:
        """Extrai nomes de funções"""
        functions = []
        
        try:
            tree = ast.parse(code)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append(node.name)
        
        except:
            # Fallback para regex
            func_pattern = r'def\s+(\w+)\s*\('
            functions = re.findall(func_pattern, code)
        
        return functions
    
    def _extract_class_names(self, code: str) -> List[str]:
        """Extrai nomes de classes"""
        classes = []
        
        try:
            tree = ast.parse(code)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    classes.append(node.name)
        
        except:
            # Fallback para regex
            class_pattern = r'class\s+(\w+)'
            classes = re.findall(class_pattern, code)
        
        return classes
    
    def _detect_code_patterns(self, code: str) -> List[str]:
        """Detecta padrões no código"""
        patterns = []
        
        # Padrões comuns
        pattern_checks = [
            ("database", ["sql", "query", "select", "insert", "update"]),
            ("api", ["request", "response", "endpoint", "route"]),
            ("async", ["async", "await", "asyncio"]),
            ("decorator", ["@"]),
            ("generator", ["yield"]),
            ("context_manager", ["with ", "contextmanager"]),
            ("error_handling", ["try:", "except", "finally"]),
            ("logging", ["log", "logger", "logging"]),
            ("config", ["config", "settings", "env"]),
            ("test", ["assert", "pytest", "unittest"])
        ]
        
        code_lower = code.lower()
        
        for pattern_name, keywords in pattern_checks:
            if any(keyword in code_lower for keyword in keywords):
                patterns.append(pattern_name)
        
        return patterns
    
    def _calculate_complexity(self, code: str) -> float:
        """Calcula complexidade do código"""
        # Complexidade simplificada
        decision_points = (
            code.count("if ") + code.count("elif ") + 
            code.count("for ") + code.count("while ") +
            code.count("except ")
        )
        
        function_count = code.count("def ")
        class_count = code.count("class ")
        
        complexity = decision_points + function_count * 2 + class_count * 3
        
        return min(complexity / 10, 1.0)
    
    def _has_docstrings(self, code: str) -> bool:
        """Verifica se tem docstrings"""
        return '"""' in code or "'''" in code
    
    def _has_type_hints(self, code: str) -> bool:
        """Verifica se tem type hints"""
        type_hint_patterns = ["->", ":", "List[", "Dict[", "Tuple[", "Optional["]
        return any(pattern in code for pattern in type_hint_patterns)
    
    def _classify_functionality(self, features: Dict) -> str:
        """Classifica tipo de funcionalidade usando regras + IA"""
        
        imports = " ".join(features["imports"]).lower()
        functions = " ".join(features["functions"]).lower()
        classes = " ".join(features["classes"]).lower()
        patterns = features["patterns"]
        
        all_text = f"{imports} {functions} {classes} {' '.join(patterns)}".lower()
        
        # Regras baseadas em imports e padrões
        classification_rules = [
            (["pandas", "numpy", "dataframe", "series", "csv", "excel"], MiningCategory.DATA_PROCESSING),
            (["requests", "beautifulsoup", "selenium", "scrapy", "html", "parse"], MiningCategory.WEB_SCRAPING),
            (["pyqt", "tkinter", "gui", "widget", "window", "dialog"], MiningCategory.GUI_APPLICATION),
            (["flask", "fastapi", "django", "rest", "api", "endpoint"], MiningCategory.API_SERVER),
            (["schedule", "cron", "automate", "task", "pipeline"], MiningCategory.AUTOMATION),
            (["log", "monitor", "alert", "metric", "grafana"], MiningCategory.MONITORING),
            (["tensorflow", "pytorch", "sklearn", "model", "train", "predict"], MiningCategory.MACHINE_LEARNING),
            (["test", "pytest", "unittest", "assert", "fixture"], MiningCategory.TESTING),
            (["os", "sys", "path", "shutil", "re", "datetime"], MiningCategory.UTILITIES)
        ]
        
        for keywords, category in classification_rules:
            if any(keyword in all_text for keyword in keywords):
                return category.value
        
        # Fallback baseado em nomes de funções/classes
        function_rules = [
            (["process", "transform", "clean", "filter", "aggregate"], MiningCategory.DATA_PROCESSING),
            (["crawl", "scrape", "extract", "parse", "download"], MiningCategory.WEB_SCRAPING),
            (["window", "dialog", "widget", "button", "layout"], MiningCategory.GUI_APPLICATION),
            (["router", "controller", "handler", "endpoint", "resource"], MiningCategory.API_SERVER),
            (["automate", "schedule", "trigger", "task", "workflow"], MiningCategory.AUTOMATION),
            (["monitor", "alert", "check", "watch", "report"], MiningCategory.MONITORING),
            (["train", "predict", "classify", "regress", "model"], MiningCategory.MACHINE_LEARNING)
        ]
        
        for keywords, category in function_rules:
            if any(keyword in functions or keyword in classes for keyword in keywords):
                return category.value
        
        return MiningCategory.UNKNOWN.value
    
    def _calculate_confidence(self, features: Dict, category: str) -> float:
        """Calcula confiança na classificação"""
        confidence = 0.5  # Base
        
        # Aumentar confiança baseado em evidências
        evidence_count = 0
        total_evidence = 0
        
        # Verificar imports relevantes
        relevant_imports = {
            MiningCategory.DATA_PROCESSING: ["pandas", "numpy"],
            MiningCategory.WEB_SCRAPING: ["requests", "beautifulsoup"],
            MiningCategory.GUI_APPLICATION: ["pyqt", "tkinter"],
            MiningCategory.API_SERVER: ["flask", "fastapi"],
            MiningCategory.MACHINE_LEARNING: ["tensorflow", "pytorch"]
        }
        
        category_enum = MiningCategory(category)
        if category_enum in relevant_imports:
            for imp in relevant_imports[category_enum]:
                if any(imp in i.lower() for i in features["imports"]):
                    evidence_count += 1
                total_evidence += 1
        
        # Verificar nomes relevantes
        relevant_names = {
            MiningCategory.DATA_PROCESSING: ["process", "data", "transform"],
            MiningCategory.WEB_SCRAPING: ["crawl", "scrape", "extract"],
            MiningCategory.API_SERVER: ["api", "endpoint", "route"]
        }
        
        if category_enum in relevant_names:
            all_names = features["functions"] + features["classes"]
            for name in relevant_names[category_enum]:
                if any(name in n.lower() for n in all_names):
                    evidence_count += 1
                total_evidence += 1
        
        # Calcular confiança final
        if total_evidence > 0:
            evidence_ratio = evidence_count / total_evidence
            confidence = 0.3 + evidence_ratio * 0.7
        
        return min(confidence, 0.95)
    
    def _identify_potential_uses(self, features: Dict, category: str) -> List[str]:
        """Identifica usos potenciais"""
        potential_uses = []
        
        base_uses = {
            MiningCategory.DATA_PROCESSING: [
                "ETL pipelines",
                "Data analysis",
                "Report generation",
                "Data cleaning",
                "Statistical analysis"
            ],
            MiningCategory.WEB_SCRAPING: [
                "Data collection",
                "Competitor monitoring",
                "Price tracking",
                "Content aggregation",
                "SEO analysis"
            ],
            MiningCategory.GUI_APPLICATION: [
                "Desktop applications",
                "Data visualization",
                "Configuration tools",
                "Administration panels",
                "Interactive dashboards"
            ],
            MiningCategory.API_SERVER: [
                "REST APIs",
                "Microservices",
                "Backend services",
                "Webhooks",
                "Integration endpoints"
            ],
            MiningCategory.AUTOMATION: [
                "Scheduled tasks",
                "Workflow automation",
                "Batch processing",
                "System administration",
                "DevOps automation"
            ]
        }
        
        category_enum = MiningCategory(category)
        if category_enum in base_uses:
            potential_uses = base_uses[category_enum][:3]  # Limitar a 3
        
        return potential_uses
    
    def _group_similar_functionalities(self, functionalities: List[Dict]) -> List[Dict]:
        """Agrupa funcionalidades similares"""
        if not functionalities:
            return []
        
        # Agrupar por categoria
        categories = {}
        for func in functionalities:
            category = func.get("category", "UNKNOWN")
            if category not in categories:
                categories[category] = []
            categories[category].append(func)
        
        # Criar grupos consolidados
        grouped = []
        for category, funcs in categories.items():
            if category == "UNKNOWN":
                # Manter desconhecidos separados
                for func in funcs:
                    grouped.append(func)
            else:
                # Consolidar categorias conhecidas
                avg_confidence = np.mean([f.get("confidence", 0) for f in funcs])
                avg_quality = np.mean([f.get("quality_score", 0) for f in funcs])
                all_features = {}
                
                # Combinar features
                for func in funcs:
                    for key, value in func.get("features", {}).items():
                        if key not in all_features:
                            all_features[key] = []
                        if isinstance(value, list):
                            all_features[key].extend(value)
                        else:
                            all_features[key].append(value)
                
                # Consolidar features
                consolidated_features = {}
                for key, values in all_features.items():
                    if isinstance(values[0], list):
                        # Lista de listas - achatar
                        flat_list = []
                        for sublist in values:
                            if isinstance(sublist, list):
                                flat_list.extend(sublist)
                            else:
                                flat_list.append(sublist)
                        consolidated_features[key] = list(set(flat_list))
                    else:
                        # Lista de valores - manter únicos
                        consolidated_features[key] = list(set(values))
                
                grouped.append({
                    "category": category,
                    "confidence": float(avg_confidence),
                    "quality_score": float(avg_quality),
                    "features": consolidated_features,
                    "file_count": len(funcs),
                    "files": [f["file"] for f in funcs[:5]],  # Limitar a 5 arquivos
                    "complexity": np.mean([f.get("complexity", 0) for f in funcs])
                })
        
        return grouped