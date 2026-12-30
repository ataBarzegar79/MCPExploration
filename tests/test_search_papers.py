import asyncio
import json

import httpx2
from mcp import Client

from paper_guide.server import mcp


async def call_search(arguments):
    """Call search_papers the way an AI app does, through a client."""
    async with Client(mcp) as client:
        return await client.call_tool("search_papers", arguments)


def fake_openalex(monkeypatch, papers):
    """Make OpenAlex answer with these papers, without internet or a key."""

    def fake_get(url, **kwargs):
        return httpx2.Response(200, json={"results": papers}, request=httpx2.Request("GET", url))

    monkeypatch.setenv("OPENALEX_API_KEY", "fake-key")
    monkeypatch.setattr(httpx2, "get", fake_get)


def search(monkeypatch, papers):
    fake_openalex(monkeypatch, papers)
    result = asyncio.run(call_search({"topic": "anything"}))
    assert not result.is_error
    return [json.loads(block.text) for block in result.content]


def test_returns_only_the_four_fields(monkeypatch):
    raw = {
        "id": "https://openalex.org/W1",
        "title": "A paper",
        "publication_year": 2020,
        "cited_by_count": 7,
        "language": "en",
        "authorships": ["a lot of text"],
    }

    assert search(monkeypatch, [raw]) == [
        {"id": "https://openalex.org/W1", "title": "A paper", "year": 2020, "citations": 7}
    ]


def test_missing_title_becomes_none(monkeypatch):
    raw = {"id": "https://openalex.org/W2", "publication_year": 2020, "cited_by_count": 7}

    assert search(monkeypatch, [raw])[0]["title"] is None


def test_limit_99_is_refused(monkeypatch):
    fake_openalex(monkeypatch, [])

    result = asyncio.run(call_search({"topic": "anything", "limit": 99}))

    assert result.is_error
    assert "less than or equal to 25" in result.content[0].text
