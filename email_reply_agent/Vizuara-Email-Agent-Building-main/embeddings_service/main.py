from fastapi import FastAPI
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

# Create the FastAPI application 
app = FastAPI()

# Define the expected request body
class EmbeddingRequest(BaseModel):
    text: str

# Create an API endpoint
@app.post("/embed")
def generate_embeddings(request: EmbeddingRequest):
    # Load the pre-trained model
    model = SentenceTransformer("all-MiniLM-L6-v2")
    
    # Generate embeddings for the input text
    embedding = model.encode(request.text)
    
    # Return the embeddings as a list
    return {"embedding": embedding.tolist(),
            "dimensions": embedding.shape
            }

# Optional health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}