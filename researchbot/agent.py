from langchain_community.tools import DuckDuckGoSearchRun
from langchain.tools import tool
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
import requests
import sys
from bs4 import BeautifulSoup 
search_tool = DuckDuckGoSearchRun()

@tool
def read_page(url:str)->str:
    """Fetches and returns the text content of a webpage given its URL."""
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')
    return soup.get_text()

agent = create_react_agent(
    model = ChatOllama(model="llama3.2"),
    tools = [search_tool,read_page],
)
messages = []
while True:
    question = input("Ask a Question about your documents: ")
    if question.lower() in ["exit", "quit"]:
        print("Exiting the agent.")
        break
    messages.append(("user", question))#append the user's question to the messages list
    result = agent.invoke({"messages": messages})#messages is a list of tuples, where each tuple contains the role and the content of the message. The first message is from the user, and the second message is from the agent. The agent will use the tools to answer the user's question. Messages keep on adding to the list, so the agent can remember the context of the conversation. 
    messages.append(("assistant", result["messages"][-1].content))#append the agent's response to the messages list
    print(result["messages"][-1].content)
