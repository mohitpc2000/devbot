import requests
from dotenv import load_dotenv
import os
import sys
load_dotenv()
token = os.getenv("GITHUB_TOKEN")

def fetch_repo_data(repo):
    issues_dict = {}
    pr_dict = {}
    commits_dict = {}
    combined_data = []
    issues = requests.get(f"https://api.github.com/repos/{repo}/issues", 
                          headers={"Authorization": f"Bearer {token}"}).json()
    pull_requests = requests.get(f"https://api.github.com/repos/{repo}/pulls",
                                headers={"Authorization": f"Bearer {token}"}).json()
    commits = requests.get(f"https://api.github.com/repos/{repo}/commits",
                           headers={"Authorization": f"Bearer {token}"}).json()
    #number,title, state, created_at, user.login, body
    for i in issues:
        
        if 'pull_request' in i: continue
        issues_dict["repo"] = repo
        issues_dict["type"] = "issue"
        issues_dict["number"] = i['number']
        issues_dict["title"] = i['title']
        issues_dict["state"] = i['state']
        issues_dict["created_at"] = i['created_at']
        issues_dict["user"] = i['user']['login']
        issues_dict["body"] = i['body']
        combined_data.append(issues_dict.copy())
    #number, title, state, merged_at, created_at, user.login, body
    for pr in pull_requests:
        pr_dict["repo"] = repo
        pr_dict["type"] = "pull_request"
        pr_dict["number"] = pr['number']
        pr_dict["title"] = pr['title']
        pr_dict["state"] = pr['state']
        pr_dict["merged_at"] = pr['merged_at']
        pr_dict["created_at"] = pr['created_at']
        pr_dict["user"] = pr['user']['login']
        pr_dict["body"] = pr['body']
        combined_data.append(pr_dict.copy())
    #sha, commit.message, commit.author.date, author.login
    for c in commits:
        commits_dict["repo"] = repo
        commits_dict["type"] = "commit"
        commits_dict["sha"] = c['sha']
        commits_dict["message"] = c['commit']['message']
        commits_dict["date"] = c['commit']['author']['date']
        if c['author'] is not None:
            commits_dict["author"] = c['author']['login']
        else:
            commits_dict["author"] = None
        combined_data.append(commits_dict.copy())
    return combined_data
if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Give the repository name in the format 'owner/repo'.")
        print("Usage: python fetch.py <repository>")
        print("Example: python fetch.py 'mohitpc2000/askmydocs'")
        sys.exit(1)
    #takes in input from cmd line
    repo = sys.argv[1]
    fetch_repo_data(repo)
