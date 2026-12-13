import os
import time
import httpx
from backend.providers.base import BaseLLMProvider


class OllamaProvider(BaseLLMProvider):
    
    def __init__(self):
        self.base_url = os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434"
        )
        
        self.model = os.getenv(
            "OLLAMA_MODEL",
            "llama3.2:1b"
        )
        
        self.timeout = float(
            os.getenv(
                "OLLAMA_TIMEOUT_SECONDS",
                "120"
            )
        )
    
    async def generate(self, prompt:str) ->dict:
        
        url = f"{self.base_url}/api/chat"
        
        payload = {
            "model": self.model,
            "messages": [{"role":"user", "content": prompt}],
            "stream": False,
        }
         
        start_time = time.perf_counter()
        
        try: 
            async with httpx.AsyncClient(timeout = self.timeout) as client: 
                response = await client.post(url, json=payload)
                response.raise_for_status()
                result = response.json()
                print("RAW OLLAMA RESPONSE:", result)
        
        except httpx.TimeoutException as exc:
            raise RuntimeError("Ollama request timed out") from exc
        
        except httpx.ConnectError as exc: 
            raise RuntimeError(
                "Cannot connect to Ollama"
                "Please check whether Ollama is running or not."
            ) from exc
            
        except httpx.HTTPStatusError as exc:
            raise RuntimeError(
                f"Ollama returned HTTP {exc.response.status_code}."
            ) from exc
            
        latency_ms = (
            time.perf_counter() - start_time
        ) * 1000
        
        return {
            "model": result.get("model", self.model),
            "response": result.get('message', {}).get('content', ""),
            'latency_ms': round(latency_ms),
            "prompt_tokens": result.get("prompt_eval_count", 0), 
            "completion_tokens": result.get("eval_count", 0),
        }
        
        
                

