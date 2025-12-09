import requests
from functools import wraps


def api_logger(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] Calling: {func.__name__}")
        result = func(*args, **kwargs)
        print(f"[LOG] Completed: {func.__name__}\n")
        return result
    return wrapper



class GitHubUserAnalyzer:
    def __init__(self, username):
        self.username = username
        self.base_url = f"https://api.github.com/users/{username}"
        self.headers = {
            "User-Agent": "GitHub-User-Analyzer",
            "Accept": "application/vnd.github+json"
        }

    @api_logger
    def get_user_info(self):
        """Fetch general user info: name, followers, public repos."""
        response = requests.get(self.base_url, headers=self.headers)
        response.raise_for_status()
        data = response.json()

        return {
            "name": data.get("name"),
            "login": data.get("login"),
            "followers": data.get("followers"),
            "public_repos": data.get("public_repos")
        }

    @api_logger
    def get_repos(self):
        """Fetch list of public repositories."""
        url = self.base_url + "/repos"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()

    @api_logger
    def get_languages_used(self):
        """Return a dictionary of languages used across all repos."""
        repos = self.get_repos()
        languages = {}

        for repo in repos:
            lang = repo.get("language")
            if lang:
                languages[lang] = languages.get(lang, 0) + 1

        return languages

    def analyze(self):
        """Main method to run all analyses and return a summary."""
        user_info = self.get_user_info()
        languages = self.get_languages_used()

        return {
            "User Info": user_info,
            "Languages Used": languages,
        }


if __name__ == "__main__":
    username = input("Enter GitHub username: ")
    analyzer = GitHubUserAnalyzer(username)

    try:
        result = analyzer.analyze()
        print("\n===== GitHub User Analysis =====")
        print("User Info:")
        for key, value in result["User Info"].items():
            print(f"  {key}: {value}")

        print("\nLanguages Used:")
        for lang, count in result["Languages Used"].items():
            print(f"  {lang}: {count}")

    except requests.exceptions.HTTPError as e:
        print(f"Error fetching data: {e}")
