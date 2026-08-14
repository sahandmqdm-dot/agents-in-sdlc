import responses
import pytest
from app.api.base_client import BaseAPIClient, APIResponseError

BASE = "https://api.test.local"

@responses.activate
def test_get_success():
    client = BaseAPIClient(base_url=BASE, retries=1, backoff_factor=0)
    responses.add(
        responses.GET,
        f"{BASE}/ping",
        json={"ok": True},
        status=200
    )
    data = client.get("/ping")
    assert data == {"ok": True}

@responses.activate
def test_get_500_raises():
    client = BaseAPIClient(base_url=BASE, retries=1, backoff_factor=0)
    responses.add(responses.GET, f"{BASE}/boom", status=500, body="server error")
    with pytest.raises(APIResponseError):
        client.get("/boom")
