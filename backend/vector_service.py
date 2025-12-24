import os
import chromadb
from chromadb.utils import embedding_functions
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv

load_dotenv()

class VectorService:
    def __init__(self, collection_name="vedanta_summaries"):
        self.db_path = os.path.join(os.getcwd(), "chroma_db")
        self.client = chromadb.PersistentClient(path=self.db_path)
        
        # Use Local HuggingFace Embeddings (runs on your machine!)
        # all-MiniLM-L6-v2 is a small, fast, and high-quality model
        self.embeddings = HuggingFaceEmbeddings(
            model_name="all-MiniLM-L6-v2"
        )
        
        # Custom embedding function for ChromaDB that uses HuggingFace embeddings
        self.embedding_fn = self._get_embedding_fn()
        
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            embedding_function=self.embedding_fn
        )

    def _get_embedding_fn(self):
        # Wrapper to make LangChain embeddings compatible with ChromaDB
        class LocalEmbeddingFunction(embedding_functions.EmbeddingFunction):
            def __init__(self, embeddings):
                self.embeddings = embeddings
            def __call__(self, input):
                return self.embeddings.embed_documents(input)
        
        return LocalEmbeddingFunction(self.embeddings)

    def add_summary_segments(self, video_id, segments):
        """
        Adds parsed segments to the vector database.
        segments: list of dicts with 'text', 'start', 'timestamp_str', 'video_url'
        """
        ids = []
        documents = []
        metadatas = []
        
        for i, seg in enumerate(segments):
            seg_id = f"{video_id}_{i}"
            ids.append(seg_id)
            documents.append(seg['text'])
            metadatas.append({
                "video_id": video_id,
                "start": seg['start'],
                "timestamp": seg['timestamp_str'],
                "url": seg['video_url']
            })
            
        self.collection.add(
            ids=ids,
            documents=documents,
            metadatas=metadatas
        )
        print(f"Added {len(segments)} segments for video {video_id} to ChromaDB.")

    def search(self, query, n_results=3):
        """
        Searches for relevant segments based on the query.
        """
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        
        # Format results for the LLM
        hits = []
        if results['documents']:
            for i in range(len(results['documents'][0])):
                hits.append({
                    "text": results['documents'][0][i],
                    "metadata": results['metadatas'][0][i]
                })
        return hits

if __name__ == "__main__":
    # Quick test
    service = VectorService()
    print("Vector Service Initialized.")
    # results = service.search("What is Kena Upanishad?")
    # print(results)
