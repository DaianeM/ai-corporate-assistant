# Corporate AI Assistant

Assistente corporativo Full Stack com Inteligência Artificial, desenvolvido para permitir que usuários consultem documentos internos por meio de conversas em linguagem natural.

A aplicação utiliza **Retrieval-Augmented Generation (RAG)** para recuperar informações de uma base de conhecimento e fornecer contexto ao modelo de linguagem. O fluxo de geração é orquestrado com LangGraph, enquanto ferramentas de consulta são disponibilizadas ao Google Gemini por meio do Model Context Protocol (MCP).

O projeto integra API, persistência de dados, recuperação vetorial, integração com LLMs, autenticação e interface web.

## Demonstração da aplicação

As capturas de tela da aplicação estão disponíveis em `docs/screenshots/`, incluindo as telas de login, cadastro, interface principal e consulta com RAG.

## Funcionalidades

- Cadastro, login e autenticação com JWT.
- Hash de senhas utilizando Argon2.
- Isolamento de conversas por usuário autenticado.
- Criação, listagem e histórico de conversas.
- Interface de chat com React e TypeScript.
- Restauração de sessão e gerenciamento de autenticação.
- Consulta a documentos corporativos por linguagem natural.
- Processamento e divisão de documentos em chunks.
- Geração de embeddings com Google Gemini.
- Armazenamento e recuperação vetorial com Qdrant.
- Orquestração do fluxo de resposta com LangGraph.
- Integração de ferramentas via MCP.
- Respostas estruturadas e tratamento de perguntas sem informações disponíveis na base documental.

## Arquitetura e tecnologias

### Frontend
- React 19
- TypeScript
- Vite
- Tailwind CSS
- React Router
- Axios
- Lucide React
- Vitest

### Backend e API
- Python 3.11
- FastAPI
- SQLAlchemy
- Alembic
- PostgreSQL
- Pydantic
- PyJWT
- Argon2

### Inteligência Artificial e RAG
- Google Gemini API
- Gemini Embeddings (`gemini-embedding-001`)
- Qdrant
- LangGraph
- Model Context Protocol (MCP)
- Busca semântica
- Chunking de documentos com sobreposição
- Recuperação de contexto documental

### Infraestrutura e qualidade
- Docker
- Docker Compose
- Pytest
- Vitest
- ESLint
- Git e GitHub

## Como a aplicação funciona

### Fluxo de conversação

1. O usuário envia uma mensagem pela interface React.
2. O frontend encaminha a solicitação à API FastAPI com o token de autenticação.
3. A API verifica se a conversa pertence ao usuário autenticado. Caso contrário, retorna erro 404 sem executar o fluxo de geração.
4. A API executa o grafo LangGraph, que encaminha os dados ao `AIService`.
5. O `AIService` inicializa o cliente Google Gemini e inicia um subprocesso Python com o servidor MCP, utilizando transporte stdio.
6. Após a inicialização da sessão MCP, o Gemini recebe acesso às ferramentas disponíveis por meio de `tools=[session]` e pode realizar chamadas automáticas de ferramentas, limitadas a cinco chamadas.
7. Quando necessário, o Gemini chama uma das ferramentas MCP:
   - `search_knowledge_base`: gera o embedding da consulta e recupera documentos relevantes no Qdrant.
   - `list_knowledge_sources`: consulta as fontes disponíveis na coleção vetorial.
8. O Gemini utiliza o contexto recuperado para produzir a resposta estruturada.
9. A resposta retorna pelo LangGraph à API, e as mensagens são persistidas no PostgreSQL.
10. O frontend apresenta o resultado ao usuário.

O LangGraph organiza o fluxo de geração. A comunicação com as ferramentas MCP ocorre dentro do `AIService`, e a decisão de utilizá-las é feita pelo Gemini.

### Pipeline de ingestão documental

A ingestão prepara os documentos para consulta:

1. Leitura do documento em UTF-8.
2. Divisão do conteúdo em chunks com sobreposição.
3. Geração de embeddings com Gemini.
4. Armazenamento dos vetores e metadados no Qdrant.
5. Recuperação semântica dos trechos relevantes durante as consultas.

A ingestão é executada separadamente e não acontece automaticamente na inicialização da API.

## Estrutura do projeto

```text
ai-corporate-assistant/
├── agents/
│   └── response_graph.py
├── exceptions/
├── knowledge_base/
│   └── politica_ferias.txt
├── mcp_server/
│   └── server.py
├── migrations/
├── models/
├── rag/
│   ├── ingestion.py
│   ├── document_loader.py
│   ├── chunking.py
│   ├── embeddings.py
│   ├── vector_store.py
│   └── retriever.py
├── schemas/
├── services/
│   ├── ai_service.py
│   ├── auth_service.py
│   ├── conversation_service.py
│   ├── security.py
│   └── token_service.py
├── tests/
├── frontend/
│   ├── public/
│   └── src/
│       ├── components/
│       ├── contexts/
│       ├── pages/
│       ├── services/
│       ├── types/
│       ├── App.tsx
│       └── main.tsx
├── api.py
├── database.py
├── dependencies.py
├── compose.yaml
├── Dockerfile
├── alembic.ini
├── requirements.txt
├── .env.example
└── README.md
```

## Pré-requisitos

- Python 3.11.
- Node.js e npm.
- Docker Desktop com Docker Compose.
- Chave de API do Google Gemini.

## Configuração e execução

### 1. Clonar o repositório

```bash
git clone https://github.com/DaianeM/ai-corporate-assistant.git
cd ai-corporate-assistant
```

### 2. Configurar o backend

Crie o arquivo de ambiente a partir do exemplo:

```bash
cp .env.example .env
```

Configure as variáveis:

```env
GEMINI_API_KEY=sua_chave_gemini
DATABASE_URL=
JWT_SECRET_KEY=seu_segredo_longo
CORS_ORIGINS=http://localhost:5173
QDRANT_URL=http://localhost:6333
POSTGRES_DB=corporate_assistant
POSTGRES_USER=postgres
POSTGRES_PASSWORD=sua_senha
```

O `DATABASE_URL` é montado automaticamente pelo Docker Compose a partir das variáveis do PostgreSQL, utilizando o hostname interno `db`.

Se executar a API diretamente no computador, fora do container, configure `DATABASE_URL` com o endereço de um PostgreSQL acessível pelo host.

Não compartilhe nem versione arquivos `.env` ou chaves de API.

### 3. Iniciar os serviços de backend

Na raiz do projeto:

```bash
docker compose up --build -d
```

O Docker Compose inicia:

- API FastAPI.
- PostgreSQL.
- Qdrant.

A inicialização da API executa as migrações do banco de dados com Alembic antes de iniciar o servidor Uvicorn.

### 4. Preparar a base de conhecimento

Com os serviços iniciados, no computador host e na raiz do projeto, ative o ambiente virtual. Com ele ativo, instale as dependências:

```bash
python -m pip install -r requirements.txt
```

Ainda com o ambiente virtual ativo, execute a ingestão:

```bash
python -c "from rag.ingestion import ingest_document; print(ingest_document('knowledge_base/politica_ferias.txt'))"
```

O comando utiliza a variável `GEMINI_API_KEY` do `.env` e se conecta ao Qdrant por `http://localhost:6333`.

Certifique-se de que `QDRANT_URL` esteja ausente ou configurada como `http://localhost:6333` no ambiente do computador host. O endereço `http://qdrant:6333` é válido somente dentro da rede Docker.

Esse comando processa o documento de exemplo, gera os embeddings e armazena os vetores na coleção `corporate_knowledge`.

A ingestão deve ser executada separadamente quando novos documentos precisarem ser adicionados à base.

### 5. Configurar e iniciar o frontend

Em outro terminal:

```bash
cd frontend
```

Crie o arquivo de ambiente:

```bash
cp .env.example .env
```

Configure a URL da API:

```env
VITE_API_URL=http://localhost:8000
```

Instale as dependências:

```bash
npm install
```

Inicie a interface:

```bash
npm run dev
```

O frontend estará disponível em:

http://localhost:5173

## Endpoints principais

| Método | Endpoint | Descrição |
|---|---|---|
| GET | `/health` | Verificação de saúde da API |
| POST | `/auth/register` | Cadastro de usuário |
| POST | `/auth/login` | Autenticação |
| GET | `/auth/me` | Usuário autenticado |
| POST | `/conversations` | Criar conversa |
| GET | `/conversations` | Listar conversas |
| POST | `/conversations/{conversation_id}/messages` | Enviar mensagem |
| GET | `/conversations/{conversation_id}/messages` | Consultar histórico |

Documentação interativa da API:

http://localhost:8000/docs

## Testes e qualidade

### Backend

Na raiz do projeto:

```bash
python -m pytest
```

### Frontend

Dentro da pasta `frontend`:

```bash
npm test
```

Verificação estática:

```bash
npm run lint
```

Verificação de tipos e build de produção:

```bash
npm run build
```

## Variáveis de ambiente

| Variável | Aplicação | Finalidade |
|---|---|---|
| `GEMINI_API_KEY` | Backend | Autenticação na API Gemini |
| `DATABASE_URL` | Backend | Conexão com PostgreSQL |
| `JWT_SECRET_KEY` | Backend | Assinatura dos tokens JWT |
| `CORS_ORIGINS` | Backend | Origens permitidas pela API |
| `QDRANT_URL` | Backend | Endereço do Qdrant |
| `POSTGRES_DB` | Docker | Nome do banco |
| `POSTGRES_USER` | Docker | Usuário do banco |
| `POSTGRES_PASSWORD` | Docker | Senha do banco |
| `VITE_API_URL` | Frontend | Endereço da API consumida pelo navegador |

## Decisões e limites atuais

- O PostgreSQL armazena usuários, conversas e mensagens.
- O Qdrant armazena os vetores e metadados dos documentos.
- O Gemini é utilizado para embeddings e geração de respostas.
- O LangGraph organiza o fluxo de geração de respostas.
- O MCP disponibiliza ferramentas de consulta documental ao Gemini.
- A comunicação entre a API e o servidor MCP utiliza subprocesso e transporte stdio.
- O Gemini pode realizar chamadas automáticas às ferramentas disponibilizadas pela sessão MCP.
- A ingestão documental é uma operação separada da inicialização da API.
- O frontend é executado separadamente do Docker Compose atual.

## Próximas evoluções

- Implementação de busca híbrida.
- Reranking dos documentos recuperados.
- Observabilidade e avaliação de respostas com Langfuse.
- Evolução da estratégia de ingestão e gerenciamento de documentos.

## Status

Projeto Full Stack funcional em desenvolvimento contínuo, com autenticação, gerenciamento de conversas, interface web, pipeline RAG, recuperação vetorial, integração com Gemini, LangGraph e ferramentas MCP.

Desenvolvido como projeto de portfólio para demonstrar integração entre desenvolvimento Full Stack e aplicações de Inteligência Artificial.