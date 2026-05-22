#!/usr/bin/env python3
"""
🦙 INTEGRAÇÃO SYNTHIA COM OLLAMA
Usa modelos de IA local para análises avançadas
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional

import requests


class OllamaSynthia:
    """Integração Synthia com Ollama para IA local."""

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "llama3.2:3b",
        timeout: int = 30,
    ) -> None:
        """
        Inicializa a integração com Ollama.

        Args:
            base_url: URL da API do Ollama.
            model: Modelo a ser usado (ex.: ``llama3.2:3b``, ``mistral``, ``codellama``).
            timeout: Tempo máximo, em segundos, para cada requisição HTTP.
        """
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_url = f"{self.base_url}/api"
        self.timeout = timeout

        # Verifica a conexão antes de prosseguir.
        self._check_connection()

        # Cache simples de prompts → respostas (evita chamadas duplicadas).
        self._response_cache: Dict[str, Any] = {}

        print(f"🦙 Ollama conectado: {self.model}")
        print(f"   URL: {self.base_url}")

    # ------------------------------------------------------------------ #
    # Conexão / comunicação com a API
    # ------------------------------------------------------------------ #
    def _check_connection(self) -> bool:
        """Verifica se o servidor Ollama está ativo e lista os modelos disponíveis."""
        try:
            resp = requests.get(f"{self.base_url}/api/tags", timeout=self.timeout)
            if resp.status_code != 200:
                raise ConnectionError(
                    f"Ollama retornou código {resp.status_code}"
                )
            print("✅ Ollama conectado com sucesso!")

            models = resp.json().get("models", [])
            print(f"📦 Modelos disponíveis: {len(models)}")
            for m in models[:3]:
                print(f"   • {m.get('name')} ({m.get('size', 'N/A')})")
            return True
        except requests.exceptions.ConnectionError:
            print("❌ Ollama não está rodando!")
            print("💡 Execute: ollama serve (em outro terminal)")
            print("💡 Ou instale: winget install Ollama.Ollama")
            raise

    def _post_prompt(self, prompt: str) -> Dict[str, Any]:
        """
        Envia o *prompt* ao modelo configurado e devolve o JSON decodificado.

        O Ollama responde com um stream de objetos JSON; aqui capturamos o
        último ``message`` que contém a resposta completa.
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,  # desativado para simplificar o parsing
        }

        try:
            resp = requests.post(
                f"{self.api_url}/generate",
                json=payload,
                timeout=self.timeout,
            )
            resp.raise_for_status()
        except requests.exceptions.RequestException as exc:
            raise RuntimeError(f"Falha ao comunicar com Ollama: {exc}") from exc

        try:
            result = resp.json()
            # O Ollama devolve um campo ``response`` contendo o texto bruto.
            raw = result.get("response", "")
            # Tenta converter o texto retornado em JSON.
            return json.loads(raw)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Resposta da IA não é JSON válido. Texto bruto: {raw}"
            ) from exc

    # ------------------------------------------------------------------ #
    # Prompt templates
    # ------------------------------------------------------------------ #
    _PROMPT_TEMPLATES: Dict[str, str] = {
        "security": """Analise este código Python e identifique TODOS os riscos de segurança:

{code}

Responda APENAS com um JSON válido no seguinte formato:
{{
  "security_risks": [
    {{
      "risk": "nome_do_risco",
      "location": "linha_x",
      "severity": "ALTA/MEDIA/BAIXA",
      "description": "descrição detalhada",
      "fix_suggestion": "como corrigir"
    }}
  ],
  "overall_security_score": 0-100,
  "summary": "resumo em uma linha"
}}""",
        "quality": """Analise a qualidade deste código Python:

{code}

Responda APENAS com um JSON válido:
{{
  "quality_metrics": {{
    "readability": 0-10,
    "maintainability": 0-10,
    "performance": 0-10,
    "documentation": 0-10
  }},
  "issues_found": [
    {{
      "issue": "descrição_do_problema",
      "suggestion": "sugestão_de_melhoria"
    }}
  ],
  "good_practices": ["lista de boas práticas encontradas"],
  "overall_quality_score": 0-100
}}""",
        "refactoring": """Sugira melhorias de refatoração para este código Python:

{code}

Responda APENAS com JSON:
{{
  "refactoring_suggestions": [
    {{
      "section": "trecho_do_codigo",
      "current_issue": "problema_atual",
      "suggestion": "sugestão_de_refatoração",
      "benefit": "benefício_esperado",
      "effort": "BAIXO/MEDIO/ALTO"
    }}
  ],
  "potential_gains": {{
    "readability_improvement": "X%",
    "performance_gain": "X%",
    "maintainability_gain": "X%"
  }},
  "priority_order": ["lista ordenada por prioridade"]
}}""",
        "security_and_quality": """Analise COMPLETAMENTE este código Python:
1. Identifique riscos de segurança.
2. Avalie a qualidade do código.

Código:
{code}

Responda APENAS com um JSON contendo **ambos** os blocos acima, no seguinte formato:
{{
  "security": {{
    "security_risks": [
      {{
        "risk": "nome_do_risco",
        "location": "linha_x",
        "severity": "ALTA/MEDIA/BAIXA",
        "description": "descrição detalhada",
        "fix_suggestion": "como corrigir"
      }}
    ],
    "overall_security_score": 0-100,
    "summary": "resumo em uma linha"
  }},
  "quality": {{
    "quality_metrics": {{
      "readability": 0-10,
      "maintainability": 0-10,
      "performance": 0-10,
      "documentation": 0-10
    }},
    "issues_found": [
      {{
        "issue": "descrição_do_problema",
        "suggestion": "sugestão_de_melhoria"
      }}
    ],
    "good_practices": ["lista de boas práticas encontradas"],
    "overall_quality_score": 0-100
  }}
}}""",
        "explanation": """Explique detalhadamente o que o seguinte código Python faz, linha a linha,
e indique possíveis pontos de melhoria.

Código:
{code}

Responda APENAS com um JSON no formato:
{{
  "explanation": "texto explicativo",
  "improvement_suggestions": ["lista de sugestões"]
}}""",
    }

    # ------------------------------------------------------------------ #
    # API pública
    # ------------------------------------------------------------------ #
    def analyze_code_with_ai(
        self,
        code: str,
        analysis_type: str = "security_and_quality",
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """
        Analisa o código usando IA local via Ollama.

        Args:
            code: Código fonte a ser analisado.
            analysis_type: Tipo de análise (``security``, ``quality``,
                ``refactoring``, ``explanation`` ou ``security_and_quality``).
            use_cache: Quando ``True`` reutiliza respostas já geradas para o
                mesmo prompt (útil em loops de desenvolvimento).

        Returns:
            Dicionário Python contendo o JSON retornado pelo modelo.
        """
        if analysis_type not in self._PROMPT_TEMPLATES:
            raise ValueError(
                f"Tipo de análise desconhecido: {analysis_type}. "
                f"Opções: {list(self._PROMPT_TEMPLATES.keys())}"
            )

        # Monta o prompt substituindo o placeholder {code}
        prompt = self._PROMPT_TEMPLATES[analysis_type].format(code=code.strip())

        # Cache simples baseado no hash do prompt
        cache_key = f"{analysis_type}:{hash(prompt)}"
        if use_cache and cache_key in self._response_cache:
            return self._response_cache[cache_key]

        # Envia ao Ollama e obtém o JSON estruturado
        result = self._post_prompt(prompt)

        # Armazena no cache (se habilitado)
        if use_cache:
            self._response_cache[cache_key] = result

        return result

    # ------------------------------------------------------------------ #
    # Utilitários auxiliares (não obrigatórios, mas úteis)
    # ------------------------------------------------------------------ #
    def clear_cache(self) -> None:
        """Limpa todo o cache interno."""
        self._response_cache.clear()
        print("🗑️ Cache de respostas limpo.")

    def get_available_models(self) -> list:
        """Retorna a lista de modelos disponíveis no servidor Ollama."""
        try:
            resp = requests.get(f"{self.base_url}/api/tags", timeout=self.timeout)
            resp.raise_for_status()
            return resp.json().get("models", [])
        except Exception:
            return []
