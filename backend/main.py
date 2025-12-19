import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.graphs import Neo4jGraph
from langchain.chains import GraphCypherQAChain
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Enable CORS so your Next.js app can talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. Initialize Connections
graph = Neo4jGraph(
    url=os.getenv("NEO4J_URI"),
    username=os.getenv("NEO4J_USERNAME"),
    password=os.getenv("NEO4J_PASSWORD")
)

llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=os.getenv("GOOGLE_API_KEY"))

# 2. Define the RAG Logic
# This chain automatically converts natural language to Cypher queries
chain = GraphCypherQAChain.from_llm(
    llm=llm, 
    graph=graph, 
    verbose=True,
    return_intermediate_steps=True # Needed to get the video metadata
)

class QueryRequest(BaseModel):
    prompt: str
    language: str

@app.post("/ask")
async def ask_vedanta(request: QueryRequest):
    # Step A: Query the Graph
    # We ask the LLM to find the answer and the associated VideoSegment nodes
    response = chain.invoke({"query": request.prompt})
    
    # Step B: Advanced Prompting for the "Vedanta Guide" feel
    # We use a second pass to format the output as per your requirements
    final_prompt = f"""
    You are a Vedanta Guide. Based on these search results: {response['result']}
    
    Format the output exactly as JSON with these keys:
    1. "summary": A concise explanation in {request.language}.
    2. "misconception": Address the specific misunderstanding in this question.
    3. "video": {{"id": "...", "timestamp": 0, "title": "..."}} (extract from context).
    """
    
    formatted_output = llm.invoke(final_prompt)
    return formatted_output.content

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)