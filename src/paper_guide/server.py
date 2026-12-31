import os
from pathlib import Path
from typing import Annotated

import httpx2
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations
from pydantic import Field

mcp = MCPServer("paper-guide")

KEY_PROBLEM = (
    "OpenAlex needs a valid API key. Do not try again now. "
    "Tell the user to check OPENALEX_API_KEY in the .env file and restart the server."
)


def ask_openalex(params: dict) -> dict:
    """Get papers from OpenAlex, or say what went wrong and what to do next."""
    key = os.environ.get("OPENALEX_API_KEY", "").strip()
    if not key:
        raise ToolError(KEY_PROBLEM)

    try:
        response = httpx2.get(
            "https://api.openalex.org/works",
            params=params,
            headers={"Authorization": f"Bearer {key}"},
        )
    except httpx2.RequestError:
        raise ToolError(
            "Could not reach OpenAlex. "
            "Tell the user to check the internet connection or try again later."
        )

    if response.status_code in (401, 403):
        raise ToolError(KEY_PROBLEM)
    if response.status_code == 429:
        raise ToolError(
            "The OpenAlex usage limit is reached. Do not try again now. "
            "Tell the user to try again later. The daily limit resets once a day."
        )
    if response.status_code >= 500:
        raise ToolError("OpenAlex has a problem right now. Tell the user to try again later.")

    response.raise_for_status()
    return response.json()


def shorten_paper(paper: dict) -> dict:
    """Keep only the four fields we need."""
    return {
        "id": paper["id"],
        "title": paper.get("title"),
        "year": paper.get("publication_year"),
        "citations": paper.get("cited_by_count"),
    }


@mcp.tool(annotations=ToolAnnotations(read_only_hint=True))
def search_papers(
    topic: Annotated[
        str,
        Field(description="A few keywords or a paper title, not a full question or an author's name."),
    ],
    limit: Annotated[int, Field(ge=1, le=25, description="How many papers to return.")] = 10,
) -> list[dict]:
    """Search for research papers about a topic, most relevant first.

    Use this tool when someone wants papers to read or a place to start on a topic.
    Do not use it to find papers by an author: a name only finds papers that mention that person.
    It cannot sort or filter by date, so it can miss the newest papers.
    It returns each paper's ID, title, year and citation count, but no authors, abstract or text.
    """
    answer = ask_openalex(
        {
            "search": topic,
            "per_page": limit,
            "select": "id,title,publication_year,cited_by_count",
        }
    )
    return [shorten_paper(paper) for paper in answer["results"]]


@mcp.resource("guide://how-to-read-a-paper", mime_type="text/markdown")
def how_to_read_a_paper() -> str:
    """Short steps for reading a research paper, from a first look to a close read."""
    return Path(__file__).with_name("how_to_read_a_paper.md").read_text(encoding="utf-8")


def main() -> None:
    mcp.run()
