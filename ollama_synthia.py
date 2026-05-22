#!/usr/bin/env python3
"""
🦙 SYNTHIA + OLLAMA - IA Local Real
Usa seus modelos do Ollama para análise de código.
"""

import json
import time
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests


class OllamaCoder:
    """Cliente leve para comunicação com o servidor Ollama."""

    def __init__(self, model: str = "llama3:latest"):
        """
        Inicializa a conexão com o Ollama.

        Args:
            model: Nome do modelo a ser usado. Caso não exista, será
                   substituído pelo primeiro modelo disponível.
        """
        self.base_url: str = "http://localhost:11434"
        self.model: str = model
        self.api_url: str = f"{self.base_url}/api"

        # Verifica se o servidor está ativo e ajusta o modelo, se necessário.
        self._check_ollama()

        print(f"🦙 Ollama conectado: {self.model}")

    # ------------------------------------------------------------------
    # Verificação de disponibilidade
    # ------------------------------------------------------------------
    def _check_ollama(self) -> bool:
        """Confirma que o Ollama está rodando e que o modelo solicitado existe."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code != 200:
                raise ConnectionError(
                    f"Ollama retornou código {response.status_code}"
                )

            models = response.json().get("models", [])
            print(f"✅ Ollama OK! Modelos disponíveis: {len(models)}")

            model_names = [m["name"] for m in models]
            if self.model not in model_names:
                print(f"⚠️  Modelo '{self.model}' não encontrado!")
                print(
                    f"   Modelos disponíveis (primeiros 3): {', '.join(model_names[:3])}..."
                )
                # Usa o primeiro modelo da lista como fallback.
                self.model = model_names[0] if model_names else ""
                print(f"   Usando modelo fallback: {self.model}")

            return True
        except requests.exceptions.ConnectionError as exc:
            print("❌ Ollama não está rodando!")
            print("💡 Execute em outro terminal: ollama serve")
            raise ConnectionError("Ollama não está disponível") from exc

    # ------------------------------------------------------------------
    # Chamadas simples ao modelo
    # ------------------------------------------------------------------
    def ask_simple(self, prompt: str, max_tokens: int = 500) -> str:
        """
        Envia um *prompt* ao modelo e devolve a resposta bruta.

        Args:
            prompt: Texto a ser enviado ao modelo.
            max_tokens: Limite máximo de tokens na resposta.

        Returns:
            Resposta textual (já ``strip``‑ada) ou mensagem de erro.
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": max_tokens,
            },
        }

        try:
            resp = requests.post(
                f"{self.api_url}/generate",
                json=payload,
                timeout=60,
            )
            resp.raise_for_status()
            result = resp.json()
            return result.get("response", "").strip()
        except Exception as exc:
            return f"Erro na requisição: {str(exc)}"

    # ------------------------------------------------------------------
    # Análise rápida de código
    # ------------------------------------------------------------------
    def analyze_code_quick(self, code: str) -> Dict[str, Any]:
        """
        Analisa um trecho de código Python usando o modelo Ollama.

        O prompt solicita que a resposta seja **JSON válido** contendo
        informações de segurança, qualidade e sugestões.

        Args:
            code: Código Python a ser analisado.

        Returns:
            Dicionário com o JSON retornado pelo modelo. Caso a resposta
            não seja JSON válido, o dicionário conterá a chave ``raw`` com
            a resposta textual.
        """
        # ------------------------------------------------------------------
        # Monta o prompt (em português, como solicitado)
        # ------------------------------------------------------------------
        prompt = f"""Analise este código Python e responda em **JSON** válido (PORTUGUÊS):

```python
{code}
```

O JSON deve ter a seguinte estrutura:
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

        # ------------------------------------------------------------------
        # Envia ao Ollama
        # ------------------------------------------------------------------
        raw_response = self.ask_simple(prompt, max_tokens=800)

        # ------------------------------------------------------------------
        # Tenta decodificar como JSON
        # ------------------------------------------------------------------
        try:
            parsed = json.loads(raw_response)
            return parsed
        except json.JSONDecodeError:
            # Caso a IA devolva texto livre, devolvemos o raw para inspeção.
            return {"raw": raw_response}

    # ------------------------------------------------------------------
    # Utilitários auxiliares (opcional)
    # ------------------------------------------------------------------
    def clear_cache(self) -> None:
        """Placeholder para compatibilidade com wrappers que implementam cache."""
        if hasattr(self, "_cache"):
            self._cache.clear()
            print("🗑️ Cache da Ollama limpo.")

    def get_models(self) -> List[Dict[str, Any]]:
        """Retorna a lista de modelos disponíveis no servidor Ollama."""
        try:
            resp = requests.get(f"{self.base_url}/api/tags", timeout=5)
            resp.raise_for_status()
            return resp.json().get("models", [])
        except Exception:
            return []