import sys
import subprocess
import ollama
if len(sys.argv) < 3:
    print("Please provide a hash ID and repository name as command line arguments.")
    print("Usage: python devbot.py <commit-hash> <repo-path>")
    print("Example: python devbot.py a3f9c12 ./my-repo")
    sys.exit(1)
#takes in input from cmd line
hash_id = sys.argv[1]
repo_name = sys.argv[2]
#runs terminal commands from code, captures output and returns it as a string, cwd is the directory name
result = subprocess.run(
    ["git", "show", hash_id],
    capture_output=True,
    text=True,
    cwd=repo_name
)
#conversation with the llm, we specify model, the conversation in messages, and stream = True to get the response in chunks
response = ollama.chat(
    model="llama3.2",
    messages=[
        {"role": "system", "content": "You are a helpful assistant for developers. You will be given a git diff and you should explain the changes in the diff in simple terms."},
        {"role": "user", "content": f"Here is the git diff: {result.stdout}"}
    ],
        stream=True
)
#end = "" means no new line, flush = True means print immediately for streaming effect
for message in response:
    print (message.message.content, end="",flush = True)

