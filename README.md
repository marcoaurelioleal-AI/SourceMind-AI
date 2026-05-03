# SourceMind AI

Plataforma RAG para consulta inteligente de documentos internos com respostas fundamentadas, fontes verificáveis e métricas de uso.

> O SourceMind AI foi desenvolvido para demonstrar como sistemas RAG podem ser construídos com foco em produção: recuperação de contexto, respostas fundamentadas, fontes verificáveis, feedback humano, métricas de qualidade e arquitetura backend escalável.

## Status do desenvolvimento

Este projeto está sendo construído por etapas. A etapa atual entrega a fundação do backend:

- FastAPI com health check.
- Configuração tipada por variáveis de ambiente.
- Logging centralizado.
- Abstração de provedores de IA.
- Provider principal Gemini, provider opcional OpenAI e MockProvider para demo local.
- SQLAlchemy 2.0, Alembic e migração inicial com PostgreSQL + pgvector.
- Modelos relacionais para usuários, documentos, chunks, perguntas, fontes, feedback e métricas RAG.
- Seed idempotente com credenciais de demonstração.
- Autenticação JWT com registro, login, usuário atual e base de permissões por papel.
- Upload de PDF, extração de texto, chunking com overlap e embeddings via provider ativo.
- Rotas para listar documentos, consultar detalhes, listar chunks e remover documentos.
- Perguntas RAG por documento com retrieval vetorial, fontes verificáveis e métricas de latência.
- Feedback humano por resposta e métricas agregadas de documentos/RAG.
- Testes iniciais de saúde da API e fallback do provider.

## Provedores de IA

O backend nunca chama Gemini ou OpenAI diretamente a partir das rotas. Toda integração passa pela camada `app/services/llm`.

- `LLM_PROVIDER=gemini`: usa Google GenAI SDK quando `GEMINI_API_KEY` estiver configurada.
- `LLM_PROVIDER=openai`: usa OpenAI SDK quando `OPENAI_API_KEY` estiver configurada.
- `LLM_PROVIDER=mock`: roda sem nenhuma chave de API.
- Se Gemini ou OpenAI forem selecionados sem chave, o sistema usa MockProvider com aviso no log.

## Como rodar a etapa atual

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Acesse:

- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/health

## Como rodar os testes

```bash
pytest
```

## Banco de dados

A migração inicial cria a extensão `vector` no PostgreSQL e as tabelas principais da plataforma:

- `users`
- `documents`
- `document_chunks`
- `questions`
- `question_sources`
- `answer_feedback`
- `rag_metrics`

Para aplicar a migração:

```bash
alembic upgrade head
```

Para criar usuários demo:

```bash
python -m app.db.seed
```

Credenciais de demonstração:

- `admin@sourcemind.ai` / `admin123`
- `analyst@sourcemind.ai` / `analyst123`
- `viewer@sourcemind.ai` / `viewer123`

Essas credenciais existem apenas para ambiente local e portfólio. Em produção, a criação de usuários deve exigir fluxo administrativo, rotação de senha e políticas de autenticação mais fortes.

## Como rodar com Docker

O Docker Compose sobe PostgreSQL com pgvector, API FastAPI e frontend React/Vite.

```bash
docker compose up --build
```

Se a porta `8000` já estiver ocupada na sua máquina:

```bash
$env:API_PORT="8001"
docker compose up --build
```

Se a porta `5173` já estiver ocupada:

```bash
$env:FRONTEND_PORT="5174"
docker compose up --build
```

O serviço `api` executa automaticamente:

```bash
alembic upgrade head
python -m app.db.seed
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Acesse:

- API: http://localhost:8000, ou a porta definida em `API_PORT`
- Swagger: http://localhost:8000/docs
- Health: http://localhost:8000/health
- Frontend: http://localhost:5173, ou a porta definida em `FRONTEND_PORT`
- PostgreSQL no host: `localhost:5433`, ou a porta definida em `POSTGRES_PORT`

Quando `API_PORT` for alterada, o frontend recebe `VITE_API_URL=http://localhost:<API_PORT>` automaticamente pelo `docker-compose.yml`.

Por padrão, o Compose usa `LLM_PROVIDER=mock`, então o backend sobe sem chave Gemini/OpenAI. Para testar Gemini, crie um `.env` próprio no futuro ou ajuste a variável `GEMINI_API_KEY` no serviço `api`.

Para parar os containers:

```bash
docker compose down
```

## Autenticação

Endpoints disponíveis nesta etapa:

- `POST /auth/register`
- `POST /auth/login`
- `GET /users/me`

O MVP permite registro livre para facilitar demonstração e testes. Em produção, esse fluxo deve exigir aprovação administrativa, verificação de e-mail, política de senha mais forte e rate limiting no login.

## Documentos

Endpoints disponíveis nesta etapa:

- `POST /documents/upload`
- `GET /documents`
- `GET /documents/{document_id}`
- `GET /documents/{document_id}/chunks`
- `DELETE /documents/{document_id}`

O upload aceita apenas PDF. O arquivo é extraído com PyMuPDF, dividido em chunks com overlap configurável e persistido com embeddings gerados pelo provider ativo. Em `LLM_PROVIDER=mock`, o fluxo roda sem chave externa.

## Perguntas RAG

Endpoints disponíveis nesta etapa:

- `POST /documents/{document_id}/ask`
- `GET /questions`
- `GET /questions/{question_id}`
- `GET /documents/{document_id}/questions`

O fluxo gera embedding da pergunta, recupera os chunks mais similares com pgvector, monta um prompt com guardrails, chama o provider ativo, salva pergunta, fontes e métrica RAG. Se nenhum contexto for recuperado, a resposta segura é: `Não encontrei essa informação nos documentos enviados.`

## Feedback e métricas

Endpoints disponíveis nesta etapa:

- `POST /questions/{question_id}/feedback`
- `GET /questions/{question_id}/feedback`
- `GET /metrics/overview`
- `GET /metrics/rag`
- `GET /metrics/documents`

As métricas são escopadas por permissão: admin enxerga a plataforma inteira; analyst enxerga seus próprios documentos e perguntas. Viewer não acessa os endpoints de métricas no MVP.

## Próximas etapas

1. Banco PostgreSQL, SQLAlchemy, pgvector e Alembic.
2. Autenticação JWT, usuários seed e permissões.
3. Upload de PDF, extração com PyMuPDF e chunking.
4. Embeddings, busca vetorial e pipeline RAG.
5. Feedback, métricas e histórico.
6. Frontend React com dashboard, documentos, chat, histórico e métricas.
7. Docker Compose completo.
