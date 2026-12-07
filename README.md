# Corporate AI Assistant

API de um assistente corporativo inteligente, desenvolvida com Python e FastAPI, com integração a modelos de linguagem (LLMs), autenticação de usuários e persistência de conversas.

O projeto tem como objetivo desenvolver uma solução capaz de consultar documentos corporativos, recuperar informações relevantes, responder perguntas com base em fontes de conhecimento e executar tarefas por meio de agentes e ferramentas integradas.

## Objetivos do projeto

- Desenvolver uma aplicação Full Stack com integração de Inteligência Artificial.
- Implementar uma arquitetura RAG para consulta a documentos corporativos.
- Construir agentes capazes de executar tarefas utilizando ferramentas.
- Integrar modelos de linguagem e mecanismos de recuperação de informações.
- Implementar autenticação, autorização e gerenciamento de conversas.
- Aplicar práticas de testes, observabilidade e avaliação de aplicações com IA.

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
- Modelos de linguagem (LLMs)
- Prompt Engineering
- Structured Outputs
- Gerenciamento de contexto
- Tool Calling

### RAG e recuperação de informações
- LangChain
- Qdrant (banco de dados vetorial)
- Modelos de embeddings
- Busca semântica e híbrida
- Chunking e reranking

### Agentes e orquestração
- LangGraph
- Model Context Protocol (MCP)
- Agentes com ferramentas
- Orquestração de tarefas

### Frontend
- React
- TypeScript
- Vite

### Observabilidade e infraestrutura
- Langfuse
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
- Gerenciamento de conversas.
- Persistência de mensagens no PostgreSQL.
- Modelagem de dados com SQLAlchemy.
- Migrações de banco de dados com Alembic.
- Ambiente conteinerizado com Docker Compose.
- Estrutura inicial de carregamento e divisão de documentos para RAG.

### Planejadas
- Pipeline RAG com LangChain e Qdrant.
- Geração e armazenamento de embeddings.
- Recuperação semântica e híbrida.
- Reranking de documentos recuperados.
- Respostas fundamentadas em documentos corporativos.
- Agentes com LangGraph.
- Integração de ferramentas utilizando MCP.
- Interface web com React e TypeScript.
- Observabilidade e avaliação com Langfuse.

## Estrutura do projeto

```text
ai-corporate-assistant/
├── knowledge_base/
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
└── README.md
```

A estrutura poderá evoluir conforme a implementação dos módulos de RAG, agentes e frontend.

## Configuração e execução

### Pré-requisitos
- Python 3.11+
- Docker Desktop
- Docker Compose
- Chave de API do Google Gemini

### 1. Clonar o repositório

```bash
git clone <REPOSITORY_URL>
cd ai-corporate-assistant
```

### 2. Configurar as variáveis de ambiente

Crie um arquivo `.env` com base no exemplo:

```bash
cp .env.example .env
```

Configure as variáveis necessárias, incluindo a chave de API do Google Gemini e as credenciais do banco de dados.

### 3. Iniciar a aplicação

```bash
docker compose up --build -d
```

O Docker Compose iniciará o PostgreSQL e a API, executando as migrações do banco de dados.

### 4. Acessar a documentação da API

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

## Testes

Execute os testes automatizados com:

```bash
pytest
```

## Status do projeto

Em desenvolvimento. Novas funcionalidades de recuperação de informações (RAG), agentes de IA e observabilidade serão implementadas progressivamente.