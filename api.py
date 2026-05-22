import requests
from typing import Dict, List, Any, Optional

class GitHubAPIError(Exception):
    """Base exception for all GitHub API related issues."""
    pass

class UserNotFoundError(GitHubAPIError):
    """Raised when the requested GitHub user does not exist (404)."""
    pass

class RateLimitExceededError(GitHubAPIError):
    """Raised when GitHub API rate limit is exceeded (403)."""
    pass

class NetworkError(GitHubAPIError):
    """Raised when network requests fail or time out."""
    pass

class GitHubClient:
    """A client to interact with the GitHub REST API securely and robustly."""
    
    BASE_URL = "https://api.github.com"
    TIMEOUT = 10.0  # seconds

    def __init__(self, token: Optional[str] = None):
        """
        Initialize the GitHub client.
        
        Args:
            token: Optional GitHub Personal Access Token to increase rate limits.
        """
        self.session = requests.Session()
        # GitHub API requires a User-Agent header. Without it, requests are rejected with 403.
        self.session.headers.update({
            "Accept": "application/vnd.github+json",
            "User-Agent": "GitHub-Repo-Analyzer-CLI-App"
        })
        if token:
            self.session.headers.update({"Authorization": f"token {token}"})

    def get_user_profile(self, username: str) -> Dict[str, Any]:
        """
        Fetch the user profile data.
        
        Args:
            username: The GitHub username to look up.
            
        Returns:
            Dict containing user profile data.
            
        Raises:
            UserNotFoundError: If the user does not exist.
            RateLimitExceededError: If the rate limit is hit.
            GitHubAPIError: For other HTTP error responses.
            NetworkError: For connection/timeout errors.
        """
        url = f"{self.BASE_URL}/users/{username}"
        try:
            response = self.session.get(url, timeout=self.TIMEOUT)
            
            if response.status_code == 404:
                raise UserNotFoundError(f"GitHub user '{username}' not found.")
            elif response.status_code == 403:
                # Typically rate limit limit is reached, check if X-RateLimit headers indicate this
                if "X-RateLimit-Remaining" in response.headers and response.headers["X-RateLimit-Remaining"] == "0":
                    raise RateLimitExceededError("GitHub API rate limit exceeded. Please try again later or provide a token.")
                raise GitHubAPIError(f"Access forbidden (403): {response.text}")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.Timeout as e:
            raise NetworkError(f"Request timed out while connecting to GitHub API: {e}")
        except requests.exceptions.ConnectionError as e:
            raise NetworkError(f"Failed to connect to GitHub API network: {e}")
        except requests.exceptions.RequestException as e:
            raise GitHubAPIError(f"HTTP request failed: {e}")

    def get_user_repositories(self, username: str) -> List[Dict[str, Any]]:
        """
        Fetch all public repositories for the given username, handling pagination.
        
        Args:
            username: The GitHub username.
            
        Returns:
            List of repository dict objects.
            
        Raises:
            GitHubAPIError, UserNotFoundError, RateLimitExceededError, NetworkError.
        """
        # API endpoint for listing user repos: GET /users/{username}/repos
        # We handle pagination by checking the 'Link' header or fetching until an empty page.
        url = f"{self.BASE_URL}/users/{username}/repos"
        repos: List[Dict[str, Any]] = []
        page = 1
        per_page = 100  # Max repositories per page allowed by GitHub API
        
        while True:
            params = {
                "page": page,
                "per_page": per_page
            }
            try:
                response = self.session.get(url, params=params, timeout=self.TIMEOUT)
                
                if response.status_code == 404:
                    raise UserNotFoundError(f"GitHub user '{username}' repositories not found.")
                elif response.status_code == 403:
                    if "X-RateLimit-Remaining" in response.headers and response.headers["X-RateLimit-Remaining"] == "0":
                        raise RateLimitExceededError("GitHub API rate limit exceeded. Please try again later.")
                    raise GitHubAPIError(f"Access forbidden (403): {response.text}")
                
                response.raise_for_status()
                page_data = response.json()
                
                if not page_data:
                    break
                
                repos.extend(page_data)
                
                # Check link header to see if there is a 'next' page
                link_header = response.headers.get("Link", "")
                if 'rel="next"' not in link_header:
                    break
                
                page += 1
                
            except requests.exceptions.Timeout as e:
                raise NetworkError(f"Request timed out while fetching repositories: {e}")
            except requests.exceptions.ConnectionError as e:
                raise NetworkError(f"Connection failure while fetching repositories: {e}")
            except requests.exceptions.RequestException as e:
                raise GitHubAPIError(f"Error fetching repositories: {e}")
                
        return repos
