from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings,OllamaLLM
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

import sys
embeddings = OllamaEmbeddings(model="nomic-embed-text")#embeddings model
db  = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)#chroma storage
retriever = db.as_retriever()#retriever to get the closest vectors from the database
if len(sys.argv) < 2:
    print("Ask a Question about your documents.")
    print("Usage: python ask.py <question>")
    print("Example: python ask.py 'What is the main topic of the documents?'")
    sys.exit(1)

prompt = ChatPromptTemplate.from_template("""
    Use the following context to answer the question.
    Context: {context}
    Question: {input}
""")#prompt template to format the context and question for the LLM
llm = OllamaLLM(model="llama3.2", stream=True)
chain = (
    {"context": retriever, "input": RunnablePassthrough()}
    | prompt
    | llm
    | StrOutputParser()
)

result = chain.invoke(sys.argv[1])
print(result)
#invoke takes your question → retriever finds closest vectors → those vectors become {context} → your question becomes {input} → both go into the prompt → llm generates the answer.