"""Base agent class for all specialized agents."""
from abc import ABC, abstractmethod
from typing import Dict, Any
import json
import requests
from datetime import datetime
from config import Config

class BaseAgent(ABC):
    """Abstract base class for all agents."""
    
    def __init__(self, name: str):
        """Initialize the agent.
        
        Args:
            name: Agent name for logging and identification
        """
        self.name = name
        self.activity_log = []
    
    @abstractmethod
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input and return structured output.
        
        Args:
            input_data: Input data dictionary
            
        Returns:
            Structured output dictionary
        """
        pass
    
    def call_llm(self, system_prompt: str, user_message: str) -> str:
        """Call the LLM with given prompts using OpenRouter API.
        
        Args:
            system_prompt: System instruction
            user_message: User message/content
            
        Returns:
            LLM response text
        """
        try:
            # Prepare request to OpenRouter API
            headers = {
                "Authorization": f"Bearer {Config.OPENROUTER_API_KEY}",
                "Content-Type": "application/json",
            }
            
            payload = {
                "model": Config.OPENROUTER_MODEL,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                "max_tokens": Config.MAX_TOKENS,
                "temperature": Config.TEMPERATURE,
            }
            
            # Make request
            response = requests.post(
                f"{Config.OPENROUTER_BASE_URL}/chat/completions",
                headers=headers,
                json=payload,
                timeout=60
            )
            
            # Check response
            response.raise_for_status()
            result = response.json()
            
            return result["choices"][0]["message"]["content"]
            
        except requests.exceptions.RequestException as e:
            self.log_activity(f"LLM API call failed: {str(e)}", "error")
            raise
        except Exception as e:
            self.log_activity(f"LLM call failed: {str(e)}", "error")
            raise
    
    def validate_output(self, output: Dict[str, Any]) -> bool:
        """Validate the agent output structure.
        
        Args:
            output: Output dictionary to validate
            
        Returns:
            True if valid, False otherwise
        """
        required_fields = ["agent", "timestamp", "status"]
        return all(field in output for field in required_fields)
    
    def log_activity(self, message: str, level: str = "info"):
        """Log agent activity.
        
        Args:
            message: Log message
            level: Log level (info, warning, error)
        """
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "agent": self.name,
            "level": level,
            "message": message
        }
        self.activity_log.append(log_entry)
        print(f"[{self.name}] {level.upper()}: {message}")
    
    def create_output(self, status: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create standardized output structure.
        
        Args:
            status: Status (success, error, warning)
            data: Agent-specific data
            
        Returns:
            Standardized output dictionary
        """
        return {
            "agent": self.name,
            "timestamp": datetime.now().isoformat(),
            "status": status,
            "data": data
        }
