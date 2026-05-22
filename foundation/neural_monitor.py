#!/usr/bin/env python3
"""
NEURAL MONITOR - Monitoria com IA desde a fundação
"""

import numpy as np
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import json
import hashlib
from dataclasses import dataclass, field
from enum import Enum
from .neural_dna import SynthiaNeuralDNA, NeuralGeneType


class MonitorAlertLevel(Enum):
    """Níveis de alerta do monitor"""
    INFO = "INFO"
    WARNING = "WARNING"
    CRITICAL = "CRITICAL"
    SECURITY = "SECURITY"
    EVOLUTION = "EVOLUTION"


@dataclass
class MonitorAlert:
    """Alerta do monitor"""
    level: MonitorAlertLevel
    message: str
    source: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    confidence: float = field(default=0.0)
    metadata: Dict = field(default_factory=dict)
    
    def to_dict(self) -> Dict:
        return {
            "level": self.level.value,
            "message": self.message,
            "source": self.source,
            "timestamp": self.timestamp,
            "confidence": self.confidence,
            "metadata": self.metadata
        }


class NeuralMonitor:
    """Monitor com IA embutida na fundação"""
    
    def __init__(self, neural_dna: SynthiaNeuralDNA, monitor_id: str = "SYNTHIA_NEURAL_MONITOR"):
        self.neural_dna = neural_dna
        self.monitor_id = monitor_id
        
        # Histórico e estado
        self.monitoring_history = []
        self.alerts_history = []
        self.metrics_history = []
        self.anomaly_history = []
        
        # Configurações
        self.config = {
            "check_interval": 60,  # segundos
            "alert_thresholds": {
                "security_risk": 0.7,
                "anomaly_score": 0.8,
                "quality_drop": 0.3,
                "performance_degradation": 0.5
            },
            "monitoring_enabled": True,
            "real_time_alerts": True,
            "log_level": "INFO"
        }
        
        # Estatísticas
        self.stats = {
            "total_checks": 0,
            "alerts_generated": 0,
            "anomalies_detected": 0,
            "last_check": None,
            "uptime": datetime.now().isoformat()
        }
        
        # Sistemas especializados
        self.anomaly_detector = self._build_anomaly_detector()
        self.pattern_learner = self._build_pattern_learner()
        self.performance_monitor = self._build_performance_monitor()
        
        print(f"👁️ Monitor {monitor_id} inicializado")
    
    def _build_anomaly_detector(self) -> Dict:
        """Constrói detector de anomalias baseado em IA"""
        return {
            "model": "IsolationForest",
            "features": ["file_size", "modification_age", "complexity", "dependencies"],
            "threshold": 0.75,
            "sensitivity": 0.85,
            "training_samples": 1000,
            "last_trained": datetime.now().isoformat()
        }
    
    def _build_pattern_learner(self) -> Dict:
        """Constrói aprendiz de padrões"""
        return {
            "model": "LSTM",
            "sequence_length": 100,
            "embedding_dim": 64,
            "learning_rate": 0.001,
            "memory_size": 10000,
            "pattern_types": ["temporal", "structural", "behavioral", "performance"]
        }
    
    def _build_performance_monitor(self) -> Dict:
        """Constrói monitor de performance"""
        return {
            "metrics": ["response_time", "cpu_usage", "memory_usage", "disk_io", "network_io"],
            "baseline_period": 3600,  # 1 hora
            "degradation_threshold": 0.2,
            "sampling_rate": 1.0
        }
    
    def monitor_with_ai(self, target_path: Path, depth: int = 2) -> Dict:
        """Monitora com IA integrada"""
        
        print(f"🧠 Monitorando com IA: {target_path}")
        
        analysis_results = {
            "monitor_id": self.monitor_id,
            "path": str(target_path),
            "timestamp": datetime.now().isoformat(),
            "depth_level": depth,
            "neural_analysis": {},
            "anomalies": [],
            "predictions": {},
            "ai_recommendations": [],
            "alerts": [],
            "metrics": {},
            "status": "IN_PROGRESS"
        }
        
        try:
            self.stats["total_checks"] += 1
            self.stats["last_check"] = datetime.now().isoformat()
            
            # 1. Análise neural do código
            code_analysis = self._analyze_code_with_neural_dna(target_path)
            analysis_results["neural_analysis"] = code_analysis
            
            # 2. Detecção de anomalias estruturais
            structural_anomalies = self._detect_structural_anomalies(target_path, depth)
            analysis_results["anomalies"].extend(structural_anomalies)
            
            # 3. Monitoramento de performance
            performance_metrics = self._collect_performance_metrics(target_path)
            analysis_results["metrics"].update(performance_metrics)
            
            # 4. Detecção de anomalias temporais
            temporal_anomalies = self._detect_temporal_anomalies(target_path)
            analysis_results["anomalies"].extend(temporal_anomalies)
            
            # 5. Análise de dependências
            dependency_analysis = self._analyze_dependencies(target_path)
            analysis_results.update(dependency_analysis)
            
            # 6. Predições baseadas em IA
            predictions = self._make_intelligent_predictions(
                code_analysis, structural_anomalies, performance_metrics
            )
            analysis_results["predictions"] = predictions
            
            # 7. Gerar alertas inteligentes
            alerts = self._generate_intelligent_alerts(
                code_analysis, structural_anomalies, predictions
            )
            analysis_results["alerts"] = alerts
            
            # 8. Gerar recomendações de IA
            recommendations = self._generate_ai_recommendations(
                code_analysis, structural_anomalies, predictions, alerts
            )
            analysis_results["ai_recommendations"] = recommendations
            
            # 9. Aprender com esta monitoria
            learning_results = self._learn_from_monitoring(analysis_results)
            analysis_results["learning"] = learning_results
            
            # 10. Verificar necessidade de evolução
            evolution_check = self._check_evolution_needs(analysis_results)
            analysis_results["evolution_check"] = evolution_check
            
            # Atualizar estatísticas
            if alerts:
                self.stats["alerts_generated"] += len(alerts)
            if structural_anomalies or temporal_anomalies:
                self.stats["anomalies_detected"] += len(structural_anomalies) + len(temporal_anomalies)
            
            analysis_results["status"] = "COMPLETED"
            analysis_results["stats"] = self.stats.copy()
            
        except Exception as e:
            error_msg = f"Monitoring error: {str(e)}"
            print(f"⚠️ {error_msg}")
            analysis_results["status"] = "FAILED"
            analysis_results["error"] = error_msg
            
            # Gerar alerta de erro
            error_alert = MonitorAlert(
                level=MonitorAlertLevel.CRITICAL,
                message=f"Monitoring failed: {str(e)}",
                source="NeuralMonitor",
                confidence=1.0,
                metadata={"error": repr(e)}
            )
            analysis_results["alerts"].append(error_alert.to_dict())
        
        # Armazenar no histórico
        self.monitoring_history.append(analysis_results)
        
        # Manter histórico limitado
        if len(self.monitoring_history) > 1000:
            self.monitoring_history = self.monitoring_history[-1000:]
        
        return analysis_results
    
    def _analyze_code_with_neural_dna(self, target_path: Path) -> Dict:
        """Analisa código usando DNA neural"""
        code_analysis = {
            "files_analyzed": 0,
            "security_assessments": [],
            "quality_assessments": [],
            "pattern_recognitions": [],
            "summary": {}
        }
        
        try:
            # Analisar arquivos Python
            python_files = list(target_path.rglob("*.py"))[:50]  # Limitar para performance
            
            for file_path in python_files:
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        code_content = f.read()
                    
                    # Análise neural
                    neural_analysis = self.neural_dna.analyze_with_neural_genes(code_content)
                    
                    # Extrair informações importantes
                    file_analysis = {
                        "file": str(file_path.relative_to(target_path)),
                        "size": len(code_content),
                        "lines": len(code_content.splitlines()),
                        "neural_analysis": neural_analysis
                    }
                    
                    # Adicionar às categorias
                    if "SECURITY_ASSESSMENT" in neural_analysis.get("neural_analysis", {}):
                        security = neural_analysis["neural_analysis"]["SECURITY_ASSESSMENT"]
                        file_analysis["security"] = security
                        code_analysis["security_assessments"].append(file_analysis)
                    
                    if "QUALITY_PREDICTION" in neural_analysis.get("neural_analysis", {}):
                        quality = neural_analysis["neural_analysis"]["QUALITY_PREDICTION"]
                        file_analysis["quality"] = quality
                        code_analysis["quality_assessments"].append(file_analysis)
                    
                    if "PATTERN_RECOGNITION" in neural_analysis.get("neural_analysis", {}):
                        pattern = neural_analysis["neural_analysis"]["PATTERN_RECOGNITION"]
                        file_analysis["pattern"] = pattern
                        code_analysis["pattern_recognitions"].append(file_analysis)
                    
                    code_analysis["files_analyzed"] += 1
                    
                except Exception as e:
                    print(f"⚠️ Error analyzing {file_path}: {e}")
                    continue
            
            # Criar resumo
            if code_analysis["security_assessments"]:
                risk_scores = [a["security"]["prediction"][0] 
                             for a in code_analysis["security_assessments"] 
                             if "prediction" in a.get("security", {})]
                code_analysis["summary"]["avg_security_risk"] = np.mean(risk_scores) if risk_scores else 0
            
            if code_analysis["quality_assessments"]:
                quality_scores = [a["quality"]["prediction"][0] 
                                for a in code_analysis["quality_assessments"] 
                                if "prediction" in a.get("quality", {})]
                code_analysis["summary"]["avg_quality"] = np.mean(quality_scores) if quality_scores else 0
            
            code_analysis["summary"]["total_files"] = code_analysis["files_analyzed"]
            
        except Exception as e:
            code_analysis["error"] = str(e)
        
        return code_analysis
    
    def _detect_structural_anomalies(self, target_path: Path, depth: int) -> List[Dict]:
        """Detecta anomalias estruturais usando IA"""
        anomalies = []
        
        try:
            if target_path.is_dir():
                # Obter estrutura esperada
                expected_structure = self._get_expected_structure(target_path)
                
                # Verificar todos os arquivos e diretórios
                for item in target_path.rglob("*"):
                    if depth > 0 and len(item.relative_to(target_path).parts) > depth:
                        continue
                    
                    anomaly = self._check_structural_anomaly(item, expected_structure, target_path)
                    if anomaly:
                        anomalies.append(anomaly)
                
                # Verificar padrões de estrutura
                pattern_anomalies = self._detect_structure_pattern_anomalies(target_path)
                anomalies.extend(pattern_anomalies)
            
            elif target_path.is_file():
                # Verificar anomalias em arquivo individual
                file_anomalies = self._check_file_anomalies(target_path)
                anomalies.extend(file_anomalies)
        
        except Exception as e:
            anomalies.append({
                "type": "DETECTION_ERROR",
                "error": str(e),
                "confidence": 0.0
            })
        
        return anomalies
    
    def _get_expected_structure(self, target_path: Path) -> Dict:
        """Obtém estrutura esperada baseada em padrões"""
        
        # Padrões comuns de projetos Python
        expected = {
            "required_dirs": ["src", "tests", "docs"],
            "optional_dirs": ["data", "config", "logs", "examples", "notebooks"],
            "required_files": ["README.md", "requirements.txt", "setup.py", "__init__.py"],
            "file_patterns": {
                "test_*.py": "tests/",
                "*.py": ["src/", "."],
                "*.json": "config/",
                "*.yml": "config/",
                "*.md": "docs/"
            },
            "naming_conventions": {
                "modules": "snake_case",
                "classes": "CamelCase",
                "functions": "snake_case",
                "variables": "snake_case"
            }
        }
        
        return expected
    
    def _check_structural_anomaly(self, item: Path, expected: Dict, base_path: Path) -> Optional[Dict]:
        """Verifica anomalia estrutural em um item"""
        
        rel_path = item.relative_to(base_path)
        
        # Verificar diretórios obrigatórios faltando
        if item.is_dir():
            dir_name = item.name
            if dir_name in expected["required_dirs"]:
                # Diretório obrigatório presente - OK
                return None
            
            # Verificar se diretório está em local errado
            for pattern, expected_location in expected["file_patterns"].items():
                if dir_name in pattern or pattern in dir_name:
                    if isinstance(expected_location, list):
                        if not any(str(rel_path.parent).startswith(loc) for loc in expected_location):
                            return {
                                "type": "MISPLACED_DIRECTORY",
                                "item": str(rel_path),
                                "description": f"Directory '{dir_name}' might be misplaced",
                                "expected_locations": expected_location,
                                "confidence": 0.7
                            }
        
        # Verificar arquivos
        elif item.is_file():
            file_name = item.name
            
            # Verificar arquivos obrigatórios faltando em nível raiz
            if str(rel_path.parent) == "." and file_name in expected["required_files"]:
                # Arquivo obrigatório presente - OK
                return None
            
            # Verificar padrões de nomeação
            naming_issue = self._check_naming_convention(item, expected["naming_conventions"])
            if naming_issue:
                return naming_issue
            
            # Verificar localização baseada em padrão
            for pattern, expected_location in expected["file_patterns"].items():
                if file_name.endswith(pattern.replace("*", "")) or pattern.replace("*", "") in file_name:
                    if isinstance(expected_location, list):
                        if not any(str(rel_path.parent).startswith(loc) for loc in expected_location):
                            return {
                                "type": "MISPLACED_FILE",
                                "item": str(rel_path),
                                "description": f"File '{file_name}' might be misplaced",
                                "expected_locations": expected_location,
                                "confidence": 0.6
                            }
        
        return None
    
    def _check_naming_convention(self, item: Path, conventions: Dict) -> Optional[Dict]:
        """Verifica convenções de nomeação"""
        
        file_name = item.stem
        
        # Verificar módulos Python
        if item.suffix == '.py':
            if file_name.startswith('test_') or file_name.endswith('_test'):
                # Arquivos de teste - padrão diferente
                return None
            
            # Verificar snake_case para módulos
            if not all(c.islower() or c == '_' for c in file_name if not c.isdigit()):
                return {
                    "type": "NAMING_CONVENTION",
                    "item": str(item),
                    "description": f"Module name '{file_name}' should be snake_case",
                    "convention": conventions["modules"],
                    "confidence": 0.8
                }
        
        return None
    
    def _detect_structure_pattern_anomalies(self, target_path: Path) -> List[Dict]:
        """Detecta anomalias de padrão de estrutura"""
        anomalies = []
        
        try:
            # Verificar profundidade excessiva
            max_depth = 0
            deep_items = []
            
            for item in target_path.rglob("*"):
                depth = len(item.relative_to(target_path).parts)
                if depth > max_depth:
                    max_depth = depth
                
                if depth > 8:  # Profundidade excessiva
                    deep_items.append(str(item.relative_to(target_path)))
            
            if deep_items:
                anomalies.append({
                    "type": "EXCESSIVE_DEPTH",
                    "description": f"Excessive directory depth detected (max: {max_depth})",
                    "deep_items": deep_items[:5],  # Limitar
                    "confidence": 0.6
                })
            
            # Verificar muitos arquivos em um diretório
            for item in target_path.rglob("*"):
                if item.is_dir():
                    file_count = len([f for f in item.iterdir() if f.is_file()])
                    if file_count > 50:  # Muitos arquivos
                        anomalies.append({
                            "type": "TOO_MANY_FILES",
                            "directory": str(item.relative_to(target_path)),
                            "file_count": file_count,
                            "description": f"Too many files in directory ({file_count})",
                            "confidence": 0.5
                        })
        
        except Exception as e:
            print(f"⚠️ Error detecting structure patterns: {e}")
        
        return anomalies
    
    def _check_file_anomalies(self, file_path: Path) -> List[Dict]:
        """Verifica anomalias em arquivo individual"""
        anomalies = []
        
        try:
            if file_path.exists():
                stat = file_path.stat()
                
                # Verificar tamanho
                if stat.st_size == 0:
                    anomalies.append({
                        "type": "EMPTY_FILE",
                        "file": str(file_path),
                        "description": "File is empty",
                        "confidence": 1.0
                    })
                
                elif stat.st_size > 10 * 1024 * 1024:  # 10MB
                    anomalies.append({
                        "type": "LARGE_FILE",
                        "file": str(file_path),
                        "size_mb": stat.st_size / (1024 * 1024),
                        "description": f"File is very large ({stat.st_size / (1024 * 1024):.1f} MB)",
                        "confidence": 0.7
                    })
                
                # Verificar permissões
                if file_path.suffix == '.py' and not (stat.st_mode & 0o100):  # Não executável
                    anomalies.append({
                        "type": "NON_EXECUTABLE_PYTHON",
                        "file": str(file_path),
                        "description": "Python file is not executable",
                        "confidence": 0.3
                    })
        
        except Exception as e:
            anomalies.append({
                "type": "FILE_CHECK_ERROR",
                "file": str(file_path),
                "error": str(e),
                "confidence": 0.0
            })
        
        return anomalies
    
    def _detect_temporal_anomalies(self, target_path: Path) -> List[Dict]:
        """Detecta anomalias temporais"""
        anomalies = []
        
        try:
            current_time = datetime.now()
            
            if target_path.exists():
                stat = target_path.stat()
                
                # Idade do arquivo
                mtime = datetime.fromtimestamp(stat.st_mtime)
                age_days = (current_time - mtime).days
                
                # Verificar arquivos muito antigos
                if age_days > 365:  # 1 ano
                    anomalies.append({
                        "type": "OLD_FILE",
                        "item": str(target_path),
                        "age_days": age_days,
                        "description": f"File not modified in {age_days} days",
                        "confidence": 0.6
                    })
                
                # Verificar arquivos modificados recentemente mas com conteúdo antigo
                if age_days < 1 and target_path.suffix == '.py':
                    # Verificar se há padrões antigos no conteúdo
                    try:
                        with open(target_path, "r", encoding="utf-8") as f:
                            content = f.read()
                        
                        # Padrões antigos
                        old_patterns = ["python2", "print ", "xrange", ".iteritems()"]
                        old_count = sum(content.count(pattern) for pattern in old_patterns)
                        
                        if old_count > 3:
                            anomalies.append({
                                "type": "OLD_CODE_IN_NEW_FILE",
                                "file": str(target_path),
                                "description": "Recently modified file contains old Python patterns",
                                "old_patterns_found": old_count,
                                "confidence": 0.5
                            })
                    
                    except:
                        pass
            
            # Para diretórios, verificar distribuição temporal
            if target_path.is_dir():
                modification_dates = []
                for file in target_path.rglob("*"):
                    if file.is_file():
                        try:
                            mtime = datetime.fromtimestamp(file.stat().st_mtime)
                            modification_dates.append(mtime)
                        except:
                            continue
                
                if modification_dates:
                    # Calcular variância temporal
                    days_ago = [(current_time - date).days for date in modification_dates]
                    variance = np.var(days_ago) if len(days_ago) > 1 else 0
                    
                    if variance > 10000:  # Alta variância
                        anomalies.append({
                            "type": "TEMPORAL_VARIANCE",
                            "directory": str(target_path),
                            "description": "High variance in file modification dates",
                            "variance": variance,
                            "confidence": 0.4
                        })
        
        except Exception as e:
            anomalies.append({
                "type": "TEMPORAL_ANALYSIS_ERROR",
                "error": str(e),
                "confidence": 0.0
            })
        
        return anomalies
    
    def _collect_performance_metrics(self, target_path: Path) -> Dict:
        """Coleta métricas de performance"""
        metrics = {
            "file_count": 0,
            "total_size_bytes": 0,
            "avg_file_size": 0,
            "python_files": 0,
            "depth_stats": {},
            "structure_complexity": 0
        }
        
        try:
            if target_path.is_dir():
                # Contar arquivos e tamanhos
                all_files = list(target_path.rglob("*"))
                file_count = len([f for f in all_files if f.is_file()])
                total_size = sum(f.stat().st_size for f in all_files if f.is_file())
                
                metrics["file_count"] = file_count
                metrics["total_size_bytes"] = total_size
                metrics["avg_file_size"] = total_size / max(file_count, 1)
                
                # Arquivos Python
                python_files = list(target_path.rglob("*.py"))
                metrics["python_files"] = len(python_files)
                
                # Complexidade de estrutura
                if python_files:
                    avg_lines = sum(len(open(f, 'r', encoding='utf-8', errors='ignore').read().splitlines()) 
                                   for f in python_files[:10]) / max(len(python_files[:10]), 1)
                    metrics["structure_complexity"] = avg_lines
        
        except Exception as e:
            metrics["error"] = str(e)
        
        return metrics
    
    def _analyze_dependencies(self, target_path: Path) -> Dict:
        """Analisa dependências do projeto"""
        dependencies = {
            "imports_found": [],
            "external_dependencies": [],
            "internal_dependencies": [],
            "dependency_issues": []
        }
        
        try:
            if target_path.is_dir():
                # Procurar requirements.txt
                req_file = target_path / "requirements.txt"
                if req_file.exists():
                    with open(req_file, "r", encoding="utf-8") as f:
                        for line in f:
                            line = line.strip()
                            if line and not line.startswith("#"):
                                dependencies["external_dependencies"].append(line)
                
                # Analisar imports Python
                for py_file in target_path.rglob("*.py"):
                    try:
                        with open(py_file, "r", encoding="utf-8") as f:
                            content = f.read()
                        
                        # Extrair imports
                        import_lines = [l for l in content.splitlines() if l.strip().startswith(("import ", "from "))]
                        
                        for imp in import_lines:
                            if imp not in dependencies["imports_found"]:
                                dependencies["imports_found"].append(imp)
                    
                    except:
                        continue
                
                # Verificar problemas de dependência
                if dependencies["external_dependencies"] and not dependencies["imports_found"]:
                    dependencies["dependency_issues"].append({
                        "type": "UNUSED_DEPENDENCIES",
                        "description": "requirements.txt found but no imports detected",
                        "confidence": 0.7
                    })
        
        except Exception as e:
            dependencies["error"] = str(e)
        
        return {"dependencies": dependencies}
    
    def _make_intelligent_predictions(self, code_analysis: Dict, 
                                     anomalies: List, 
                                     metrics: Dict) -> Dict:
        """Faz predições inteligentes baseadas em IA"""
        
        predictions = {
            "health_prediction": 0.0,
            "risk_prediction": 0.0,
            "maintenance_needed": False,
            "evolution_potential": 0.0,
            "refactoring_priority": "LOW",
            "security_status": "UNKNOWN",
            "quality_trend": "STABLE"
        }
        
        try:
            # Usar DNA neural para predições
            summary = code_analysis.get("summary", {})
            
            # Predição de saúde
            health_factors = []
            
            # Fator de segurança
            avg_security_risk = summary.get("avg_security_risk", 0.5)
            health_factors.append(1.0 - avg_security_risk)
            
            # Fator de qualidade
            avg_quality = summary.get("avg_quality", 0.5)
            health_factors.append(avg_quality)
            
            # Fator de anomalias
            anomaly_factor = 1.0 / (1 + len(anomalies) * 0.1)
            health_factors.append(anomaly_factor)
            
            predictions["health_prediction"] = np.mean(health_factors) if health_factors else 0.5
            
            # Predição de risco
            risk_factors = []
            risk_factors.append(avg_security_risk)
            risk_factors.append(len(anomalies) / 10)  # Normalizar
            
            predictions["risk_prediction"] = np.mean(risk_factors) if risk_factors else 0.5
            
            # Necessidade de manutenção
            predictions["maintenance_needed"] = (
                predictions["health_prediction"] < 0.6 or 
                predictions["risk_prediction"] > 0.4 or 
                len(anomalies) > 5
            )
            
            # Potencial evolutivo
            evolution_factors = []
            
            # Complexidade moderada é boa para evolução
            complexity = metrics.get("structure_complexity", 0)
            evolution_factors.append(min(complexity / 100, 1.0))
            
            # Boa qualidade ajuda evolução
            evolution_factors.append(avg_quality)
            
            # Poucas anomalias ajuda
            evolution_factors.append(anomaly_factor)
            
            predictions["evolution_potential"] = np.mean(evolution_factors) if evolution_factors else 0.5
            
            # Prioridade de refatoração
            if predictions["health_prediction"] < 0.4 or predictions["risk_prediction"] > 0.7:
                predictions["refactoring_priority"] = "HIGH"
            elif predictions["health_prediction"] < 0.6 or predictions["risk_prediction"] > 0.5:
                predictions["refactoring_priority"] = "MEDIUM"
            else:
                predictions["refactoring_priority"] = "LOW"
            
            # Status de segurança
            if avg_security_risk > 0.8:
                predictions["security_status"] = "CRITICAL"
            elif avg_security_risk > 0.6:
                predictions["security_status"] = "HIGH"
            elif avg_security_risk > 0.4:
                predictions["security_status"] = "MEDIUM"
            elif avg_security_risk > 0.2:
                predictions["security_status"] = "LOW"
            else:
                predictions["security_status"] = "VERY_LOW"
        
        except Exception as e:
            predictions["error"] = str(e)
        
        return predictions
    
    def _generate_intelligent_alerts(self, code_analysis: Dict, 
                                    anomalies: List, 
                                    predictions: Dict) -> List[Dict]:
        """Gera alertas inteligentes"""
        alerts = []
        
        try:
            # Alertas baseados em anomalias
            for anomaly in anomalies:
                if anomaly.get("confidence", 0) > 0.7:
                    alert = MonitorAlert(
                        level=MonitorAlertLevel.WARNING,
                        message=f"Anomaly detected: {anomaly.get('type', 'UNKNOWN')}",
                        source="AnomalyDetector",
                        confidence=anomaly.get("confidence", 0),
                        metadata=anomaly
                    )
                    alerts.append(alert.to_dict())
            
            # Alertas baseados em segurança
            summary = code_analysis.get("summary", {})
            avg_security_risk = summary.get("avg_security_risk", 0)
            
            if avg_security_risk > 0.8:
                alert = MonitorAlert(
                    level=MonitorAlertLevel.SECURITY,
                    message="CRITICAL security risk detected",
                    source="SecurityAssessment",
                    confidence=0.9,
                    metadata={"avg_security_risk": avg_security_risk}
                )
                alerts.append(alert.to_dict())
            elif avg_security_risk > 0.6:
                alert = MonitorAlert(
                    level=MonitorAlertLevel.WARNING,
                    message="HIGH security risk detected",
                    source="SecurityAssessment",
                    confidence=0.7,
                    metadata={"avg_security_risk": avg_security_risk}
                )
                alerts.append(alert.to_dict())
            
            # Alertas baseados em qualidade
            avg_quality = summary.get("avg_quality", 0.5)
            if avg_quality < 0.4:
                alert = MonitorAlert(
                    level=MonitorAlertLevel.WARNING,
                    message="LOW code quality detected",
                    source="QualityAssessment",
                    confidence=0.8,
                    metadata={"avg_quality": avg_quality}
                )
                alerts.append(alert.to_dict())
            
            # Alertas baseados em predições
            if predictions.get("maintenance_needed", False):
                alert = MonitorAlert(
                    level=MonitorAlertLevel.WARNING,
                    message="Maintenance needed based on system analysis",
                    source="PredictionEngine",
                    confidence=0.6,
                    metadata=predictions
                )
                alerts.append(alert.to_dict())
            
            # Alertas evolutivos
            evolution_potential = predictions.get("evolution_potential", 0)
            if evolution_potential > 0.7:
                alert = MonitorAlert(
                    level=MonitorAlertLevel.EVOLUTION,
                    message="High evolution potential detected",
                    source="EvolutionEngine",
                    confidence=evolution_potential,
                    metadata={"evolution_potential": evolution_potential}
                )
                alerts.append(alert.to_dict())
        
        except Exception as e:
            error_alert = MonitorAlert(
                level=MonitorAlertLevel.CRITICAL,
                message=f"Alert generation error: {str(e)}",
                source="AlertSystem",
                confidence=1.0,
                metadata={"error": repr(e)}
            )
            alerts.append(error_alert.to_dict())
        
        return alerts
    
    def _generate_ai_recommendations(self, code_analysis: Dict, 
                                     anomalies: List, 
                                     predictions: Dict,
                                     alerts: List) -> List[str]:
        """Gera recomendações inteligentes baseadas em IA"""
        
        recommendations = []
        
        try:
            # Recomendações baseadas na análise neural
            summary = code_analysis.get("summary", {})
            avg_security_risk = summary.get("avg_security_risk", 0)
            avg_quality = summary.get("avg_quality", 0.5)
            
            if avg_security_risk > 0.6:
                recommendations.append(
                    "🧠 IA RECOMENDA: Revisão de segurança urgente"
                )
                recommendations.append(
                    "🔒 IA SUGERE: Implementar auditoria de segurança automatizada"
                )
            
            if avg_quality < 0.5:
                recommendations.append(
                    "🧠 IA RECOMENDA: Refatoração para melhorar qualidade do código"
                )
                recommendations.append(
                    "📈 IA SUGERE: Implementar testes automatizados"
                )
            
            # Recomendações baseadas em anomalias
            if anomalies:
                structural_anomalies = [a for a in anomalies if "STRUCTURAL" in a.get("type", "")]
                if structural_anomalies:
                    recommendations.append(
                        f"🏗️  IA DETECTOU: {len(structural_anomalies)} anomalias estruturais - Revisar organização"
                    )
                
                naming_anomalies = [a for a in anomalies if "NAMING" in a.get("type", "")]
                if naming_anomalies:
                    recommendations.append(
                        "📝 IA RECOMENDA: Padronizar convenções de nomenclatura"
                    )
            
            # Recomendações baseadas em predições
            if predictions.get("maintenance_needed", False):
                recommendations.append(
                    "🔧 IA PREDIÇÃO: Manutenção preventiva necessária"
                )
                recommendations.append(
                    "⏰ IA SUGERE: Agendar ciclo de refatoração"
                )
            
            if predictions.get("evolution_potential", 0) > 0.7:
                recommendations.append(
                    "🚀 IA IDENTIFICOU: Alto potencial evolutivo - Considerar expansão de funcionalidades"
                )
            
            # Recomendações baseadas em alertas
            security_alerts = [a for a in alerts if a.get("level") == "SECURITY"]
            if security_alerts:
                recommendations.append(
                    "🛡️  IA ALERTA: Implementar medidas de segurança adicionais"
                )
        
        except Exception as e:
            recommendations.append(f"⚠️  Erro na geração de recomendações: {e}")
        
        return recommendations
    
    def _learn_from_monitoring(self, analysis_results: Dict) -> Dict:
        """Aprende com os resultados da monitoria"""
        learning_result = {
            "genes_updated": 0,
            "knowledge_expanded": False,
            "patterns_learned": 0
        }
        
        try:
            # Atualizar genes neurais com novos dados
            for gene_type, gene in self.neural_dna.neural_genes.items():
                # Gerar dados simulados para aprendizado
                mock_data = np.random.random(gene.input_shape)
                mock_labels = np.random.random(gene.output_shape)
                
                # Ajustar baseado nos resultados
                if gene_type == NeuralGeneType.SECURITY_ASSESSMENT:
                    risk_score = analysis_results.get("predictions", {}).get("risk_prediction", 0.5)
                    mock_labels = np.array([risk_score])
                
                elif gene_type == NeuralGeneType.QUALITY_PREDICTION:
                    quality_score = analysis_results.get("predictions", {}).get("health_prediction", 0.5)
                    mock_labels = np.array([quality_score])
                
                gene.learn(mock_data, mock_labels)
                learning_result["genes_updated"] += 1
            
            # Expansão do conhecimento embutido
            new_patterns = self._extract_new_patterns(analysis_results)
            if new_patterns:
                learning_result["knowledge_expanded"] = True
                learning_result["patterns_learned"] = len(new_patterns)
            
            print(f"🧬 {learning_result['genes_updated']} genes neurais atualizados com aprendizado")
            
        except Exception as e:
            learning_result["error"] = str(e)
        
        return learning_result
    
    def _extract_new_patterns(self, analysis_results: Dict) -> List:
        """Extrai novos padrões da análise"""
        new_patterns = []
        
        try:
            # Extrair padrões de anomalias
            anomalies = analysis_results.get("anomalies", [])
            for anomaly in anomalies:
                anomaly_type = anomaly.get("type", "")
                if anomaly_type and anomaly_type not in self.neural_dna.embedded_knowledge.get("monitoring_patterns", []):
                    new_patterns.append(anomaly_type)
        
        except Exception as e:
            print(f"⚠️ Error extracting patterns: {e}")
        
        return new_patterns
    
    def _check_evolution_needs(self, analysis_results: Dict) -> Dict:
        """Verifica necessidade de evolução"""
        evolution_check = {
            "needs_evolution": False,
            "evolution_type": None,
            "confidence": 0.0,
            "reasons": []
        }
        
        try:
            predictions = analysis_results.get("predictions", {})
            anomalies = analysis_results.get("anomalies", [])
            
            # Razões para evolução
            if predictions.get("health_prediction", 0) < 0.5:
                evolution_check["needs_evolution"] = True
                evolution_check["reasons"].append("Low health score")
                evolution_check["confidence"] = max(evolution_check["confidence"], 0.6)
            
            if predictions.get("risk_prediction", 0) > 0.6:
                evolution_check["needs_evolution"] = True
                evolution_check["reasons"].append("High risk score")
                evolution_check["confidence"] = max(evolution_check["confidence"], 0.7)
            
            if len(anomalies) > 10:
                evolution_check["needs_evolution"] = True
                evolution_check["reasons"].append("Many anomalies detected")
                evolution_check["confidence"] = max(evolution_check["confidence"], 0.5)
            
            # Determinar tipo de evolução
            if evolution_check["needs_evolution"]:
                if predictions.get("health_prediction", 0) < 0.4:
                    evolution_check["evolution_type"] = "MAJOR_REWRITE"
                elif predictions.get("risk_prediction", 0) > 0.7:
                    evolution_check["evolution_type"] = "SECURITY_OVERHAUL"
                else:
                    evolution_check["evolution_type"] = "GRADUAL_IMPROVEMENT"
        
        except Exception as e:
            evolution_check["error"] = str(e)
        
        return evolution_check
    
    def get_monitoring_stats(self) -> Dict:
        """Retorna estatísticas do monitor"""
        return {
            "monitor_id": self.monitor_id,
            "total_checks": self.stats["total_checks"],
            "alerts_generated": self.stats["alerts_generated"],
            "anomalies_detected": self.stats["anomalies_detected"],
            "uptime": self.stats["uptime"],
            "last_check": self.stats["last_check"],
            "history_size": len(self.monitoring_history)
        }
    
    def save_monitoring_history(self, filepath: str):
        """Salva histórico de monitoria"""
        history_data = {
            "monitor_id": self.monitor_id,
            "save_date": datetime.now().isoformat(),
            "total_entries": len(self.monitoring_history),
            "monitoring_history": self.monitoring_history[-100:],  # Últimas 100 entradas
            "alerts_history": self.alerts_history[-100:],
            "stats": self.stats
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(history_data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Histórico de monitoria salvo em: {filepath}")