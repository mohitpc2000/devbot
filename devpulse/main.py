from fastapi import FastAPI
from pydantic import BaseModel 
import sys
import ollama
import qdrant_client
from fetch import fetch_repo_data
from ingest import ingest_data

app = FastAPI()
client = qdrant_client.QdrantClient(host="localhost", port=6333)
class Question(BaseModel):
    question: str
@app.post("/ask")
def ask_question(question: Question):
    item_to_embed = question.question[:2000]
    embedded_item = ollama.embeddings(
        model = "nomic-embed-text",
        prompt = item_to_embed
    )
    answer = client.query_points(
        collection_name='devpulse',
        query=embedded_item['embedding'],
        limit=5
    )
    filtered_answer = [point.payload for point in answer.points if point.score>0.40]
    print([point.score for point in answer.points])

    if not filtered_answer:
        return {"response": f"You asked: {question.question}", "answer": "No relevant results found."}
    response = ollama.chat(
        model = "llama3.2",
        messages = [
            {"role": "system", "content": "Answer the question using only the provided context."},
            {"role": "user", "content": f"Context: {filtered_answer} \nQuestion: {question.question}"}
        ]
    )   
    return {"response": f"You asked: {question.question}", "answer": response.message.content}

@app.post("/ingest")
def ingest_endpoint(repo: str):
    repo_data = ingest_data(repo)
    return {"response": f"Data from {repo} has been ingested into the database."}

@app.get("/delete")
def delete_collection():
    if client.collection_exists("devpulse"):
        client.delete_collection("devpulse")
        return {"response": "Collection 'devpulse' has been deleted."}
    else:
        return {"response": "Collection 'devpulse' does not exist."}