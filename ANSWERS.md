# Technical Assessment Answers

This document contains detailed answers to the assessment questions.

---

## 1. How to Run

### Setup Commands (Fresh Machine)

1. **Verify Python Installation** (Ensure Python 3.7+ is installed):
   ```bash
   python --version
   ```

2. **Navigate to the Project Directory**:
   ```bash
   cd "GitHub Repository Analyzer"
   ```

3. **Create and Activate a Virtual Environment**:
   - **Windows (PowerShell):**
     ```powershell
     python -m venv venv
     .\venv\Scripts\activate
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

4. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Execution Commands

To analyze a user (e.g., `octocat`):
```bash
python main.py octocat
```

To run with an authenticated token (to avoid rate limits):
```bash
python main.py octocat --token <your_personal_access_token>
```

---

## 2. Stack Choice

- **Why Python?**
  Python was selected because it is highly readable, cross-platform, and ideal for quick script-based utilities. Python's standard library (with `argparse` for parsing, `collections.Counter` for calculations, and `sys`/`os` modules) provides rich capabilities out of the box, reducing the need for heavy boilerplate code. The external `requests` library is the gold standard for clean HTTP interactions in Python.
  
- **What is a worse alternative and why?**
  **C++** would be a significantly worse alternative. In C++, there is no standard library support for HTTP requests or JSON parsing. Developers must manually link heavy external libraries like `libcurl` and `nlohmann/json`, configure complex build steps (e.g., CMake), and handle manual memory management. This introduces a high risk of memory leaks and compile-time issues for a relatively simple REST client application.
  Alternatively, a pure **Bash** script would also be worse because parsing JSON securely and robustly with tools like `jq` is fragile, and handling exceptions (like network failures or token authentication options) quickly becomes unreadable and hard to maintain across operating systems.

---

## 3. One Real Edge Case

- **The Edge Case:** Windows console emoji rendering crash (`UnicodeEncodeError`).
- **File Name:** `main.py`
- **Line Numbers:** Lines 13 to 21 (where `configure_encoding` is defined) and Line 24 (where it is invoked in `main`).
- **What breaks without it?**
  By default, Windows command prompt (`cmd.exe`) and PowerShell consoles run under legacy regional codepages (such as CP1252 or OEM codepages). When Python attempts to print Unicode emojis (like the star `⭐` or language symbol `🔤`) to stdout in these environments, it throws a fatal `UnicodeEncodeError`:
  `'charmap' codec can't encode character '\u2b50' in position 0: character maps to <undefined>`
  Without this handler, the program crashes immediately during runtime, causing the application to fail to deliver any results. Reconfiguring standard outputs to use UTF-8 prevents this crash, ensuring a clean, colored CLI experience across all operating systems.

---

## 4. AI Usage

- **What was asked:**
  *"Write a Python script that uses requests to call the GitHub API and fetch a user's repositories, then find the most starred repository, the primary language, and the top 5 repositories sorted by stars."*

- **What was generated:**
  A basic single-file script that made one `GET` request to `https://api.github.com/users/{username}/repos`, performed standard dict queries, and printed the values directly. It did not use parameters, did not set a custom user-agent, did not support pagination, did not handle API errors gracefully (just raw tracebacks), and assumed perfect network conditions.

- **What was modified and why:**
  1. **Architecture Separation:** Split into `main.py` (CLI / Entrypoint), `api.py` (API Client), and `utils.py` (Data analytics and presentation logic) to make the code maintainable, modular, and easy to test.
  2. **Pagination Support (`api.py` lines 86-121):** The AI-generated code only fetched 30 repos (GitHub's default page size). I added a loop that checks the response `Link` headers to traverse and fetch all pages, ensuring accuracy for accounts with more than 30 repositories.
  3. **Custom Exceptions (`api.py` lines 5-18):** Replaced standard assertions and raw HTTP crashes with explicit exception classes (`UserNotFoundError`, `RateLimitExceededError`, `NetworkError`) so the CLI prints user-friendly error messages rather than raw tracebacks.
  4. **User-Agent Header Inclusion (`api.py` line 34):** Added custom request headers since GitHub's API blocks requests without a valid `User-Agent`.
  5. **Windows Terminal Fix (`main.py` lines 13-21):** Implemented stream reconfiguration to handle encoding bugs on Windows platforms.

---

## 5. Honest Gap

- **The Weakness:** GitHub API Rate Limiting for unauthenticated CLI requests.
- **How to improve it:**
  Unauthenticated requests are limited by GitHub to 60 requests per hour. Since our tool needs to query both the user profile (`/users/{username}`) and all repository pages (`/users/{username}/repos`), analyzing a single user with many repositories can consume multiple requests. A user can run out of requests quickly in a single session.
  With more time, I would implement a local **caching mechanism** (using `sqlite3` or a flat file cache stored in the user's home directory under `.github_analyzer/cache.json`). The cache would store retrieved profile and repository data alongside an `ETag` or `Last-Modified` timestamp. On subsequent calls, we would send conditional requests using `If-None-Match` or `If-Modified-Since` headers. This would return `304 Not Modified` responses, which do not count against the rate limit, drastically increasing performance and efficiency.
