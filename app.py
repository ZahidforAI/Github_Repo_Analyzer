import os
import re

from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_community.tools import DuckDuckGoSearchResults
from langchain_community.utilities import DuckDuckGoSearchAPIWrapper
from langchain_community.document_loaders import WebBaseLoader
from langchain_core.tools import tool
from langchain_classic.agents import create_react_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

os.environ["USER_AGENT"] = "GitHubRepoAnalyzer/1.0"

load_dotenv()

app = FastAPI(title="GitHub Repo Analyzer")

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# LLM
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile",
    temperature=0.5,
    max_tokens=5000,
)


# ─── Tools ───────────────────────────────────────────────────────────────

@tool
def web_search(query: str) -> str:
    """Search the web using DuckDuckGo. Use this to find information about
    GitHub repositories, their popularity, community discussions, comparisons,
    and any other relevant context from the internet."""
    try:
        wrapper = DuckDuckGoSearchAPIWrapper(max_results=5)
        search = DuckDuckGoSearchResults(api_wrapper=wrapper)
        results = search.invoke(query)
        return results[:3000] if results else "No results found."
    except Exception as e:
        return f"Search failed: {str(e)}"


@tool
def scrape_webpage(url: str) -> str:
    """Scrape and extract text content from a webpage URL. Use this to read
    GitHub repository pages, README files, documentation, or any other web page
    to gather detailed information."""
    try:
        loader = WebBaseLoader(url)
        docs = loader.load()
        if docs:
            content = docs[0].page_content
            # Clean up excessive whitespace
            content = re.sub(r'\n{3,}', '\n\n', content)
            content = re.sub(r' {2,}', ' ', content)
            return content[:6000] if content else "No content extracted."
        return "Could not load the page."
    except Exception as e:
        return f"Scraping failed: {str(e)}"


AGENT_TOOLS = [web_search, scrape_webpage]


# ─── Agent ───────────────────────────────────────────────────────────────

SYSTEM_PROMPT = """Analyze this GitHub repository: {input}

You have access to the following tools:

{tools}

To use a tool, please use the following format:

Thought: Do I need to use a tool? Yes
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: [your comprehensive report here]

## Instructions:
1. First, scrape the GitHub repository page to get basic info (description, stats, languages, README content).
2. Then do 3-4 targeted web searches to find community discussions, reviews, and context.
3. Synthesize everything into a comprehensive report with these sections:
   -  Overview
   -  Architecture & Tech Stack
   -  Project Health & Activity
   -  Key Strengths
   -  Areas for Improvement
   -  Future Outlook
   -  Summary Tags

Be specific and data-driven. Do NOT make up statistics.

Begin!
Thought: {agent_scratchpad}"""


def build_agent():
    """Build a LangChain ReAct agent with tools."""
    prompt = ChatPromptTemplate.from_template(SYSTEM_PROMPT)

    agent = create_react_agent(
        llm=llm,
        tools=AGENT_TOOLS,
        prompt=prompt,
    )

    executor = AgentExecutor(
        agent=agent,
        tools=AGENT_TOOLS,
        verbose=True,
        max_iterations=10,
        handle_parsing_errors=True,
    )

    return executor


def parse_github_url(url: str):
    """Extract owner and repo name from a GitHub URL."""
    patterns = [
        r"github\.com/([^/]+)/([^/\s?#]+)",
        r"^([^/]+)/([^/\s]+)$",
    ]
    url = url.strip().rstrip("/")
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            owner = match.group(1)
            repo = match.group(2).replace(".git", "")
            return owner, repo
    return None, None


# ─── Routes ──────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    """Serve the main page."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/analyze")
async def analyze(request: Request):
    """Analyze a GitHub repository using LangChain agent."""
    body = await request.json()
    url = body.get("url", "").strip()

    if not url:
        raise HTTPException(status_code=400, detail="Please provide a GitHub repository URL.")

    owner, repo = parse_github_url(url)
    if not owner or not repo:
        raise HTTPException(status_code=400, detail="Invalid GitHub URL. Please use format: https://github.com/owner/repo")

    repo_url = f"https://github.com/{owner}/{repo}"

    try:
        agent = build_agent()

        agent_input = (
            f"Analyze the GitHub repository: {repo_url}\n"
            f"Repository: {owner}/{repo}\n\n"
            f"Please:\n"
            f"1. Scrape the GitHub repository page at {repo_url} to get details\n"
            f"2. Search the web for community discussions, reviews, and context about '{owner}/{repo}'\n"
            f"3. Write a comprehensive analysis report with all required sections"
        )

        result = agent.invoke({"input": agent_input})
        analysis = result.get("output", "Analysis could not be generated.")

    except Exception as e:
        error_msg = str(e)
        if "rate_limit" in error_msg.lower() or "429" in error_msg:
            raise HTTPException(status_code=429, detail="LLM rate limit reached. Please wait a moment and try again.")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {error_msg[:200]}")

    return JSONResponse(content={
        "repo_url": repo_url,
        "owner": owner,
        "repo": repo,
        "analysis": analysis,
    })


# ─── Run ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=5000, reload=True)
