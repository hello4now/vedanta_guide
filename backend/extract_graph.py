import os
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_experimental.graph_transformers import LLMGraphTransformer
from langchain_neo4j import Neo4jGraph
from langchain_core.documents import Document

load_dotenv() # Loads keys from your .env file

# 1. Initialize LLM (Gemini 1.5 Flash is highly cost-effective)
llm = ChatGoogleGenerativeAI(
    model="gemini-3-flash-preview", 
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

# 2. Connect to Neo4j AuraDB
graph = Neo4jGraph(
    url=os.getenv("NEO4J_URI"),
    username=os.getenv("NEO4J_USERNAME"),
    password=os.getenv("NEO4J_PASSWORD")
)

# 3. Configure the Extraction Brain
# We tell the LLM exactly what types of "Vedanta" nodes to find.
llm_transformer = LLMGraphTransformer(
    llm=llm,
)

def process_transcript_to_graph(json_file):
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Convert transcript segments into "Documents" for the LLM
    docs = []
    for seg in data['segments']:
        docs.append(Document(
            page_content=seg['text'],
            metadata={"source": data['video_id'], "start_time": seg['start']}
        ))

    # 4. Extract Graph Data
    print("Extracting entities and relationships...")
    graph_documents = llm_transformer.convert_to_graph_documents(docs)
    
    # 5. Save to Neo4j
    graph.add_graph_documents(graph_documents, baseEntityLabel=True, include_source=True)
    print("Graph updated successfully in Neo4j Aura!")

if __name__ == "__main__":
    process_transcript_to_graph("raw_data.json")