#!/usr/bin/env python3
"""
GitHub Repository Analyzer CLI Tool
Entry point of the application.
"""

import sys
import os
import argparse
from api import GitHubClient, GitHubAPIError, UserNotFoundError, RateLimitExceededError, NetworkError
from utils import analyze_repositories, CLIFormatter

def configure_encoding():
    """Adjust system stdout/stderr encoding on Windows to prevent UnicodeEncodeError with emojis."""
    if sys.platform == 'win32':
        try:
            # Python 3.7+ supports reconfigure on text streams
            sys.stdout.reconfigure(encoding='utf-8')
            sys.stderr.reconfigure(encoding='utf-8')
        except (AttributeError, IOError):
            pass

def main():
    configure_encoding()

    parser = argparse.ArgumentParser(
        description="GitHub Repository Analyzer - Fetch and analyze repository insights for a public GitHub user."
    )
    parser.add_argument(
        "username",
        help="The GitHub username to analyze."
    )
    parser.add_argument(
        "-t", "--token",
        help="Optional GitHub Personal Access Token to avoid rate limits.",
        default=os.environ.get("GITHUB_TOKEN")
    )
    
    # If no arguments are provided, print usage and exit
    if len(sys.argv) == 1:
        parser.print_help()
        sys.exit(1)
        
    args = parser.parse_args()
    username = args.username.strip()
    
    if not username:
        print(CLIFormatter.error("Username cannot be empty."), file=sys.stderr)
        sys.exit(1)

    print(CLIFormatter.bold(f"\nAnalyzing GitHub user: '{username}'...\n"))

    try:
        # Initialize GitHub client
        client = GitHubClient(token=args.token)
        
        # 1. Fetch user profile (validates user existence & gets metadata)
        profile = client.get_user_profile(username)
        display_name = profile.get("name") or username
        total_public_repos = profile.get("public_repos", 0)
        
        # Print general user info
        print(CLIFormatter.header(f"Profile: {display_name}"))
        print(f"Username:     {CLIFormatter.highlight(profile.get('login', ''))}")
        print(f"Public Repos: {CLIFormatter.highlight(str(total_public_repos))}")
        if profile.get("bio"):
            print(f"Bio:          {profile.get('bio')}")
        if profile.get("html_url"):
            print(f"GitHub URL:   {profile.get('html_url')}")
        print("-" * 50)

        # Handle case where user has no public repositories
        if total_public_repos == 0:
            print(CLIFormatter.warning(f"User '{username}' has 0 public repositories to analyze."))
            sys.exit(0)

        # 2. Fetch all public repositories (handling pagination)
        print(f"Fetching public repositories... (this might take a moment for large profiles)")
        repos = client.get_user_repositories(username)
        
        # 3. Analyze repositories
        insights = analyze_repositories(repos)
        
        highest_starred = insights["highest_starred"]
        primary_lang, lang_count = insights["primary_language"]
        top_5 = insights["top_5"]

        # Display Summary/Insights
        print(CLIFormatter.header("Repository Insights"))
        
        # Most Starred Repo
        if highest_starred:
            stars = highest_starred.get("stargazers_count", 0)
            repo_name = highest_starred.get("name", "")
            print(f"⭐ {CLIFormatter.bold('Highest Starred Repo:')} {CLIFormatter.highlight(repo_name)} ({stars} stars)")
        else:
            print(f"⭐ {CLIFormatter.bold('Highest Starred Repo:')} None")
            
        # Most Common Language
        if primary_lang:
            pct = (lang_count / len(repos)) * 100
            print(f"🔤 {CLIFormatter.bold('Most Used Language:')}   {CLIFormatter.highlight(primary_lang)} "
                  f"(in {lang_count}/{len(repos)} repos, ~{pct:.1f}%)")
        else:
            print(f"🔤 {CLIFormatter.bold('Most Used Language:')}   None (No languages detected)")
            
        print("-" * 50)

        # Display Top 5 Repositories
        print(CLIFormatter.header("Top 5 Repositories by Star Count"))
        if not top_5:
            print("No public repositories available.")
        else:
            for idx, repo in enumerate(top_5, 1):
                name = repo.get("name", "N/A")
                stars = repo.get("stargazers_count", 0)
                lang = repo.get("language") or "No language"
                desc = repo.get("description") or "No description provided."
                # Limit description length for neatness
                if len(desc) > 80:
                    desc = desc[:77] + "..."
                url = repo.get("html_url", "")
                
                print(f"{idx}. {CLIFormatter.success(name)} ({stars} ⭐) | {lang}")
                print(f"   Description: {desc}")
                print(f"   URL:         {url}")
                print()

    except UserNotFoundError as e:
        print(CLIFormatter.error(str(e)), file=sys.stderr)
        print("Please verify if the GitHub username is correct.", file=sys.stderr)
        sys.exit(1)
        
    except RateLimitExceededError as e:
        print(CLIFormatter.error(str(e)), file=sys.stderr)
        print("\nTip: To authenticate and get 5000 requests/hr, pass a token:", file=sys.stderr)
        print("     python main.py <username> --token <your_github_token>", file=sys.stderr)
        sys.exit(1)
        
    except NetworkError as e:
        print(CLIFormatter.error(f"Network error: {e}"), file=sys.stderr)
        print("Please check your internet connection and try again.", file=sys.stderr)
        sys.exit(1)
        
    except GitHubAPIError as e:
        print(CLIFormatter.error(f"GitHub API Error: {e}"), file=sys.stderr)
        sys.exit(1)
        
    except Exception as e:
        print(CLIFormatter.error(f"An unexpected error occurred: {e}"), file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
