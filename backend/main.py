import os
import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from vector_service import VectorService
from ingest_summary import ingest_summary_text

load_dotenv()

app = FastAPI()

# Enable CORS - Allow all origins for the public guide
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def health_check():
    return {"status": "healthy", "service": "Vedanta Guide API"}

# 1. Initialize Services
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash-lite-preview-02-05", google_api_key=os.getenv("GOOGLE_API_KEY"))
vector_service = VectorService()

class QueryRequest(BaseModel):
    prompt: str
    language: str

class IngestRequest(BaseModel):
    url: str
    summary: str

@app.post("/ask")
async def ask_vedanta(request: QueryRequest):
    # Step A: Retrieve relevant summary chunks from Vector DB
    results = vector_service.search(request.prompt, n_results=3)
    print(results)
    if not results:
        return {"summary": "I don't have enough information on that yet.", "misconception": "No data found.", "video": None}

    # Prepare context for LLM
    context_text = "\n".join([f"Source: {r['metadata']['url']} | Content: {r['text']}" for r in results])
    
    # Step B: Advanced Prompting for the "Vedanta Guide" feel
    final_prompt = f"""
    You are a Vedanta Guide. Based on these search results:
    {context_text}
    
    User Question: {request.prompt}
    
    Format the output exactly as JSON with these keys:
    1. "summary": A concise and deep explanation in {request.language} based on the sources.
    2. "misconception": Address a common misunderstanding related to this topic.
    3. "video": {{"id": "...", "timestamp": 0, "title": "...", "url": "..."}} (extract from the most relevant source).
    """
    
    response = llm.invoke(final_prompt)
    
    try:
        # Try to parse JSON from the LLM response
        content = response.content.replace('```json', '').replace('```', '').strip()
        return json.loads(content)
    except:
        return {"summary": response.content, "misconception": "N/A", "video": None}

@app.post("/ingest-summary")
async def ingest_summary(request: IngestRequest):
    try:
        ingest_summary_text(request.url, request.summary)
        return {"status": "success", "message": "Summary ingested and indexed."}
    except Exception as e:
        return {"status": "error", "message": str(e)}

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
