import os
import ollama
import chromadb
folder_name = "docs"
embeddings = {}
client = chromadb.PersistentClient(path="./chroma_db")#local chromadb database, if it doesn't exist it will be created
collection = client.get_or_create_collection(name="my_docs")#create a collection in the database, if it doesn't exist it will be created
for filename in os.listdir(folder_name):# list all files in the folder
    if filename.endswith("txt"):# check if the file is a text file
        filepath = os.path.join(folder_name, filename)# construct the full file path
        with open(filepath, "r") as file:# open the file in read mode
            content = file.read()
            print(f"Content of {filepath}:")
            print(content)
            print("\n")  # Add a newline for better readability between files
            response = ollama.embeddings(
                model = "nomic-embed-text",
                prompt = content
            )
            embeddings[filename] = response['embedding']
            print(f"Embedded {filename} — vector length: {len(response['embedding'])}")
        collection.add(
            ids = [filename],
            embeddings = [embeddings[filename]],
            documents = [content],
        )


