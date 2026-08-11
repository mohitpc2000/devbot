import sys
import ollama
import chromadb
if len(sys.argv) < 2:
    print("Ask a Question about your documents.")
    print("Usage: python ask.py <question>")
    print("Example: python ask.py 'What is the main topic of the documents?'")
    sys.exit(1)
#takes in input from cmd line
question = sys.argv[1]
embedded_question = ollama.embeddings(
    model = "nomic-embed-text",
    prompt = question
)
client = chromadb.PersistentClient(path="./chroma_db")#local chromadb database, if it doesn't exist it will be created
collection = client.get_or_create_collection(name="my_docs")
results = collection.query(
    query_embeddings = [embedded_question['embedding']],
    n_results = 2
)
response = ollama.chat(
    model = "llama3.2",
    messages = [
        {"role": "system", "content": "Answer the question using only the provided context."},
        {"role": "user", "content": f"Context: {results['documents']}\nQuestion: {question}\nFile: {results['ids']}"}
    ],
    stream = True
)
for message in response:
    print (message.message.content, end="",flush = True)
