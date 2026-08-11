import uuid
from fetch import fetch_repo_data
import sys
import ollama
import qdrant_client
from qdrant_client.models import Distance, PointStruct, VectorParams

def ingest_data(repo):
    data = fetch_repo_data(repo)
    client = qdrant_client.QdrantClient(host="localhost", port=6333)
    if not client.collection_exists("devpulse"):
        client.create_collection(
            collection_name="devpulse",
            vectors_config=VectorParams(size=768, distance=Distance.COSINE),
        )

    for i in data:
        if i.get("type") in ("issue", "pull_request"):
            item_to_embed = f"Title: {i.get('title')} Body: {i.get('body') or ''}"
            id_to_store = f"{i.get('repo')}_{i.get('number')}"
        elif i.get("type") == "commit":
            item_to_embed = f"Message: {i.get('message')}"
            id_to_store = f"{i.get('repo')}_{i.get('sha')}"
        else:
            print("Unknown type: ", i)
        item_to_embed = item_to_embed[:2000]
        embedded_item = ollama.embeddings(
            model = "nomic-embed-text",
            prompt = item_to_embed
        )
        client.upsert(
            collection_name='devpulse',
            points=[
                PointStruct(
                    id=str(uuid.uuid5(uuid.NAMESPACE_DNS, id_to_store)),
                    vector=embedded_item['embedding'],
                    payload=i
                )
            ]
        )
    print(f"Done. Total points: {client.get_collection('devpulse').points_count}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Give the repository name in the format 'owner/repo'.")
        print("Usage: python fetch.py <repository>")
        print("Example: python fetch.py 'mohitpc2000/askmydocs'")
        sys.exit(1)
    #takes in input from cmd line
    repo = sys.argv[1]
    data = ingest_data(repo)
    