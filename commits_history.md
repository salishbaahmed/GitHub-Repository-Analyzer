# Suggested Commit History

Here is a recommended sequence of 5 semantic commits to reconstruct the development history of this project:

### Commit 1
- **Message:** `chore: initialize project and define dependencies`
- **Description:** Added `requirements.txt` containing the `requests` library dependency, and set up project folder structure.

### Commit 2
- **Message:** `feat: implement GitHub REST API client with pagination`
- **Description:** Created `api.py` with `GitHubClient` class. Added support for paginated repository collection, custom error handling for non-existent users (404), API rate-limiting (403), and query timeouts.

### Commit 3
- **Message:** `feat: implement repository analysis metrics and CLI styling`
- **Description:** Created `utils.py`. Implemented algorithms to find the highest-starred repository, primary coding language, and top 5 repositories. Added `CLIFormatter` class for terminal ANSI colors.

### Commit 4
- **Message:** `feat: build main entry point and fix Windows unicode terminal encoding`
- **Description:** Created `main.py` to parse CLI arguments. Added `configure_encoding` to intercept and fix emoji-rendering crashes (`UnicodeEncodeError`) on legacy Windows command prompts.

### Commit 5
- **Message:** `docs: add README instructions and assessment answers`
- **Description:** Created `README.md` and `ANSWERS.md` with complete details regarding project architecture, stack selection, edge case solutions, and installation guidelines.
