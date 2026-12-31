# SourceMind AI

[![CI](https://github.com/marcoaurelioleal-AI/SourceMind-AI/actions/workflows/ci.yml/badge.svg)](https://github.com/marcoaurelioleal-AI/SourceMind-AI/actions/workflows/ci.yml)

Faça uma pergunta sobre os documentos cadastrados e confira os trechos que sustentam a resposta. O SourceMind registra o histórico das consultas e o feedback de quem lê.

[Como rodar com Docker](#como-rodar-com-docker) · [Pipeline RAG](#pipeline-rag) · [Testes](#testes) · [Telas](#telas)

## Sobre o Projeto

SourceMind AI é uma plataforma full stack de AI Engineering para ingestão de PDFs internos e consulta via RAG. O sistema extrai texto, cria chunks, gera embeddings, busca trechos relevantes em PostgreSQL com pgvector e usa um provider LLM configurável para responder com fontes.

Repositório: [marcoaurelioleal-AI/SourceMind-AI](https://github.com/marcoaurelioleal-AI/SourceMind-AI)

## Problema Que Resolve

Empresas acumulam políticas, contratos, manuais e documentos operacionais em PDFs difíceis de consultar. Um chat simples com PDF não basta para uso real: é preciso rastrear fontes, registrar perguntas, coletar feedback, medir qualidade e manter a arquitetura pronta para evolução.

## Solução Proposta

O SourceMind AI centraliza upload, processamento, recuperação semântica, resposta fundamentada, histórico e métricas em uma aplicação SaaS com backend FastAPI, frontend React, banco relacional e busca vetorial.

## O Que É RAG

RAG, ou Retrieval-Augmented Generation, combina recuperação de informação com geração por LLM. Antes de responder, o sistema busca trechos relevantes no banco vetorial e envia esse contexto ao modelo. Isso reduz alucinação e permite mostrar as fontes usadas.

## Por Que Este Projeto É Voltado Para AI Engineering

- Separação clara entre rotas, schemas, repositories e services.
- Providers de IA intercambiáveis: Gemini, OpenAI e Mock.
- Persistência relacional para usuários, documentos, perguntas, fontes, feedback e métricas.
- Busca vetorial com PostgreSQL e pgvector.
- Guardrails de prompt para respostas fundamentadas.
- Docker Compose para execução reprodutível.
- Testes automatizados e CI.

## Arquitetura

```text
React/Vite Frontend
        |
        v
FastAPI API -> Services -> Repositories -> PostgreSQL + pgvector
        |
        v
LLM Provider Factory -> Gemini / OpenAI / Mock
```

Camadas principais:

- `app/api/routes`: endpoints HTTP.
- `app/schemas`: contratos Pydantic v2.
- `app/services`: regras de negócio, RAG, chunking, embeddings e métricas.
- `app/repositories`: acesso a dados com SQLAlchemy 2.0.
- `frontend/src`: interface React com TypeScript e Tailwind.

## Pipeline RAG

1. Upload de PDF.
2. Extração de texto por página com PyMuPDF.
3. Chunking com tamanho e overlap configuráveis.
4. Geração de embeddings pelo provider ativo.
5. Persistência dos chunks com pgvector.
6. Embedding da pergunta.
7. Recuperação dos chunks mais similares.
8. Montagem do prompt com guardrails.
9. Geração da resposta.
10. Registro de pergunta, fontes e métricas.

## Tecnologias Utilizadas

Backend:

- Python 3.12+
- FastAPI
- SQLAlchemy 2.0
- Alembic
- Pydantic v2
- PostgreSQL
- pgvector
- PyMuPDF
- Pytest

IA:

- Google GenAI SDK
- OpenAI SDK
- MockProvider determinístico

Frontend:

- React
- Vite
- TypeScript
- Tailwind CSS
- Axios
- Lucide React
- Recharts

Infra:

- Docker
- Docker Compose
- GitHub Actions

## Provedores de IA

Toda chamada de IA passa por `app/services/llm`.

- `LLM_PROVIDER=gemini`: usa Gemini como provider principal.
- `LLM_PROVIDER=openai`: usa OpenAI como provider opcional.
- `LLM_PROVIDER=mock`: roda sem chave externa, ideal para demo local e testes.
- Se Gemini/OpenAI forem selecionados sem chave, o sistema faz fallback seguro para MockProvider e registra aviso em log.

## Funcionalidades

- Registro e login com JWT.
- Perfis `admin`, `analyst` e `viewer`.
- Upload e processamento de PDF.
- Listagem de documentos e chunks.
- Perguntas RAG por documento.
- Respostas com fontes verificáveis.
- Histórico de perguntas.
- Feedback por resposta.
- Métricas agregadas de uso e qualidade.
- Dashboard React.
- Execução completa com Docker.

## Modelagem De Dados

Tabelas principais:

- `users`
- `documents`
- `document_chunks`
- `questions`
- `question_sources`
- `answer_feedback`
- `rag_metrics`

A migração Alembic inicial cria `CREATE EXTENSION IF NOT EXISTS vector;` para habilitar pgvector no PostgreSQL.

## Guardrails

O prompt do RAG instrui o assistente a:

- responder apenas com o contexto fornecido;
- declarar quando a resposta não estiver nos documentos;
- não inventar dados;
- não usar conhecimento externo;
- indicar fontes quando possível;
- explicar limitações quando os trechos forem insuficientes ou conflitantes.

Resposta segura padrão:

```text
Não encontrei essa informação nos documentos enviados.
```

## Métricas E Avaliação

O sistema acompanha:

- total de documentos;
- documentos processados;
- total de perguntas;
- taxa de feedback positivo;
- latência média;
- chunks médios recuperados;
- perguntas sem resposta;
- documentos mais consultados.

## Como rodar com Docker

```powershell
# Execute na raiz do repositório
docker compose up --build
```

Acesse:

- Frontend: http://localhost:5173
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/health

Se as portas padrão estiverem ocupadas:

```powershell
$env:API_PORT="8001"
$env:FRONTEND_PORT="5174"
docker compose up --build
```

Com essas portas:

- Frontend: http://localhost:5174
- API: http://localhost:8001

O Compose usa `LLM_PROVIDER=mock` por padrão, então o projeto roda sem Gemini ou OpenAI.

## Como Rodar Localmente

Backend:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --reload
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

## Variáveis De Ambiente

Use `.env.example` como referência. Principais variáveis:

- `DATABASE_URL`
- `SECRET_KEY`: obrigatório e forte em produção; não use o valor de exemplo fora do ambiente local.
- `ENVIRONMENT`: use `development`, `test` ou `production`.
- `ENABLE_DEMO_SEED`: controla criação de usuários demo; por padrão fica ativo em desenvolvimento e desativado em produção.
- `LLM_PROVIDER`
- `GEMINI_API_KEY`
- `OPENAI_API_KEY`
- `CHUNK_SIZE`
- `CHUNK_OVERLAP`
- `RETRIEVAL_TOP_K`
- `MAX_PDF_UPLOAD_SIZE_MB`: limite máximo de tamanho do PDF enviado.
- `MAX_PDF_PAGES`: limite máximo de páginas processadas por PDF.
- `MAX_DOCUMENT_CHUNKS`: limite máximo de chunks gerados por documento.
- `CORS_ORIGINS`

Nunca versionar `.env`.

## Endpoints Principais

Autenticação:

- `POST /auth/register`
- `POST /auth/login`
- `GET /users/me`

Documentos:

- `POST /documents/upload`
- `GET /documents`
- `GET /documents/{document_id}`
- `GET /documents/{document_id}/chunks`
- `DELETE /documents/{document_id}`

RAG:

- `POST /documents/{document_id}/ask`
- `GET /questions`
- `GET /questions/{question_id}`
- `GET /documents/{document_id}/questions`

Feedback e métricas:

- `POST /questions/{question_id}/feedback`
- `GET /questions/{question_id}/feedback`
- `GET /metrics/overview`
- `GET /metrics/rag`
- `GET /metrics/documents`

## Frontend React

O frontend inclui:

- login e registro;
- sidebar fixa;
- dashboard com cards e gráficos;
- tela de documentos com upload, status e chunks;
- chat RAG com fontes destacadas;
- histórico de perguntas;
- tela de métricas;
- tratamento amigável de erros de API.

## Testes

Backend:

```powershell
pytest
```

Frontend:

```powershell
cd frontend
npm run build
npm audit --audit-level=moderate
```

CI:

- backend compile + pytest;
- frontend npm audit + build;
- validação do Docker Compose.

## Telas

As telas abaixo mostram o SourceMind AI em funcionamento, desde o acesso inicial até a consulta inteligente com evidências verificáveis.

### Login

![Login do SourceMind AI](docs/screenshots/login.png)

### Dashboard

![Dashboard do SourceMind AI](docs/screenshots/painel.png)

### Documentos

![Gestão de documentos no SourceMind AI](docs/screenshots/documentos.png)

### Consulta Inteligente

![Consulta inteligente com evidências verificáveis](docs/screenshots/consulta.png)

### Histórico

![Histórico de perguntas e respostas](docs/screenshots/historico.png)

## Roadmap

- Upload de DOCX.
- Suporte a múltiplos documentos na mesma pergunta.
- Avaliação automática de groundedness.
- Observabilidade com logs estruturados.
- Deploy em cloud.
- CI/CD com deploy automatizado.
- Controle avançado de permissões.

## O Que Aprendi Construindo Este Projeto

Este projeto consolida práticas essenciais de AI Engineering em produção: separar provider de IA da regra de negócio, persistir fontes e métricas, validar respostas por contexto recuperado, criar fallback local sem API key e integrar backend, frontend, banco vetorial, testes e Docker em uma experiência demonstrável.
