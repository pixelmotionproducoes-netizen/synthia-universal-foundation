#!/usr/bin/env python3
"""
🦙 SYNTHIA OLLAMA - Integração Synthia DNA AI com Ollama
Combina análise neural do Synthia com IA local do Ollama.
"""

import sys
import time
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

# ----------------------------------------------------------------------
# Ajusta o PYTHONPATH para que o módulo ``foundation`` possa ser importado
# ----------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]  # c:\Projetos\synthia_universal_foundation
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# ----------------------------------------------------------------------
# Importa o wrapper de Ollama (deve existir em ``integrations/ollama/ollama_coder.py``)
# ----------------------------------------------------------------------
try:
    from integrations.ollama.ollama_coder import OllamaCoder
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "Não foi possível importar OllamaCoder. Verifique se o módulo "
        "'integrations/ollama/ollama_coder.py' está presente."
    ) from exc


class SynthiaOllamaAnalyzer:
    """
    Analisador híbrido que combina a análise neural do Synthia DNA AI
    com a geração de respostas da IA local Ollama.
    """

    def __init__(
        self,
        ollama_model: str = "llama3:latest",
        use_synthia: bool = True,
    ) -> None:
        """
        Inicializa o analisador híbrido.

        Args:
            ollama_model: Nome do modelo Ollama a ser usado.
            use_synthia: Se ``True``, tenta carregar o módulo
                ``foundation.neural_dna.SynthiaNeuralDNA``.
        """
        # Instância do wrapper Ollama
        self.ollama = OllamaCoder(ollama_model)

        # Instância opcional do Synthia DNA
        self.synthia: Optional[Any] = None
        if use_synthia:
            try:
                from foundation.neural_dna import SynthiaNeuralDNA

                self.synthia = SynthiaNeuralDNA("SYNTHIA_OLLAMA_v1.0")
                print(f"🧬 Synthia DNA + 🦙 {ollama_model}: PRONTO!")
            except Exception as exc:  # pragma: no cover
                print(
                    "⚠️  Synthia DNA não encontrado ou falhou ao iniciar. "
                    "Continuando apenas com Ollama."
                )
                self.synthia = None

    # ------------------------------------------------------------------
    # API pública
    # ------------------------------------------------------------------
    def analyze_code(self, code: str) -> Dict[str, Any]:
        """
        Executa a análise híbrida de um trecho de código Python.

        Args:
            code: Código fonte a ser analisado.

        Returns:
            Dicionário contendo:
                - metadados (timestamp, tamanho do código);
                - resultados da análise Synthia (se disponível);
                - resultados da análise Ollama;
                - insights combinados;
                - recomendações priorizadas.
        """
        results: Dict[str, Any] = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "code_size": len(code),
            "synthia_analysis": {},
            "ollama_analysis": {},
            "combined_insights": [],
            "recommendations": [],
            "prioritized_recommendations": [],
        }

        # --------------------------------------------------------------
        # 1️⃣ Análise Synthia DNA (opcional)
        # --------------------------------------------------------------
        if self.synthia:
            try:
                dna_result = self.synthia.analyze_with_neural_genes(code)

                results["synthia_analysis"] = {
                    "risk_level": dna_result.get("risk_level", "UNKNOWN"),
                    "quality_score": dna_result.get("quality_score", 0),
                    "genes_activated": len(dna_result.get("neural_analysis", {})),
                    "synthia_recommendations": dna_result.get("recommendations", [])[:3],
                }

                # Converte recomendações do Synthia para o formato interno
                for rec in dna_result.get("recommendations", [])[:2]:
                    results["recommendations"].append(
                        {
                            "source": "🧬 Synthia DNA",
                            "priority": "HIGH" if "🚨" in rec else "MEDIUM",
                            "suggestion": rec.replace("🚨", "")
                            .replace("⚠️", "")
                            .strip(),
                        }
                    )
            except Exception as exc:  # pragma: no cover
                results["synthia_analysis"]["error"] = str(exc)

        # --------------------------------------------------------------
        # 2️⃣ Análise Ollama (sempre executada)
        # --------------------------------------------------------------
        try:
            ollama_result = self._ollama_code_analysis(code)
            results["ollama_analysis"] = ollama_result
        except Exception as exc:  # pragma: no cover
            results["ollama_analysis"]["error"] = str(exc)

        # --------------------------------------------------------------
        # 3️⃣ Insights combinados
        # --------------------------------------------------------------
        results["combined_insights"] = self._combine_insights(
            results["synthia_analysis"], results["ollama_analysis"]
        )

        # --------------------------------------------------------------
        # 4️⃣ Recomendações priorizadas (mescla ambas as fontes)
        # --------------------------------------------------------------
        results["prioritized_recommendations"] = self._prioritize_recommendations(
            results["recommendations"], results["ollama_analysis"]
        )

        return results

    # ------------------------------------------------------------------
    # Métodos auxiliares privados
    # ------------------------------------------------------------------
    def _ollama_code_analysis(self, code: str) -> Dict[str, Any]:
        """
        Envia o código ao modelo Ollama e devolve o JSON analisado.

        O prompt abaixo solicita que o modelo retorne **apenas** JSON válido.
        """
        prompt = f"""Analise este código Python profissionalmente:

```python
{code}
```

Responda APENAS com um JSON válido contendo:
{{
  "issues": [
    {{
      "line": "número ou intervalo",
      "type": "security|quality|style",
      "description": "texto explicativo",
      "suggestion": "como melhorar"
    }}
  ],
  "summary": "texto resumido da análise"
}}"""
        # Usa o wrapper OllamaCoder (espera‑se que ele tenha um método ``generate``)
        raw_response = self.ollama.generate(prompt)

        # O wrapper pode devolver já um dict ou uma string JSON.
        if isinstance(raw_response, dict):
            return raw_response
        try:
            return json.loads(raw_response)
        except json.JSONDecodeError as exc:  # pragma: no cover
            raise ValueError(
                f"Resposta da Ollama não é JSON válido. Texto bruto: {raw_response}"
            ) from exc

    def _combine_insights(
        self, syn_analysis: Dict[str, Any], ollama_analysis: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Cria uma lista de insights combinando resultados Synthia e Ollama.

        Estratégia simples:
            • Se ambos apontarem para o mesmo problema (mesma linha), mescla as descrições.
            • Caso contrário, inclui cada insight separadamente.
        """
        combined: List[Dict[str, Any]] = []

        # Normaliza issues de Ollama (pode estar em ``issues`` ou ``issues_found``)
        ollama_issues = ollama_analysis.get("issues") or ollama_analysis.get(
            "issues_found", []
        )

        # Primeiro, adiciona os insights da Synthia (se houver)
        for key in ("risk_level", "quality_score", "genes_activated"):
            if key in syn_analysis:
                combined.append(
                    {"source": "Synthia DNA", "type": key, "value": syn_analysis[key]}
                )

        # Depois, mescla/adição das issues da Ollama
        for issue in ollama_issues:
            combined.append({"source": "Ollama", **issue})

        return combined

    def _prioritize_recommendations(
        self,
        synth_recs: List[Dict[str, Any]],
        ollama_analysis: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Ordena recomendações por prioridade.

        - Recomendações da Synthia marcadas como ``HIGH`` ficam no topo.
        - Issues da Ollama recebem prioridade baseada em ``type``:
            * ``security`` → HIGH
            * ``quality``  → MEDIUM
            * ``style``    → LOW
        """
        priority_map = {"HIGH": 0, "MEDIUM": 1, "LOW": 2}
        # Converte issues da Ollama para o mesmo formato usado nas recomendações
        ollama_recs = []
        for issue in ollama_analysis.get("issues", []):
            p = "HIGH" if issue.get("type") == "security" else "MEDIUM"
            ollama_recs.append(
                {
                    "source": "Ollama",
                    "priority": p,
                    "suggestion": issue.get("suggestion", ""),
                }
            )

        all_recs = synth_recs + ollama_recs
        # Ordena usando a ordem de prioridade definida acima
        all_recs.sort(key=lambda x: priority_map.get(x.get("priority", "MEDIUM"), 1))
        return all_recs

    # ------------------------------------------------------------------
    # Utilitários públicos (não essenciais, mas convenientes)
    # ------------------------------------------------------------------
    def clear_cache(self) -> None:
        """Limpa o cache interno do wrapper Ollama, se existir."""
        if hasattr(self.ollama, "clear_cache"):
            self.ollama.clear_cache()
            print("🗑️ Cache da Ollama limpo.")

    def get_available_models(self) -> List[Dict[str, Any]]:
        """Retorna a lista de modelos disponíveis no servidor Ollama."""
        try:
            return self.ollama.get_models()
        except Exception:  # pragma: no cover
            return []
