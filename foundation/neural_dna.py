#!/usr/bin/env python3
"""
NEURAL DNA - CÓDIGO GENÉTICO COM IA
DNA com capacidades de aprendizado desde a fundação
"""

import numpy as np
from enum import Enum, auto
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import hashlib
import json
import pickle


class NeuralGeneType(Enum):
    """Tipos de genes neurais no DNA Synthia"""
    PATTERN_RECOGNITION = auto()      # Reconhecimento de padrões
    ANOMALY_DETECTION = auto()        # Detecção de anomalias
    CODE_UNDERSTANDING = auto()       # Compreensão de código
    SECURITY_ASSESSMENT = auto()      # Avaliação de segurança
    QUALITY_PREDICTION = auto()       # Predição de qualidade
    EVOLUTION_PLANNING = auto()       # Planejamento de evolução


@dataclass
class NeuralGene:
    """Gene neural com capacidades de aprendizado"""
    gene_type: NeuralGeneType
    neural_architecture: str           # 'CNN', 'RNN', 'Transformer', etc
    input_shape: Tuple[int, ...]
    output_shape: Tuple[int, ...]
    trained_weights: bytes = field(default=b"")
    training_data_hash: str = field(default="")
    accuracy_score: float = field(default=0.0)
    last_trained: str = field(default="")
    learning_rate: float = field(default=0.001)
    
    def __post_init__(self):
        """Inicialização pós-criação"""
        if not self.last_trained:
            self.last_trained = datetime.now().isoformat()
    
    def predict(self, input_data: np.ndarray) -> np.ndarray:
        """Faz predição usando o gene neural"""
        try:
            # Simulação de predição neural
            # Em produção, usaria tensorflow/pytorch
            np.random.seed(hash(self.training_data_hash) % 10000)
            
            # Baseado na arquitetura
            if self.neural_architecture in ['CNN', 'ConvNet']:
                # Simular CNN para padrões
                result = self._cnn_prediction(input_data)
            elif self.neural_architecture in ['RNN', 'LSTM', 'GRU']:
                # Simular RNN para sequências
                result = self._rnn_prediction(input_data)
            elif self.neural_architecture == 'Autoencoder':
                # Simular autoencoder para anomalias
                result = self._autoencoder_prediction(input_data)
            elif self.neural_architecture == 'RandomForest':
                # Simular Random Forest para qualidade
                result = self._random_forest_prediction(input_data)
            else:
                # Fallback
                result = np.random.random(self.output_shape)
            
            # Ajustar com accuracy
            noise = np.random.random(self.output_shape) * (1 - self.accuracy_score)
            result = result * self.accuracy_score + noise * (1 - self.accuracy_score)
            
            return np.clip(result, 0, 1)
            
        except Exception as e:
            print(f"⚠️ Erro na predição do gene {self.gene_type}: {e}")
            return np.random.random(self.output_shape)
    
    def learn(self, new_data: np.ndarray, labels: np.ndarray = None):
        """Aprende com novos dados"""
        try:
            # Atualizar hash de treinamento
            data_hash = hashlib.sha256(new_data.tobytes()).hexdigest()
            if labels is not None:
                data_hash = hashlib.sha256(
                    data_hash.encode() + labels.tobytes()
                ).hexdigest()
            
            self.training_data_hash = data_hash
            self.last_trained = datetime.now().isoformat()
            
            # Simular aprendizado (accuracy aumenta)
            learning_gain = 0.01 * (1 - self.accuracy_score)
            self.accuracy_score = min(self.accuracy_score + learning_gain, 0.99)
            
            # Simular pesos treinados
            self.trained_weights = pickle.dumps({
                'weights': np.random.random(100).tobytes(),
                'last_update': self.last_trained,
                'data_hash': self.training_data_hash
            })
            
            print(f"🧬 Gene {self.gene_type.name} aprendeu. Nova accuracy: {self.accuracy_score:.2%}")
            
        except Exception as e:
            print(f"⚠️ Erro no aprendizado do gene {self.gene_type}: {e}")
    
    def _cnn_prediction(self, input_data: np.ndarray) -> np.ndarray:
        """Simulação de CNN"""
        # Simular convoluções e pooling
        if input_data.ndim >= 3:
            # Para imagens/padrões
            pooled = input_data.mean(axis=(0, 1)) if input_data.shape[0] > 1 else input_data.flatten()
        else:
            pooled = input_data.flatten()
        
        # Normalizar
        pooled = pooled / (np.max(np.abs(pooled)) + 1e-10)
        
        # Reduzir para output_shape
        if len(pooled) > self.output_shape[0]:
            step = len(pooled) // self.output_shape[0]
            return np.array([pooled[i*step] for i in range(self.output_shape[0])])
        else:
            return np.random.random(self.output_shape)
    
    def _rnn_prediction(self, input_data: np.ndarray) -> np.ndarray:
        """Simulação de RNN"""
        # Para sequências temporais
        if input_data.ndim >= 2:
            seq_features = input_data.mean(axis=0)
        else:
            seq_features = input_data
        
        return np.tanh(seq_features[:self.output_shape[0]])
    
    def _autoencoder_prediction(self, input_data: np.ndarray) -> np.ndarray:
        """Simulação de Autoencoder"""
        # Reconstrução para detecção de anomalias
        reconstruction_error = np.random.random(self.output_shape) * 0.1
        return reconstruction_error
    
    def _random_forest_prediction(self, input_data: np.ndarray) -> np.ndarray:
        """Simulação de Random Forest"""
        # Baseado em features
        features = input_data.flatten()[:20]
        if len(features) < 2:
            return np.array([0.5])
        
        # Média ponderada das features
        weights = np.linspace(0.1, 1.0, len(features))
        weighted_sum = np.sum(features * weights)
        
        return np.array([weighted_sum / np.sum(weights)])
    
    def to_dict(self) -> Dict:
        """Converte gene para dicionário"""
        return {
            'gene_type': self.gene_type.name,
            'neural_architecture': self.neural_architecture,
            'input_shape': list(self.input_shape),
            'output_shape': list(self.output_shape),
            'accuracy_score': self.accuracy_score,
            'last_trained': self.last_trained,
            'learning_rate': self.learning_rate
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'NeuralGene':
        """Cria gene a partir de dicionário"""
        return cls(
            gene_type=NeuralGeneType[data['gene_type']],
            neural_architecture=data['neural_architecture'],
            input_shape=tuple(data['input_shape']),
            output_shape=tuple(data['output_shape']),
            accuracy_score=data.get('accuracy_score', 0.0),
            last_trained=data.get('last_trained', ''),
            learning_rate=data.get('learning_rate', 0.001)
        )


class SynthiaNeuralDNA:
    """DNA com capacidades neurais embutidas"""
    
    def __init__(self, dna_id: str = "SYNTHIA_NEURAL_DNA_v1.0"):
        self.dna_id = dna_id
        self.creation_date = datetime.now().isoformat()
        
        # Genes neurais essenciais
        self.neural_genes = self._initialize_neural_genes()
        
        # Arquitetura de IA da fundação
        self.neural_architecture = {
            "input_layer": "Code + Metadata + Structure",
            "hidden_layers": [
                "Pattern Recognition Network",
                "Security Assessment Network", 
                "Quality Prediction Network",
                "Anomaly Detection Network",
                "Evolution Planning Network"
            ],
            "output_layer": "Actions + Predictions + Evolutions",
            "learning_algorithm": "Reinforcement Learning + Supervised",
            "memory_system": "Experience Replay Buffer",
            "reward_function": "System Health + Efficiency + Security",
            "adaptation_rate": 0.01
        }
        
        # Conhecimento embutido
        self.embedded_knowledge = self._load_embedded_knowledge()
        
        # Histórico de evolução
        self.evolution_history = []
        self.mutation_count = 0
        
        print(f"🧬 DNA {dna_id} inicializado com {len(self.neural_genes)} genes neurais")
    
    def _initialize_neural_genes(self) -> Dict[NeuralGeneType, NeuralGene]:
        """Inicializa genes neurais com capacidades básicas"""
        
        genes = {}
        
        # Gene de reconhecimento de padrões
        genes[NeuralGeneType.PATTERN_RECOGNITION] = NeuralGene(
            gene_type=NeuralGeneType.PATTERN_RECOGNITION,
            neural_architecture="CNN",
            input_shape=(64, 64, 3),  # Padrões visuais reduzidos
            output_shape=(8,),  # 8 tipos de padrões
            accuracy_score=0.75,
            learning_rate=0.001
        )
        
        # Gene de detecção de anomalias
        genes[NeuralGeneType.ANOMALY_DETECTION] = NeuralGene(
            gene_type=NeuralGeneType.ANOMALY_DETECTION,
            neural_architecture="Autoencoder",
            input_shape=(32,),  # Features reduzidas
            output_shape=(1,),  # Score de anomalia
            accuracy_score=0.80,
            learning_rate=0.0005
        )
        
        # Gene de avaliação de segurança
        genes[NeuralGeneType.SECURITY_ASSESSMENT] = NeuralGene(
            gene_type=NeuralGeneType.SECURITY_ASSESSMENT,
            neural_architecture="RNN",
            input_shape=(50, 8),  # Sequência reduzida
            output_shape=(4,),  # 4 níveis de risco
            accuracy_score=0.78,
            learning_rate=0.001
        )
        
        # Gene de predição de qualidade
        genes[NeuralGeneType.QUALITY_PREDICTION] = NeuralGene(
            gene_type=NeuralGeneType.QUALITY_PREDICTION,
            neural_architecture="RandomForest",
            input_shape=(16,),  # Características reduzidas
            output_shape=(1,),  # Score de qualidade 0-100
            accuracy_score=0.72,
            learning_rate=0.01
        )
        
        # Gene de compreensão de código
        genes[NeuralGeneType.CODE_UNDERSTANDING] = NeuralGene(
            gene_type=NeuralGeneType.CODE_UNDERSTANDING,
            neural_architecture="Transformer",
            input_shape=(100, 16),  # Tokens de código
            output_shape=(10,),  # 10 categorias de código
            accuracy_score=0.65,
            learning_rate=0.0001
        )
        
        # Gene de planejamento evolutivo
        genes[NeuralGeneType.EVOLUTION_PLANNING] = NeuralGene(
            gene_type=NeuralGeneType.EVOLUTION_PLANNING,
            neural_architecture="Reinforcement",
            input_shape=(20,),  # Estado do sistema
            output_shape=(5,),  # 5 ações evolutivas
            accuracy_score=0.70,
            learning_rate=0.001
        )
        
        return genes
    
    def _load_embedded_knowledge(self) -> Dict:
        """Carrega conhecimento pré-treinado embutido"""
        
        return {
            "code_patterns": {
                "security_risk": [
                    "eval(", "exec(", "__import__", "os.system", 
                    "subprocess.call", "pickle.loads", "marshal.loads",
                    "yaml.load", "json.loads", "input()", "compile("
                ],
                "quality_indicators": [
                    "type hints", "docstrings", "tests", "logging",
                    "error handling", "config files", "modular design",
                    "dependency injection", "interfaces", "abstractions"
                ],
                "performance_issues": [
                    "nested_loops", "global_vars", "heavy_imports",
                    "recursion_depth", "memory_leak", "cpu_intensive",
                    "blocking_io", "sync_operations", "tight_coupling"
                ],
                "best_practices": [
                    "modular", "documented", "tested", "typed",
                    "decoupled", "configurable", "monitored", "secured",
                    "scalable", "maintainable"
                ],
                "design_patterns": [
                    "singleton", "factory", "observer", "strategy",
                    "adapter", "decorator", "command", "template",
                    "proxy", "chain_of_responsibility"
                ]
            },
            "security_patterns": {
                "critical": [
                    "hardcoded_secrets", "unsafe_deserialization",
                    "sql_injection", "command_injection", "path_traversal",
                    "xxe", "ssrf", "rce", "idor"
                ],
                "high": [
                    "xss", "csrf", "file_upload", "insecure_direct_object_ref",
                    "security_misconfiguration", "broken_authentication"
                ],
                "medium": [
                    "weak_encryption", "info_disclosure", "insecure_cookies",
                    "missing_https", "verbose_errors", "debug_mode"
                ],
                "low": [
                    "verbose_logging", "debug_enabled", "deprecated_libs",
                    "unused_imports", "todo_comments", "print_statements"
                ]
            },
            "architecture_patterns": {
                "good": [
                    "layered", "modular", "event_driven", "microservices",
                    "hexagonal", "clean_architecture", "ddd", "cqs",
                    "event_sourcing", "pipeline"
                ],
                "bad": [
                    "monolithic", "spaghetti", "god_objects", "cyclic_deps",
                    "tight_coupling", "shotgun_surgery", "feature_envy",
                    "data_clumps", "primitive_obsession", "lazy_class"
                ]
            },
            "language_specific": {
                "python": {
                    "good": ["with statement", "context managers", "generators"],
                    "bad": ["bare except", "mutable defaults", "wildcard imports"]
                }
            }
        }
    
    def analyze_with_neural_genes(self, code_content: str) -> Dict:
        """Analisa código usando todos os genes neurais"""
        
        analysis = {
            "dna_id": self.dna_id,
            "timestamp": datetime.now().isoformat(),
            "code_size": len(code_content),
            "line_count": len(code_content.splitlines()),
            "neural_analysis": {},
            "predictions": {},
            "recommendations": [],
            "risk_level": "UNKNOWN",
            "quality_score": 0.0
        }
        
        # Usar cada gene neural para análise
        for gene_type, gene in self.neural_genes.items():
            try:
                # Converter código em features para o gene
                features = self._extract_features_for_gene(gene_type, code_content)
                
                # Fazer predição
                prediction = gene.predict(features)
                
                # Interpretar predição
                interpretation = self._interpret_prediction(gene_type, prediction)
                
                analysis["neural_analysis"][gene_type.name] = {
                    "prediction": prediction.tolist(),
                    "interpretation": interpretation,
                    "confidence": float(gene.accuracy_score),
                    "features_used": features.shape,
                    "gene_architecture": gene.neural_architecture
                }
                
                # Coletar predições importantes
                if gene_type == NeuralGeneType.SECURITY_ASSESSMENT:
                    analysis["risk_level"] = interpretation
                    analysis["predictions"]["security_risk"] = float(prediction[0])
                
                elif gene_type == NeuralGeneType.QUALITY_PREDICTION:
                    analysis["quality_score"] = float(prediction[0])
                    analysis["predictions"]["quality"] = float(prediction[0])
                
                elif gene_type == NeuralGeneType.ANOMALY_DETECTION:
                    analysis["predictions"]["anomaly_score"] = float(prediction[0])
                
                # Gerar recomendações baseadas na análise
                if gene_type == NeuralGeneType.SECURITY_ASSESSMENT:
                    if prediction[0] > 0.8:
                        analysis["recommendations"].append(
                            "🚨 CRITICAL SECURITY RISK DETECTED - Immediate quarantine required"
                        )
                    elif prediction[0] > 0.6:
                        analysis["recommendations"].append(
                            "⚠️ HIGH SECURITY RISK DETECTED - Security review required"
                        )
                
                elif gene_type == NeuralGeneType.QUALITY_PREDICTION:
                    if prediction[0] < 0.4:
                        analysis["recommendations"].append(
                            f"🔧 Low quality detected ({prediction[0]*100:.1f}%) - Refactoring needed"
                        )
                    elif prediction[0] > 0.8:
                        analysis["recommendations"].append(
                            f"🎉 High quality detected ({prediction[0]*100:.1f}%) - Good job!"
                        )
                
                elif gene_type == NeuralGeneType.ANOMALY_DETECTION:
                    if prediction[0] > 0.7:
                        analysis["recommendations"].append(
                            f"🔍 High anomaly score ({prediction[0]:.2f}) - Investigation needed"
                        )
                
                elif gene_type == NeuralGeneType.EVOLUTION_PLANNING:
                    if prediction[0] > 0.6:
                        analysis["recommendations"].append(
                            "🚀 High evolution potential detected - Consider evolution cycle"
                        )
                
                # Aprender com esta análise (simulado)
                if np.random.random() > 0.7:  # 30% chance de aprender
                    mock_labels = np.random.random(gene.output_shape)
                    gene.learn(features, mock_labels)
            
            except Exception as e:
                analysis["neural_analysis"][gene_type.name] = {
                    "error": str(e),
                    "status": "FAILED",
                    "traceback": repr(e)
                }
                print(f"⚠️ Erro no gene {gene_type}: {e}")
        
        # Ordenar recomendações por prioridade
        analysis["recommendations"] = sorted(
            analysis["recommendations"],
            key=lambda x: "🚨" in x or "⚠️" in x,  # Riscos primeiro
            reverse=True
        )
        
        return analysis
    
    def _extract_features_for_gene(self, gene_type: NeuralGeneType, code: str) -> np.ndarray:
        """Extrai features do código para cada tipo de gene"""
        
        code_lower = code.lower()
        lines = code.splitlines()
        num_lines = max(len(lines), 1)
        
        if gene_type == NeuralGeneType.PATTERN_RECOGNITION:
            # Features para reconhecimento de padrões
            features = np.zeros((64, 64, 3))
            
            # Analisar estrutura
            indent_levels = [len(line) - len(line.lstrip()) for line in lines if line.strip()]
            if indent_levels:
                indent_pattern = np.array(indent_levels[:64])
                if len(indent_pattern) < 64:
                    indent_pattern = np.pad(indent_pattern, (0, 64 - len(indent_pattern)))
                features[:len(indent_pattern), 0, 0] = indent_pattern / max(indent_pattern)
            
            # Padrões de código
            pattern_counts = []
            for pattern_list in self.embedded_knowledge["code_patterns"].values():
                for pattern in pattern_list:
                    pattern_counts.append(code_lower.count(pattern.lower()))
            
            pattern_array = np.array(pattern_counts[:64*64])
            if len(pattern_array) < 64*64:
                pattern_array = np.pad(pattern_array, (0, 64*64 - len(pattern_array)))
            pattern_array = pattern_array.reshape(64, 64) / max(pattern_array.max(), 1)
            features[:, :, 1] = pattern_array[:64, :64]
            
            return np.clip(features, 0, 1)
        
        elif gene_type == NeuralGeneType.SECURITY_ASSESSMENT:
            # Features para segurança
            security_indicators = np.zeros((50, 8))
            
            # Contar padrões de risco por nível
            risk_patterns = self.embedded_knowledge["security_patterns"]
            for i, (level, patterns) in enumerate(risk_patterns.items()):
                for j, pattern in enumerate(patterns[:8]):
                    count = code_lower.count(pattern.lower())
                    security_indicators[i % 50, j] = min(count / num_lines * 10, 1.0)
            
            return security_indicators
        
        elif gene_type == NeuralGeneType.QUALITY_PREDICTION:
            # Features para qualidade
            quality_metrics = np.zeros(16)
            
            # Métricas de qualidade
            quality_metrics[0] = min(num_lines / 500, 1.0)  # Tamanho normalizado
            quality_metrics[1] = code.count("def ") / max(num_lines / 10, 1)
            quality_metrics[2] = code.count("class ") / max(num_lines / 20, 1)
            quality_metrics[3] = code.count("# ") / max(num_lines / 5, 1)
            quality_metrics[4] = code.count("import ") / max(num_lines / 10, 1)
            quality_metrics[5] = code.count("from ") / max(num_lines / 10, 1)
            quality_metrics[6] = code.count("try:") / max(num_lines / 50, 1)
            quality_metrics[7] = code.count("except") / max(num_lines / 50, 1)
            quality_metrics[8] = code.count("log") / max(num_lines / 20, 1)
            quality_metrics[9] = code.count("test") / max(num_lines / 20, 1)
            
            # Check for type hints
            type_hint_indicators = ["->", ":", "List[", "Dict[", "Tuple[", "Optional["]
            type_hint_count = sum(code.count(indicator) for indicator in type_hint_indicators)
            quality_metrics[10] = type_hint_count / max(num_lines / 5, 1)
            
            return quality_metrics
        
        elif gene_type == NeuralGeneType.ANOMALY_DETECTION:
            # Features para anomalias
            anomaly_features = np.zeros(32)
            
            # Features incomuns
            anomaly_features[0] = code.count("\t") / max(num_lines, 1)  # Tabs
            anomaly_features[1] = code.count("    ") / max(num_lines, 1)  # 4 espaços
            anomaly_features[2] = code.count("\r") / max(len(code), 1)  # Windows line endings
            anomaly_features[3] = len(code) - len(code.strip()) / max(len(code), 1)  # Espaços extras
            
            # Linhas muito longas
            long_lines = sum(1 for line in lines if len(line) > 100)
            anomaly_features[4] = long_lines / num_lines
            
            # Linhas vazias
            empty_lines = sum(1 for line in lines if not line.strip())
            anomaly_features[5] = empty_lines / num_lines
            
            # Caracteres especiais
            special_chars = sum(code.count(char) for char in "!@#$%^&*()_+-=[]{}|;':\",./<>?`~")
            anomaly_features[6] = special_chars / len(code)
            
            return anomaly_features
        
        elif gene_type == NeuralGeneType.CODE_UNDERSTANDING:
            # Features para compreensão
            understanding_features = np.zeros((100, 16))
            
            # Analisar estrutura do código
            for i, line in enumerate(lines[:100]):
                line_features = np.zeros(16)
                line_lower = line.lower()
                
                # Keywords Python
                python_keywords = ["def ", "class ", "import ", "from ", "if ", "for ", "while ",
                                 "try:", "except", "return", "yield", "async", "await", "with "]
                
                for j, keyword in enumerate(python_keywords[:16]):
                    line_features[j] = 1 if keyword in line_lower else 0
                
                understanding_features[i] = line_features
            
            return understanding_features
        
        elif gene_type == NeuralGeneType.EVOLUTION_PLANNING:
            # Features para evolução
            evolution_features = np.zeros(20)
            
            # Complexidade
            evolution_features[0] = num_lines / 1000
            evolution_features[1] = code.count("def ") + code.count("class ")
            evolution_features[2] = len(set(code.split())) / max(len(code.split()), 1)  # Diversidade léxica
            
            # Potencial de modularização
            function_count = code.count("def ")
            avg_function_length = num_lines / max(function_count, 1)
            evolution_features[3] = 1.0 / max(avg_function_length / 20, 1)
            
            # Reuso de código
            unique_lines = len(set(lines))
            evolution_features[4] = unique_lines / num_lines
            
            return evolution_features
        
        # Fallback para gene desconhecido
        return np.random.random((10, 10))
    
    def _interpret_prediction(self, gene_type: NeuralGeneType, prediction: np.ndarray) -> str:
        """Interpreta a predição do gene neural"""
        
        if gene_type == NeuralGeneType.SECURITY_ASSESSMENT:
            risk_level = prediction[0] if len(prediction) > 0 else 0.5
            if risk_level > 0.8:
                return "CRITICAL_RISK"
            elif risk_level > 0.6:
                return "HIGH_RISK"
            elif risk_level > 0.4:
                return "MEDIUM_RISK"
            elif risk_level > 0.2:
                return "LOW_RISK"
            else:
                return "VERY_LOW_RISK"
        
        elif gene_type == NeuralGeneType.QUALITY_PREDICTION:
            quality_score = prediction[0] * 100 if len(prediction) > 0 else 50
            if quality_score > 90:
                return f"EXCELLENT_{quality_score:.0f}"
            elif quality_score > 75:
                return f"GOOD_{quality_score:.0f}"
            elif quality_score > 60:
                return f"FAIR_{quality_score:.0f}"
            elif quality_score > 40:
                return f"POOR_{quality_score:.0f}"
            else:
                return f"VERY_POOR_{quality_score:.0f}"
        
        elif gene_type == NeuralGeneType.ANOMALY_DETECTION:
            anomaly_score = prediction[0] if len(prediction) > 0 else 0.5
            if anomaly_score > 0.8:
                return f"HIGH_ANOMALY_{anomaly_score:.2f}"
            elif anomaly_score > 0.6:
                return f"MEDIUM_ANOMALY_{anomaly_score:.2f}"
            elif anomaly_score > 0.4:
                return f"LOW_ANOMALY_{anomaly_score:.2f}"
            else:
                return f"NO_ANOMALY_{anomaly_score:.2f}"
        
        elif gene_type == NeuralGeneType.EVOLUTION_PLANNING:
            evolution_potential = prediction[0] if len(prediction) > 0 else 0.5
            if evolution_potential > 0.7:
                return f"HIGH_EVOLUTION_{evolution_potential:.2f}"
            elif evolution_potential > 0.5:
                return f"MEDIUM_EVOLUTION_{evolution_potential:.2f}"
            else:
                return f"LOW_EVOLUTION_{evolution_potential:.2f}"
        
        elif gene_type == NeuralGeneType.PATTERN_RECOGNITION:
            pattern_strength = np.mean(prediction) if len(prediction) > 0 else 0.5
            if pattern_strength > 0.7:
                return f"STRONG_PATTERNS_{pattern_strength:.2f}"
            elif pattern_strength > 0.4:
                return f"WEAK_PATTERNS_{pattern_strength:.2f}"
            else:
                return f"NO_CLEAR_PATTERNS_{pattern_strength:.2f}"
        
        else:
            return f"PREDICTION_{prediction.tolist()}"
    
    def mutate(self, mutation_rate: float = 0.01):
        """Realiza mutação no DNA"""
        self.mutation_count += 1
        
        for gene in self.neural_genes.values():
            if np.random.random() < mutation_rate:
                # Mutação no learning rate
                mutation_factor = np.random.uniform(0.9, 1.1)
                gene.learning_rate *= mutation_factor
                gene.learning_rate = np.clip(gene.learning_rate, 0.0001, 0.1)
                
                # Pequena mutação na accuracy
                accuracy_mutation = np.random.uniform(-0.05, 0.05)
                gene.accuracy_score = np.clip(gene.accuracy_score + accuracy_mutation, 0.1, 0.99)
        
        self.evolution_history.append({
            "timestamp": datetime.now().isoformat(),
            "mutation_count": self.mutation_count,
            "mutation_rate": mutation_rate
        })
        
        print(f"🧬 DNA mutado. Total de mutações: {self.mutation_count}")
    
    def save(self, filepath: str):
        """Salva DNA em arquivo"""
        dna_data = {
            "dna_id": self.dna_id,
            "creation_date": self.creation_date,
            "neural_genes": {k.name: v.to_dict() for k, v in self.neural_genes.items()},
            "neural_architecture": self.neural_architecture,
            "embedded_knowledge": self.embedded_knowledge,
            "mutation_count": self.mutation_count,
            "evolution_history": self.evolution_history
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(dna_data, f, indent=2, ensure_ascii=False)
        
        print(f"💾 DNA salvo em: {filepath}")
    
    @classmethod
    def load(cls, filepath: str) -> 'SynthiaNeuralDNA':
        """Carrega DNA de arquivo"""
        with open(filepath, 'r', encoding='utf-8') as f:
            dna_data = json.load(f)
        
        dna = cls(dna_data["dna_id"])
        dna.creation_date = dna_data["creation_date"]
        dna.mutation_count = dna_data.get("mutation_count", 0)
        dna.evolution_history = dna_data.get("evolution_history", [])
        
        # Recriar genes
        for gene_name, gene_data in dna_data["neural_genes"].items():
            gene_type = NeuralGeneType[gene_name]
            dna.neural_genes[gene_type] = NeuralGene.from_dict(gene_data)
        
        return dna
    
    def get_stats(self) -> Dict:
        """Retorna estatísticas do DNA"""
        return {
            "dna_id": self.dna_id,
            "gene_count": len(self.neural_genes),
            "total_accuracy": np.mean([g.accuracy_score for g in self.neural_genes.values()]),
            "mutation_count": self.mutation_count,
            "creation_date": self.creation_date,
            "last_mutation": self.evolution_history[-1]["timestamp"] if self.evolution_history else None,
            "gene_stats": {
                gene_type.name: {
                    "accuracy": gene.accuracy_score,
                    "architecture": gene.neural_architecture,
                    "last_trained": gene.last_trained
                }
                for gene_type, gene in self.neural_genes.items()
            }
        }