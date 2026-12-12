from mcp.server.mcpserver import MCPServer

from rag.retriever import Retriever
from rag.vector_store import VectorStore


server = MCPServer(
    name="corporate-knowledge-server",
    version="1.0.0",
    instructions=(
        "Servidor MCP para consulta à base de conhecimento corporativa. "
        "Utilize as ferramentas disponíveis para pesquisar documentos."
    )
)


@server.tool(
    name="search_knowledge_base",
    description=(
        "Pesquisa informações na base de conhecimento corporativa "
        "e retorna os trechos relevantes com suas fontes."
    )
)
def search_knowledge_base(
    query: str,
    limit: int = 3
) -> list[dict]:

    if not query.strip():
        raise ValueError("A consulta não pode ser vazia.")

    if not 1 <= limit <= 10:
        raise ValueError("O limite deve estar entre 1 e 10.")

    return Retriever().retrieve(
        query=query,
        limit=limit
    )


@server.tool(
    name="list_knowledge_sources",
    description=(
        "Lista os documentos disponíveis na base de conhecimento corporativa."
    )
)
def list_knowledge_sources() -> list[str]:

    vector_store = VectorStore()
    response = vector_store.client.scroll(
        collection_name=vector_store.COLLECTION_NAME,
        limit=1000,
        with_payload=["source"],
        with_vectors=False
    )

    return sorted({
        point.payload["source"]
        for point in response[0]
        if point.payload and point.payload.get("source")
    })


if __name__ == "__main__":
    server.run(transport="stdio")
