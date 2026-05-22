"""
🦙 OLLAMA CODER - Comunicação básica com Ollama API
Classe simples e reutilizável para todos os projetos
"""

import requests
import json
import time
from typing import Dict, List, Any, Optional
import re


class OllamaCoder:
    """Classe simples para comunicação com Ollama API"""
    
    def __init__(self, 
                 model: str = "llama3:latest",
                 base_url: str = "http://localhost:11434",
                 timeout: int = 30):
        """
        Inicializa conexão com Ollama
        
        Args:
            model: Modelo a usar (ex: "llama3:latest", "phi3:14b")
            base_url: URL da API do Ollama
            timeout: Timeout em segundos para requisições
        """
        self.base_url = base_url.rstrip('/')
        self.model = model
        self.timeout = timeout
        self.api_url = f"{self.base_url}/api"
        
        # Cache de modelos disponíveis
        self.available_models = []
        
        # Verificar conexão
        self._verify_connection()
    
    def _verify_connection(self) -> bool:
        """Verifica se Ollama está disponível"""
        try:
            response = requests.get(
                f"{self.api_url}/tags",
                timeout=5
            )
            
            if response.status_code == 200:
                data = response.json()
                self.available_models = [
                    model["name"] for model in data.get("models", [])
                ]
                
                # Verificar se modelo solicitado existe
                if self.model not in self.available_models:
                    print(f"⚠️  Modelo '{self.model}' não encontrado.")
                    print(f"   Modelos disponíveis: {', '.join(self.available_models[:3])}")
                    
                    # Usar primeiro disponível
                    if self.available_models:
                        self.model = self.available_models[0]
                        print(f"   Usando: {self.model}")
                
                print(f"✅ Ollama conectado. Modelo: {self.model}")
                return True
            
            raise ConnectionError(f"Status code: {response.status_code}")
            
        except requests.exceptions.ConnectionError:
            raise ConnectionError(
                "Ollama não está rodando!\n"
                "Execute: ollama serve (em outro terminal)\n"
                "Aguarde 5-10 segundos antes de tentar novamente."
            )
    
    def generate(self, 
                prompt: str, 
                system: Optional[str] = None,
                max_tokens: int = 500,
                temperature: float = 0.3,
                json_mode: bool = False) -> Dict[str, Any]:
        """
        Gera resposta do modelo
        
        Args:
            prompt: Prompt para o modelo
            system: Mensagem de sistema (opcional)
            max_tokens: Tokens máximos a gerar
            temperature: Criatividade (0-1)
            json_mode: Forçar resposta em JSON
        
        Returns:
            Dict com resposta completa
        """
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        if system:
            payload["system"] = system
        
        if json_mode:
            payload["format"] = "json"
            payload["options"]["temperature"] = 0.1  # Mais determinístico para JSON
        
        try:
            response = requests.post(
                f"{self.api_url}/generate",
                json=payload,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            return {
                "error": f"Erro na requisição: {str(e)}",
                "response": "",
                "status": "ERROR"
            }
    
    def chat(self, 
             messages: List[Dict[str, str]],
             max_tokens: int = 500,
             temperature: float = 0.3) -> Dict[str, Any]:
        """
        Chat com histórico de mensagens
        
        Args:
            messages: Lista de mensagens no formato:
                [{"role": "user", "content": "Olá"}]
            max_tokens: Tokens máximos
            temperature: Criatividade
        
        Returns:
            Dict com resposta
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        try:
            response = requests.post(
                f"{self.api_url}/chat",
                json=payload,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.RequestException as e:
            return {
                "error": str(e),
                "message": {"content": ""},
                "status": "ERROR"
            }
    
    def simple_ask(self, 
                  prompt: str, 
                  max_tokens: int = 500) -> str:
        """
        Pergunta simples - retorna apenas o texto
        
        Args:
            prompt: Pergunta para o modelo
            max_tokens: Tokens máximos
        
        Returns:
            Resposta como string
        """
        result = self.generate(prompt, max_tokens=max_tokens)
        return result.get("response", "").strip()
    
    def ask_json(self, 
                prompt: str,
                json_schema: Optional[Dict] = None,
                max_tokens: int = 300) -> Dict:
        """
        Pergunta que retorna JSON estruturado
        
        Args:
            prompt: Prompt para o modelo
            json_schema: Esquema JSON esperado (opcional)
            max_tokens: Tokens máximos
        
        Returns:
            Dict com resposta parseada
        """
        # Adiciona instrução para formato JSON
        if json_schema:
            schema_str = json.dumps(json_schema, indent=2)
            full_prompt = f"""{prompt}

Responda APENAS com um JSON válido seguindo este esquema:
```json
{schema_str}
```"""
        else:
            full_prompt = f"{prompt}\n\nResponda APENAS com um JSON válido."
        
        result = self.generate(
            full_prompt,
            max_tokens=max_tokens,
            json_mode=True
        )
        
        response_text = result.get("response", "").strip()
        
        # Tentar extrair JSON
        try:
            # Encontrar JSON na resposta
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return {"raw_response": response_text, "error": "JSON não encontrado"}
                
        except json.JSONDecodeError:
            return {"raw_response": response_text, "error": "JSON inválido"}
    
    def list_models(self) -> List[str]:
        """Lista modelos disponíveis"""
        return self.available_models.copy()
    
    def model_info(self, model_name: Optional[str] = None) -> Dict:
        """Obtém informações de um modelo"""
        model = model_name or self.model
        
        try:
            response = requests.get(
                f"{self.api_url}/show",
                json={"name": model},
                timeout=5
            )
            
            if response.status_code == 200:
                return response.json()
            return {"error": f"Status {response.status_code}"}
            
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}
    
    def pull_model(self, model_name: str) -> Dict:
        """Baixa um modelo"""
        try:
            response = requests.post(
                f"{self.api_url}/pull",
                json={"name": model_name},
                timeout=300  # 5 minutos para download
            )
            
            return {"status": "started", "model": model_name}
            
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}


# ========== FUNÇÕES UTILITÁRIAS ==========

def create_ollama_client(model: str = "llama3:latest") -> Optional[OllamaCoder]:
    """Cria cliente Ollama com tratamento de erro"""
    try:
        return OllamaCoder(model)
    except ConnectionError as e:
        print(f"❌ {e}")
        return None

def test_ollama_connection() -> bool:
    """Testa conexão básica com Ollama"""
    try:
        response = requests.get("http://localhost:11434", timeout=3)
        return response.status_code == 200
    except:
        return False


if __name__ == "__main__":
    # Teste básico
    if test_ollama_connection():
        print("✅ Ollama está rodando!")
        
        client = OllamaCoder("llama3:latest")
        print(f"📦 Modelo: {client.model}")
        print(f"📋 Modelos disponíveis: {len(client.available_models)}")
        
        # Teste simples
        response = client.simple_ask("Diga 'Olá Synthia!' em português")
        print(f"🧪 Teste: {response}")
    else:
        print("❌ Ollama não está rodando")
        print("💡 Execute: ollama serve")