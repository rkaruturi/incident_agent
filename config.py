"""Configuration management for the DevOps Incident Analysis System."""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Global configuration settings."""
    
    # OpenRouter API
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
    OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "meta-llama/llama-3.2-3b-instruct:free")
    
    # Slack Configuration
    SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL")
    SLACK_ENABLED = bool(SLACK_WEBHOOK_URL)
    
    # JIRA Configuration
    JIRA_URL = os.getenv("JIRA_URL")
    JIRA_EMAIL = os.getenv("JIRA_EMAIL")
    JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")
    JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY", "OPS")
    JIRA_ENABLED = bool(JIRA_URL and JIRA_EMAIL and JIRA_API_TOKEN)
    
    # Agent Settings
    MAX_TOKENS = 2048
    TEMPERATURE = 0.3
    
    @classmethod
    def validate(cls):
        """Validate required configuration."""
        if not cls.OPENROUTER_API_KEY:
            raise ValueError("OPENROUTER_API_KEY is required. Please set it in .env file")
        return True
