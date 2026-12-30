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
