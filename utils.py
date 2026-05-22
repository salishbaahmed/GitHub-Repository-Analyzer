from typing import List, Dict, Any, Tuple, Optional
from collections import Counter

def analyze_repositories(repos: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyze repository statistics to find key insights.
    
    Args:
        repos: A list of repository dictionaries from the GitHub API.
        
    Returns:
        A dictionary containing:
        - highest_starred: The repository dict with the most stars (or None).
        - primary_language: The most frequently used language (str or None) and its count.
        - top_5: A list of the top 5 repositories sorted by stars descending.
    """
    if not repos:
        return {
            "highest_starred": None,
            "primary_language": (None, 0),
            "top_5": []
        }
    
    # 1. Repository with the highest stars
    # In case of ties, we take the first one
    highest_starred = max(repos, key=lambda r: r.get("stargazers_count", 0))
    
    # 2. Most frequently used programming language
    # Filter out None/empty languages (since some repos might have no primary language set)
    languages = [r.get("language") for r in repos if r.get("language")]
    if languages:
        language_counter = Counter(languages)
        primary_language = language_counter.most_common(1)[0]  # Returns (language_name, count)
    else:
        primary_language = (None, 0)
        
    # 3. Top 5 repositories sorted by stars
    # Sort by stargazers_count descending, then by name alphabetically for consistency
    sorted_repos = sorted(
        repos, 
        key=lambda r: (-r.get("stargazers_count", 0), r.get("name", "").lower())
    )
    top_5 = sorted_repos[:5]
    
    return {
        "highest_starred": highest_starred,
        "primary_language": primary_language,
        "top_5": top_5
    }

class CLIFormatter:
    """Helper class to add ANSI colors and clean formatting to CLI output."""
    
    # ANSI escape codes for styling
    BLUE = "\033[94m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    BOLD = "\033[1m"
    UNDERLINE = "\033[4m"
    RESET = "\033[0m"

    @classmethod
    def header(cls, text: str) -> str:
        return f"{cls.BOLD}{cls.BLUE}=== {text} ==={cls.RESET}"

    @classmethod
    def success(cls, text: str) -> str:
        return f"{cls.GREEN}{text}{cls.RESET}"

    @classmethod
    def warning(cls, text: str) -> str:
        return f"{cls.YELLOW}{text}{cls.RESET}"

    @classmethod
    def error(cls, text: str) -> str:
        return f"{cls.RED}{cls.BOLD}Error: {text}{cls.RESET}"

    @classmethod
    def bold(cls, text: str) -> str:
        return f"{cls.BOLD}{text}{cls.RESET}"
        
    @classmethod
    def highlight(cls, text: str) -> str:
        return f"{cls.CYAN}{text}{cls.RESET}"
