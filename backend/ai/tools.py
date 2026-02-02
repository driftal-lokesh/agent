"""
URL Generator Tool implemented as an LLM.

Given exactly five parameters (interface, FullMode, manualMode, users, filters),
it builds a single URL string to call the SAP endpoint.
"""

import sys
import os
import httpx
from langchain_core.tools import tool
from langchain_ollama import ChatOllama
from ai.token import get_token_sync
from pydantic import BaseModel, Field

# Add backend directory to path for config import
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from config import SAP_API_BASE_URL, OLLAMA_BASE_URL, URL_GEN_MODEL, URL_GEN_TEMPERATURE

# Dedicated LLM for URL generation
url_llm = ChatOllama(
    model=URL_GEN_MODEL,
    temperature=URL_GEN_TEMPERATURE,
    base_url=OLLAMA_BASE_URL,
)


class UrlGenInput(BaseModel):
    url : str = Field(..., description="The URL to call")

model_schema = url_llm.with_structured_output(UrlGenInput)

@tool
def url_gen(params: dict) -> str:
    """
    Use an LLM to build the final URL string.

    Expected keys in `params` (interface is mandatory, others optional - only these 5 are allowed):
    - FullMode: "Y" or "N"
    - manualMode: "Y" or "N"
    - users: user id string
    - filters: filter string
    - interface: interface name

    Behavior:
    1) Use the LLM to generate a single URL string (no extra text).
    2) Call that URL with an OAuth token.
    3) Return a string that includes the URL and the API response.
    """
    full_mode = params.get("FullMode", "")
    manual_mode = params.get("manualMode", "")
    users = params.get("users", "")
    filters = params.get("filters", "")
    interface = params.get("interface", "")

    prompt = f"""
You are a strict URL builder.
You will be given up to five parameters:
- interface (mandatory - name of the interface)
- FullMode
- manualMode
- users
- filters

RULES:
- Every parameter which is passed must be included in the URL.
- If a parameter value is empty, completely omit that parameter from the query string.
- If both FullMode and manualMode are provided, include both as-is in the URL.
- Preserve the value exactly as given (do NOT URL-encode, do NOT modify spaces or characters).
- The final output MUST be exactly one URL string and NOTHING ELSE.
- Do NOT add explanations, do not add any extra things to the URL use the exact parameters as given and same with the URL.

Example:
input parameters:
- interface: ai_test
- FullMode: Y
- manualMode: Y
- users: 932187
- filters: test

Example Response:
https://d409adf3trial.it-cpitrial06-rt.cfapps.us10-001.hana.ondemand.com/http/ai_test??FullMode=Y&users=932187&filters=test&manualMode=Y



BASE URL:
{SAP_API_BASE_URL}

PARAMETERS:
- interface: {interface}
- FullMode={full_mode}
- manualMode={manual_mode}
- users={users}
- filters={filters}

Build the final URL now.
"""

    # Step 1: LLM generates the URL string
    result = model_schema.invoke(prompt)
    url = result.url

    # Step 2: call the URL with OAuth token
    try:
        auth_token = get_token_sync()
        with httpx.Client(timeout=60.0) as client:
            response = client.get(
                url,
                headers={
                    "Authorization": f"Bearer {auth_token}",
                    "Content-Type": "application/json",
                },
            )

        # Step 3: return URL + response text
        if response.status_code == 200:
            return f"Success!\n\nURL: {url}\n\nResponse:\n{response.text}"
        else:
            return f"Error (Status {response.status_code}):\n\nURL: {url}\n\nResponse:\n{response.text}"
    except Exception as e:
        return f"Error calling URL: {str(e)}\n\nURL: {url}"
