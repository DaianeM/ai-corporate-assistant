# Corporate AI Assistant

Assistente corporativo inteligente desenvolvido com Python, FastAPI e Google Gemini, com arquitetura RAG (*Retrieval-Augmented Generation*), orquestração com LangGraph e integração de ferramentas utilizando MCP (*Model Context Protocol*).

O projeto tem como objetivo permitir que colaboradores consultem informações de documentos corporativos em linguagem natural, recebendo respostas fundamentadas na base de conhecimento da organização.

## Objetivos do projeto

- Desenvolver uma aplicação Full Stack com integração de Inteligência Artificial.
- Implementar uma arquitetura RAG para consulta a documentos corporativos.
- Integrar modelos de linguagem a ferramentas utilizando MCP.
- Orquestrar fluxos de geração de respostas com LangGraph.
- Implementar autenticação, autorização e gerenciamento de conversas.
- Aplicar práticas de testes e organização de aplicações com IA.

## Arquitetura e tecnologias

### Backend e API
- Python 3.11
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL
- PyJWT
- Pydantic

### Inteligência Artificial e LLMs
- Google Gemini API
- Structured Outputs
- Prompt Engineering
- Gerenciamento de contexto e histórico de conversas

### RAG e recuperação de informações
- Qdrant (banco de dados vetorial)
- Gemini Embeddings (`gemini-embedding-001`)
- LangChain Core (representação de documentos)
- Busca semântica
- Chunking de documentos

### Orquestração e ferramentas
- LangGraph
- Model Context Protocol (MCP)
- Servidor MCP com transporte stdio
- Ferramentas de consulta e listagem de documentos

### Infraestrutura e testes
- Docker
- Docker Compose
- Pytest
- Git e GitHub

## Funcionalidades

### Implementadas
- API REST com FastAPI.
- Integração com Google Gemini.
- Respostas estruturadas com classificação de categorias.
- Cadastro e autenticação de usuários.
- Autorização com JWT.
- Criação de conversas e consulta ao histórico de mensagens.
- Persistência de mensagens no PostgreSQL.
- Modelagem de dados com SQLAlchemy.
- Migrações de banco de dados com Alembic.
- Ambiente conteinerizado com Docker Compose.
- Carregamento e divisão de documentos em chunks.
- Geração de embeddings com Gemini.
- Armazenamento e recuperação de vetores com Qdrant.
- Busca semântica com filtragem por score threshold.
- Integração do pipeline RAG à API.
- Respostas fundamentadas no contexto documental.
- Tratamento de perguntas sem informações disponíveis na base de conhecimento.
- Orquestração da geração de respostas com LangGraph.
- Servidor MCP integrado à aplicação.
- Ferramenta `search_knowledge_base` para consulta de documentos.
- Ferramenta `list_knowledge_sources` para listagem das fontes disponíveis.

### Planejadas
- Busca híbrida.
- Reranking de documentos recuperados.
- Interface web com React e TypeScript.
- Listagem e seleção de conversas na interface.
- Observabilidade e avaliação com Langfuse.

## Estrutura do projeto

```text
ai-corporate-assistant/
├── agents/
├── exceptions/
├── knowledge_base/
├── mcp_server/
├── migrations/
├── models/
├── rag/
├── schemas/
├── services/
├── tests/
├── api.py
├── database.py
├── dependencies.py
├── Dockerfile
├── compose.yaml
├── alembic.ini
├── requirements.txt
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```

## Configuração e execução

### Pré-requisitos
- Python 3.11+
- Docker Desktop
- Docker Compose
- Chave de API do Google Gemini

### 1. Clonar o repositório

```bash
git clone https://github.com/DaianeM/ai-corporate-assistant.git
cd ai-corporate-assistant
```

### 2. Configurar as variáveis de ambiente

Crie um arquivo `.env` com base no exemplo:

```bash
cp .env.example .env
```

Configure as variáveis necessárias:

```env
GEMINI_API_KEY=
DATABASE_URL=
JWT_SECRET_KEY=
POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=
```

Preencha os valores de acordo com seu ambiente. Não compartilhe nem versione o arquivo `.env`.

### 3. Iniciar a aplicação

```bash
docker compose up --build -d
```

O Docker Compose iniciará o PostgreSQL, o Qdrant e a API, executando as migrações do banco de dados na inicialização.

### 4. Acessar a API

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Health check: http://localhost:8000/health

## Testes

Execute os testes automatizados com:

```bash
python -m pytest
```

## Status do projeto

Em desenvolvimento.

O backend já conta com autenticação, gerenciamento de conversas, persistência de mensagens, pipeline RAG integrado ao Google Gemini e Qdrant, orquestração com LangGraph e ferramentas MCP.

A próxima etapa é desenvolver a interface web com React e TypeScript para completar a aplicação Full Stack.