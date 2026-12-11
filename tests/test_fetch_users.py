import httpx2
import pytest

from fetch_users import USERS_URL, fetch_users

SAMPLE_USER = {
    "id": 1,
    "name": "Leanne Graham",
    "email": "sincere@april.biz",
    "company": {"name": "Romaguera-Crona"},
}


def make_client(handler):
    return httpx2.Client(transport=httpx2.MockTransport(handler))


def test_fetch_users_returns_parsed_list():
    def handler(request):
        assert str(request.url) == USERS_URL
        return httpx2.Response(200, json=[SAMPLE_USER])

    users = fetch_users(make_client(handler))
    assert users == [SAMPLE_USER]


def test_fetch_users_raises_on_http_error():
    def handler(request):
        return httpx2.Response(500)

    with pytest.raises(httpx2.HTTPStatusError):
        fetch_users(make_client(handler))
