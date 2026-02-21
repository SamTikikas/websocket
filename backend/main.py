from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for testing
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

import urllib.request
import urllib.parse
import asyncio

def fetch_wiki(query):
    try:
        url = "https://en.wikipedia.org/w/api.php?format=json&action=query&prop=extracts&exintro&explaintext&redirects=1&titles=" + urllib.parse.quote(query)
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 WebSocketDemo/1.0'})
        with urllib.request.urlopen(req) as response:
            data = json.loads(response.read().decode())
            pages = data.get('query', {}).get('pages', {})
            page = list(pages.values())[0]
            if 'extract' in page:
                sentences = page['extract'].split('. ')
                summary = '. '.join(sentences[:3]) + ('.' if len(sentences) > 0 and not sentences[-1].endswith('.') else '')
                return f"Deep Dive Data ({query}):\n\n{summary}"
            return f"I couldn't find any deep dive data for '{query}'."
    except Exception as e:
        return f"An error occurred while analyzing '{query}': {str(e)}"

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                
                msg_type = message.get("type")
                
                if msg_type == "service":
                    action = message.get("action")
                    if action == "hi":
                        response = "Server says: Hi there! 👋"
                    elif action == "cat":
                        response = "Server says: Meow! 🐱"
                    elif action == "dog":
                        response = "Server says: Woof! 🐶"
                    elif action == "joke":
                        response = "Server says: Why did the programmer quit his job? Because he didn't get arrays! 😄"
                    else:
                        response = f"Server says: Unknown action '{action}'"
                    
                    await websocket.send_text(json.dumps({"type": "response", "data": response}))
                
                elif msg_type == "chat":
                    text = message.get("text", "")
                    await websocket.send_text(json.dumps({"type": "typing", "data": f"Searching knowledge base for '{text}'..."}))
                    
                    # Fetch real Wikipedia summary safely in background thread
                    reply = await asyncio.to_thread(fetch_wiki, text)
                        
                    await websocket.send_text(json.dumps({"type": "chat", "data": reply, "userRef": text}))
                    
                elif msg_type == "typing":
                    text = message.get("text", "")
                    if len(text) > 0:
                        await websocket.send_text(json.dumps({"type": "preview", "data": f"Getting ready to search: {text}..."}))
                    else:
                        await websocket.send_text(json.dumps({"type": "preview", "data": ""}))
                        
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({"type": "error", "data": "Invalid JSON received"}))
                
    except WebSocketDisconnect:
        print("Client disconnected")

@app.get("/")
def read_root():
    return {"status": "WebSocket server is running"}
