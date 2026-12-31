# Paper Guide

Getting into a new research topic is hard when you don't know which paper to open first. Paper Guide is a small MCP server that lets an AI app search [OpenAlex](https://openalex.org), a free index of research papers, and help you decide where to start.

It's early. There's one tool so far, `search_papers`: give it a topic and you get back up to 25 papers with their title, year and citation count. Reading lists and finding the papers everyone else cites come later. The [issues](https://github.com/ataBarzegar79/MCPExploration/issues) have the plan.

## Why an MCP server?

A script that calls the OpenAlex API would only help the person running it. A command line tool gets a bit further, but the AI has to be able to run commands, and most chat apps can't do that.

With MCP the server is written once, and any app that supports it can use the same tools. Once it's online, you'd only need the URL.

## Running it

You need [uv](https://docs.astral.sh/uv/) and an [OpenAlex API key](https://openalex.org/settings/api).

```
git clone https://github.com/ataBarzegar79/MCPExploration.git
cd MCPExploration
uv sync
cp .env.example .env
```

Put your key in `.env`, then:

```
uv run --env-file .env paper-guide
```

It will look like nothing happens. That's fine, it's waiting for an MCP client to connect.

To try the tools yourself without an AI app, open the server in the [MCP Inspector](https://github.com/modelcontextprotocol/inspector) (needs Node.js):

```
npx "@modelcontextprotocol/inspector" uv run --env-file .env paper-guide
```

## Using it from Claude Code

The setup is already in `.mcp.json`. Once your key is in `.env`, start `claude` in this folder and approve `paper-guide` when it asks. Then just ask about papers, you don't have to mention the tool:

> What are some important papers about retrieval-augmented generation?

There's also a short guide on how to read a paper. Type `@` and pick it to add it to your message.

If it can't connect, check that you have a `.env` file.

This is a small project and the goal is just to learn MCP.
