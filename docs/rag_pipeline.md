# Pipeline RAG

O pipeline RAG será implementado progressivamente nas próximas etapas.

## Fluxo planejado

1. Upload do PDF. Implementado.
2. Extração de texto por página com PyMuPDF. Implementado.
3. Chunking com overlap configurável. Implementado.
4. Geração de embeddings pelo provider ativo. Implementado.
5. Persistência em PostgreSQL com pgvector. Implementado para chunks.
6. Recuperação dos chunks mais similares. Implementado.
7. Montagem de prompt com guardrails. Implementado.
8. Geração da resposta. Implementado.
9. Salvamento da pergunta, fontes e métricas. Implementado.
10. Coleta de feedback humano.

## Guardrail principal

O assistente deve responder apenas com base no contexto recuperado. Quando o contexto não contiver a resposta, deve informar:

> Não encontrei essa informação nos documentos enviados.
