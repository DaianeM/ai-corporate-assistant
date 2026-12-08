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

### RAG e recuperação de informações
- Qdrant (banco de dados vetorial)
- Gemini Embeddings
- Busca semântica
- Chunking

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
- Gerenciamento de conversas.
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

### Planejadas
- Busca híbrida.
- Reranking de documentos recuperados.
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

Configure as variáveis necessárias, incluindo a chave de API do Google Gemini, o segredo JWT e as credenciais do banco de dados.

### 3. Iniciar a aplicação

```bash
docker compose up --build -d
```

O Docker Compose iniciará o PostgreSQL, o Qdrant e a API, executando as migrações do banco de dados.

### 4. Acessar a documentação da API

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

## Testes

Execute os testes automatizados com:

```bash
python -m pytest
```

## Status do projeto

Em desenvolvimento. O projeto já conta com autenticação, gerenciamento de conversas e pipeline RAG integrado ao Google Gemini e Qdrant. Novas funcionalidades de recuperação de informações, agentes de IA, interface web e observabilidade serão implementadas progressivamente.