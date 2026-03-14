# Graphiti Memory Engine Bridge

A lightweight temporal knowledge graph bridge for AI agents, powered by [Graphiti](https://github.com/getzep/graphiti), [KuzuDB](https://kuzudb.com/), and [Google Gemini](https://ai.google.dev/).

## Features
- **Temporal Memory:** Tracks facts and relationships as they evolve over time.
- **Embedded Graph:** Uses Kuzu for a serverless, local graph database experience.
- **Gemini-Native:** Optimized for Gemini 2.5 Flash and standard 2026 embeddings.
- **Episodic Ingestion:** Automatically extracts entities and relationships from raw text sessions.

## Installation

This project uses `uv` for ultra-fast Python package management.

```bash
uv init --app
uv add "graphiti-core[kuzu,google-genai]"
```

## Configuration

Set the following environment variables:
- `GEMINI_API_KEY`: Your Google AI API key.
- `GRAPHITI_DB_PATH` (Optional): Path to your Kuzu database file (defaults to `./graph/memory.db`).

## Usage

### Ingest an Episode
```bash
uv run bridge.py ingest "The user requested a Next.js 16 upgrade on March 14, 2026."
```

### Search Memory
```bash
uv run bridge.py search "Next.js upgrade"
```

## License
MIT
