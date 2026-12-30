import os
from typing import Annotated

import httpx2
from mcp.server import MCPServer
from mcp.types import ToolAnnotations
from pydantic import Field

mcp = MCPServer("paper-guide")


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
    topic: str,
    limit: Annotated[int, Field(ge=1, le=25)] = 10,
) -> list[dict]:
    """Search for research papers about a topic."""
    response = httpx2.get(
        "https://api.openalex.org/works",
        params={
            "search": topic,
            "per_page": limit,
            "select": "id,title,publication_year,cited_by_count",
        },
        headers={"Authorization": f"Bearer {os.environ['OPENALEX_API_KEY'].strip()}"},
    )
    response.raise_for_status()
    return [shorten_paper(paper) for paper in response.json()["results"]]


def main() -> None:
    mcp.run()
