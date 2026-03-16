# GitHub Repo Analyzer

[![Deploy on Vercel](https://img.shields.io/badge/Deployed%20on-Vercel-000000?style=for-the-badge&logo=vercel&logoColor=white)](https://github-repo-analyzer-silk.vercel.app/)

**Live Demo:** [https://github-repo-analyzer-silk.vercel.app/](https://github-repo-analyzer-silk.vercel.app/)

An AI-powered web application that generates comprehensive, data-driven analysis reports for any GitHub repository.

Built with **FastAPI** and **LangChain**, this tool uses a large language model (via Groq) to intelligently scrape repository data and search the web for community context, providing deep insights beyond just basic statistics.

##  Features

- **AI Agent Analysis:** Utilizes a LangChain ReAct agent to autonomously gather and synthesize information.
- **Web Scraping:** Extracts detailed content directly from GitHub repository pages, READMEs, and documentation.
- **Contextual Web Search:** Uses DuckDuckGo to find community discussions, reviews, comparisons, and external context about the project.
- **Comprehensive Reports:** Generates structured reports including:
  - Overview
  - Architecture & Tech Stack
  - Project Health & Activity
  - Key Strengths & Areas for Improvement
  - Future Outlook
- **Modern Web Interface:** Clean, user-friendly frontend to input URLs and view the generated insights.

##  Tech Stack

- **Backend:** FastAPI, Python, Uvicorn
- **AI/LLM:** LangChain, Groq API (Llama 3.3)
- **Search & Scraping:** DuckDuckGo Search API, BeautifulSoup4, WebBaseLoader
- **Frontend:** HTML, CSS, JavaScript (Vanilla), Jinja2 Templates

##  Getting Started

### Prerequisites

- Python 3.8+
- A [Groq API Key](https://console.groq.com/) for LLM access.

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/github-repo-analyzer.git
   cd github-repo-analyzer
   ```

2. **Create a virtual environment (optional but recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Variables:**
   Create a `.env` file in the root directory and add your Groq API key:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   ```

### Running the Application

Start the FastAPI development server:

```bash
python app.py
```
*(Alternatively: `uvicorn app:app --host 127.0.0.1 --port 5000 --reload`)*

Then, open your browser and navigate to `http://127.0.0.1:5000` to start analyzing repositories.

##  How it Works

1. **Input:** You provide a standard GitHub repository URL.
2. **Scraping:** The LangChain agent extracts the repository page content to understand the project's direct context, primary languages, and README.
3. **Research:** The agent performs targeted web searches to find community sentiment, tutorials, or comparisons to alternative tools.
4. **Synthesis:** The LLM processes all gathered data and outputs a professional, structured markdown report.
