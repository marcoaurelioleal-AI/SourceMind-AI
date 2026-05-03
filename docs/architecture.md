# Arquitetura do SourceMind AI

O SourceMind AI seguirá uma arquitetura em camadas para manter o projeto adequado a produção e fácil de evoluir.

## Camadas

- `api/routes`: endpoints FastAPI, validação HTTP e status codes.
- `schemas`: contratos Pydantic de entrada e saída.
- `services`: regras de negócio, pipeline RAG, documentos, chunking, embeddings e métricas.
- `repositories`: acesso ao banco via SQLAlchemy.
- `models`: entidades persistidas no PostgreSQL.
- `services/llm`: integração isolada com Gemini, OpenAI e Mock.

## Decisões da etapa 1

- Nenhuma rota chama provedores de IA diretamente.
- O modo mock é obrigatório para testes e demonstração local.
- A configuração fica centralizada em `Settings`.
- O health check já expõe o provider ativo para facilitar diagnóstico.

## Decisões da etapa 2

- SQLAlchemy 2.0 usa tipagem moderna com `Mapped[...]`.
- Alembic é a fonte de verdade para evolução de schema.
- A extensão `vector` é criada na migração inicial.
- O relacionamento entre documentos e chunks usa cascade para evitar chunks órfãos.
- Feedback e métricas ficam normalizados em tabelas próprias para permitir análise posterior.
- Seeds são idempotentes e marcados como credenciais de demonstração.

## Decisões da etapa 3

- O login usa JSON (`email` e `password`) para encaixar diretamente com o frontend React.
- O JWT usa `sub` como id do usuário e inclui `role` como claim auxiliar.
- A autenticação fica em dependências reutilizáveis para proteger as próximas rotas.
- O RBAC inicial permite declarar dependências por papel sem espalhar lógica nas rotas.
- O registro livre é mantido apenas para MVP/demo e documentado como ponto de hardening futuro.

## Decisões da etapa 4

- O upload de PDF passa por serviço de aplicação, não por lógica pesada na rota.
- A extração, chunking e embeddings ficam em serviços separados para facilitar testes e evolução.
- Chunks preservam `page_number` para sustentar fontes verificáveis nas próximas etapas.
- Embeddings são gerados pela abstração `LLMProvider`, mantendo Gemini/OpenAI/Mock isolados.
- Listagem respeita ownership: admin vê tudo; usuários comuns veem apenas seus documentos.

## Decisões da etapa 5

- O RAG é orquestrado por `RagService`, mantendo retrieval, prompt, LLM e persistência fora das rotas.
- A recuperação vetorial usa cosine distance do pgvector e converte distância em similaridade para a API.
- Perguntas, fontes e métricas são salvas no mesmo fluxo para permitir auditoria posterior.
- O prompt de guardrails fica centralizado e testável.
- Quando nenhum chunk é recuperado, a resposta segura é retornada sem chamar o LLM.

## Decisões da etapa 6

- Feedback humano fica separado de perguntas para permitir múltiplas avaliações e análises futuras.
- Métricas são calculadas em repositório próprio para evitar lógica SQL nas rotas.
- Endpoints de métricas exigem papel `admin` ou `analyst`.
- Agregações respeitam escopo: admin vê tudo; analyst vê seus próprios dados.
- A taxa positiva usa `is_helpful`, não apenas rating, para refletir julgamento explícito do usuário.

## Decisões da etapa 7

- O Docker Compose inclui `db`, `api` e `frontend`.
- O banco usa `pgvector/pgvector:pg16` e volume persistente.
- A API espera o healthcheck do banco antes de aplicar migrations.
- O container da API executa migrations e seed antes de iniciar o Uvicorn.
- O provider padrão no Compose é `mock`, permitindo demo local sem chaves externas.
- O frontend usa Vite em `0.0.0.0:5173` e recebe `VITE_API_URL` a partir da porta publicada da API.
- As portas `POSTGRES_PORT`, `API_PORT` e `FRONTEND_PORT` são configuráveis para evitar conflitos no ambiente local.
