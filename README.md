# GitHub Repository Analyzer (CLI Tool)

A production-quality Python Command-Line Interface (CLI) application that queries the GitHub REST API to fetch and analyze key metrics and insights for any public GitHub user's repositories.

---

## Features

- **Profile Snapshot:** Displays the user's name, biography, profile URL, and total public repository count.
- **Repository Insights:**
  - Identifies the user's repository with the highest number of stars.
  - Computes the user's most frequently used programming language and its usage density.
- **Top 5 Repositories:** Displays a sorted list of the user's top 5 repositories by star count, including descriptions, primary languages, and URLs.
- **Pagination Support:** Automatically pages through all repositories if the user has more than 100 repositories.
- **Robust Error Handling:** 
  - Network timeouts (preventing CLI freezes).
  - Explicit handling for non-existent users (404).
  - Explicit rate limit detection (403) with instructions on how to use a Personal Access Token.
  - Windows console encoding fixes (prevents `UnicodeEncodeError` when rendering emoji icons on Windows terminals).

---

## Setup Instructions

These instructions assume a fresh machine environment.

### Prerequisites

Make sure you have **Python 3.7+** installed on your system. You can verify this by running:
```bash
python --version
```

### 1. Clone or Extract the Project
Navigate to the directory containing the project files:
```bash
cd "GitHub Repository Analyzer"
```

### 2. Set Up a Virtual Environment (Recommended)
It is best practice to run Python CLI tools inside a virtual environment to avoid dependency conflicts.

**On Windows:**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

**On macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install the required libraries listed in `requirements.txt`:
```bash
pip install -r requirements.txt
```

---

## Usage

Run the program by executing `main.py` and passing the target GitHub username as a positional argument.

### Standard Command
```bash
python main.py <github_username>
```

#### Example:
```bash
python main.py octocat
```

### Authenticated Command (To Avoid Rate Limiting)
GitHub limits unauthenticated API requests to **60 requests per hour** per IP address. If you hit this limit, or if you want to query large profiles with many repositories, you can provide a GitHub Personal Access Token (PAT) via the `--token` or `-t` flag:

```bash
python main.py <github_username> --token <your_github_token>
```

Alternatively, you can set the `GITHUB_TOKEN` environment variable, and the tool will automatically detect and use it:

**On Windows (PowerShell):**
```powershell
$env:GITHUB_TOKEN="your_github_token"
python main.py <github_username>
```

**On macOS / Linux:**
```bash
export GITHUB_TOKEN="your_github_token"
python main.py <github_username>
```

---

## Project Structure

```
GitHub Repository Analyzer/
│
├── api.py           # GitHub REST API interaction class with pagination and error handling
├── utils.py         # Data aggregation algorithms and CLI ANSI coloring helper classes
├── main.py          # Entry point, argument parsing, output formatting, and terminal configuration
├── requirements.txt # External python dependency definition
├── README.md        # Project setup and documentation (this file)
└── ANSWERS.md       # Technical assessment questions and answers
```
