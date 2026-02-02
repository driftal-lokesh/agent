from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from ai.agent import invoke_agent

app = FastAPI(title="URL Generator Agent API")

# Serve static files from frontend build
static_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static")
if os.path.exists(static_dir):
    # Mount static assets (JS, CSS, images, etc.)
    assets_dir = os.path.join(static_dir, "assets")
    if os.path.exists(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")
    
    # Serve other static files (favicon, robots.txt, etc.)
    @app.get("/favicon.ico")
    async def serve_favicon():
        file_path = os.path.join(static_dir, "favicon.ico")
        if os.path.exists(file_path):
            return FileResponse(file_path)
        raise HTTPException(status_code=404)
    
    @app.get("/robots.txt")
    async def serve_robots():
        file_path = os.path.join(static_dir, "robots.txt")
        if os.path.exists(file_path):
            return FileResponse(file_path)
        raise HTTPException(status_code=404)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    chat_id: str
    message: str
    is_new_chat: bool = False


class ChatResponse(BaseModel):
    response: str
    chat_id: str


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Handle chat messages."""
    try:
        response = invoke_agent(request.message, request.chat_id, request.is_new_chat)
        return ChatResponse(response=response, chat_id=request.chat_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


@app.get("/")
async def root():
    """Serve index.html for root or return API message if no static files."""
    index_path = os.path.join(static_dir, "index.html") if os.path.exists(static_dir) else None
    if index_path and os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "URL Generator Agent API is running"}


@app.get("/{full_path:path}")
async def serve_spa(full_path: str):
    """Serve index.html for all non-API routes (SPA routing)."""
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API route not found")
    
    index_path = os.path.join(static_dir, "index.html") if os.path.exists(static_dir) else None
    if index_path and os.path.exists(index_path):
        return FileResponse(index_path)
    raise HTTPException(status_code=404, detail="Not found")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
