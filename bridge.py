import os
import sys
import json
import asyncio
from typing import List, Dict, Any
from graphiti_core import Graphiti
from graphiti_core.driver.kuzu_driver import KuzuDriver
from graphiti_core.llm_client.gemini_client import GeminiClient, LLMConfig
from graphiti_core.embedder.gemini import GeminiEmbedder, GeminiEmbedderConfig
from graphiti_core.cross_encoder.gemini_reranker_client import GeminiRerankerClient

# Configuration
DB_PATH = os.getenv("GRAPHITI_DB_PATH", "./graph/memory.db")
API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("Error: GEMINI_API_KEY environment variable not set.")
    sys.exit(1)

async def get_graphiti():
    driver = KuzuDriver(db=DB_PATH)
    
    llm_config = LLMConfig(
        api_key=API_KEY,
        model="gemini-2.5-flash"
    )
    
    llm_client = GeminiClient(config=llm_config)
    
    embedder = GeminiEmbedder(
        config=GeminiEmbedderConfig(
            api_key=API_KEY,
            embedding_model="gemini-embedding-001"
        )
    )
    
    cross_encoder = GeminiRerankerClient(config=llm_config)
    
    return Graphiti(
        graph_driver=driver,
        llm_client=llm_client,
        embedder=embedder,
        cross_encoder=cross_encoder
    )

from datetime import datetime, timezone

async def ingest(text: str):
    graphiti = await get_graphiti()
    
    # Manually initialize Kuzu FTS indices as the driver currently has a no-op for this
    print("Ensuring FTS indices exist...")
    fts_queries = [
        "CALL CREATE_FTS_INDEX('Episodic', 'episode_content', ['content', 'source', 'source_description']);",
        "CALL CREATE_FTS_INDEX('Entity', 'node_name_and_summary', ['name', 'summary']);",
        "CALL CREATE_FTS_INDEX('Community', 'community_name', ['name']);",
        "CALL CREATE_FTS_INDEX('RelatesToNode_', 'edge_name_and_fact', ['name', 'fact']);",
    ]
    for q in fts_queries:
        try:
            await graphiti.driver.execute_query(q)
        except Exception as e:
            # If they already exist, Kuzu might throw an error, which we can ignore
            if "already exists" in str(e):
                continue
            print(f"Index creation warning: {e}")

    # Add episode
    print(f"Ingesting: {text[:50]}...")
    await graphiti.add_episode(
        name="workspace_interaction",
        episode_body=text,
        source_description="Gemini CLI Session",
        reference_time=datetime.now(timezone.utc)
    )
    print("Ingestion complete.")

async def search(query: str):
    graphiti = await get_graphiti()
    results = await graphiti.search(query)
    
    # Process results into a readable format
    formatted = []
    for res in results:
        formatted.append({
            "fact": res.fact,
            "valid_at": res.valid_at.isoformat() if res.valid_at else None
        })
    
    print(json.dumps(formatted, indent=2))

async def main():
    if len(sys.argv) < 2:
        print("Usage: bridge.py <command> <data>")
        return

    command = sys.argv[1]
    data = " ".join(sys.argv[2:])

    if command == "ingest":
        await ingest(data)
    elif command == "search":
        await search(data)
    else:
        print(f"Unknown command: {command}")

if __name__ == "__main__":
    asyncio.run(main())
