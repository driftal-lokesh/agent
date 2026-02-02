"""
OAuth Token Generation for SAP API Authentication.

This module handles fetching OAuth tokens from the SAP authentication server
using client credentials (client_id and client_secret).
"""

import os
import httpx
from dotenv import load_dotenv

load_dotenv()

# SAP OAuth Configuration
SAP_TOKEN_URL = os.getenv("SAP_TOKEN_URL", "https://d409adf3trial.authentication.us10.hana.ondemand.com/oauth/token")
SAP_CLIENT_ID = os.getenv("SAP_CLIENT_ID", "")
SAP_CLIENT_SECRET = os.getenv("SAP_CLIENT_SECRET", "")


async def generate_oauth_token() -> str:
    """
    Generate OAuth token from SAP authentication server.
    
    Uses client_credentials grant type with client_id and client_secret
    from environment variables.
    
    Returns:
        str: The access token for API authentication
        
    Raises:
        Exception: If token generation fails
    """
    if not SAP_CLIENT_ID or not SAP_CLIENT_SECRET:
        raise ValueError("SAP_CLIENT_ID and SAP_CLIENT_SECRET must be set in environment variables")
    
    async with httpx.AsyncClient() as client:
        # OAuth2 client credentials flow
        response = await client.post(
            SAP_TOKEN_URL,
            data={
                "grant_type": "client_credentials",
                "client_id": SAP_CLIENT_ID,
                "client_secret": SAP_CLIENT_SECRET,
            },
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
            },
            timeout=30.0
        )
        
        if response.status_code != 200:
            raise Exception(f"Failed to get OAuth token: {response.status_code} - {response.text}")
        
        token_data = response.json()
        access_token = token_data.get("access_token")
        
        if not access_token:
            raise Exception("No access_token in response")
        
        return access_token


def get_token_sync() -> str:
    """
    Synchronous version of token generation for use in non-async contexts.
    """
    import asyncio
    return asyncio.run(generate_oauth_token())

