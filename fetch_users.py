"""Fetch users from the JSONPlaceholder public REST API."""

import httpx2

USERS_URL = "https://jsonplaceholder.typicode.com/users"


def fetch_users(client: httpx2.Client | None = None) -> list[dict]:
    http = client or httpx2.Client(timeout=10.0)
    try:
        response = http.get(USERS_URL)
        response.raise_for_status()
        return response.json()
    finally:
        if client is None:
            http.close()


def main() -> None:
    users = fetch_users()
    print(f"{len(users)} users from {USERS_URL}\n")
    for user in users:
        company = user.get("company", {}).get("name", "")
        print(f"{user['id']:>2}. {user['name']} <{user['email']}> — {company}")


if __name__ == "__main__":
    main()
