"""
Configuration file for Aura Chat application.

All environment variables are centralized here.
Can be overridden by setting environment variables (useful for Cloud Foundry).
"""

import os

# SAP OAuth Configuration
SAP_TOKEN_URL = os.getenv(
    "SAP_TOKEN_URL",
    "https://d409adf3trial.authentication.us10.hana.ondemand.com/oauth/token"
)

SAP_CLIENT_ID = os.getenv("SAP_CLIENT_ID", "sb-725c9e00-e445-45bf-acb1-0d8c97841ece!b586802|it-rt-d409adf3trial!b55215")
SAP_CLIENT_SECRET = os.getenv("SAP_CLIENT_SECRET", "857c302c-5ef3-4cca-9687-cf49f7673143$5WXx1z273yKJJtAw24xzKb9c1GH7h7x5rJr-kFkelH4=")

# SAP API Configuration
SAP_API_BASE_URL = os.getenv(
    "SAP_API_BASE_URL",
    "https://d409adf3trial.it-cpitrial06-rt.cfapps.us10-001.hana.ondemand.com/http/"
)

# Ollama Configuration
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://13.201.166.97:11434")

# Model Configuration
AGENT_MODEL = os.getenv("AGENT_MODEL", "qwen3:4b-instruct-2507-q4_K_M")
URL_GEN_MODEL = os.getenv("URL_GEN_MODEL", "phi4-mini:latest")
AGENT_TEMPERATURE = float(os.getenv("AGENT_TEMPERATURE", "0.2"))
URL_GEN_TEMPERATURE = float(os.getenv("URL_GEN_TEMPERATURE", "0.0"))

# LangSmith / LangChain tracing configuration
# Set these via environment variables (for Cloud Foundry, use `cf set-env`)
LANGSMITH_TRACING = os.getenv("LANGSMITH_TRACING", "false")
LANGSMITH_ENDPOINT = os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
LANGSMITH_API_KEY = os.getenv("LANGSMITH_API_KEY", "")
LANGSMITH_PROJECT = os.getenv("LANGSMITH_PROJECT", "url_generator")
