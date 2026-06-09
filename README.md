# Aura Verde — Gemini RAG Commerce Widget

Projeto para demonstrar um **chatbot de e-commerce com Gemini API, RAG com PDFs, busca semântica, resposta com fontes, avaliação e deploy**.

A marca é fictícia: **Aura Verde**. O visual foi pensado para parecer um e-commerce brasileiro de perfumaria e cosméticos, com linguagem acolhedora, tons verdes, creme e dourado, mas **sem copiar nome, logo, textos ou identidade oficial de nenhuma marca real**.

## O que este projeto mostra no GitHub

- Site completo com chatbot flutuante no canto inferior direito.
- Backend em FastAPI servindo o site e a API.
- Gemini API para geração de respostas.
- Embeddings com Gemini para busca semântica.
- RAG com PDFs sem o cliente precisar anexar arquivo no site.
- Respostas com fontes: nome do PDF, página e trecho usado.
- Script de avaliação de respostas.
- Docker, Docker Compose e `render.yaml` para deploy.
- Fallback local para o chatbot não quebrar quando a Gemini API estiver indisponível.

## Estrutura

```text
aura-verde-gemini-rag-widget/
├── backend/
│   └── app/
│       ├── __init__.py
│       ├── config.py
│       ├── fallback.py
│       ├── gemini_client.py
│       ├── knowledge_base.py
│       ├── main.py
│       ├── rag.py
│       └── schemas.py
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── scripts/
│   ├── evaluate_rag.py
│   ├── ingest_pdfs.py
│   └── make_demo_pdf.py
├── eval/
│   └── eval_questions.json
├── storage/
│   ├── knowledge/
│   ├── uploads/
│   └── vectorstore/
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── render.yaml
├── Procfile
└── requirements.txt
```

## Como rodar localmente

### 1. Criar ambiente virtual

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 2. Instalar dependências

```bash
pip install -r requirements.txt
```

### 3. Configurar `.env`

Copie o arquivo de exemplo:

```bash
copy .env.example .env
```

No Linux/macOS:

```bash
cp .env.example .env
```

Coloque sua chave Gemini:

```env
GEMINI_API_KEY=sua_chave_aqui
```

### 4. Gerar PDF demo

```bash
python scripts/make_demo_pdf.py
```

Isso cria:

```text
storage/knowledge/aura_verde_base_conhecimento.pdf
```

### 5. Indexar os PDFs

```bash
python scripts/ingest_pdfs.py
```

O índice vetorial será salvo em:

```text
storage/vectorstore/
```

### 6. Rodar o site

```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```

Abra:

```text
http://localhost:8000
```

## Como usar PDFs

Coloque seus PDFs em:

```text
storage/knowledge/
```

Depois rode:

```bash
python scripts/ingest_pdfs.py
```

O visitante do site não vê upload de PDF. Ele só usa o chatbot.

## Upload administrativo opcional

Existe um endpoint de ingestão para uso administrativo:

```text
POST /api/admin/ingest
```

Se você definir `ADMIN_TOKEN` no `.env`, envie o header:

```text
x-admin-token: seu_token
```

## Avaliação das respostas

Com o backend rodando e a base indexada:

```bash
python scripts/evaluate_rag.py
```

O relatório é salvo em:

```text
eval/rag_eval_report.csv
eval/rag_eval_report.json
```

## Deploy no Render

O projeto já inclui `render.yaml`.

Variáveis necessárias no Render:

```env
GEMINI_API_KEY=sua_chave_aqui
GEMINI_MODEL=gemini-2.5-flash-lite
GEMINI_EMBEDDING_MODEL=gemini-embedding-001
ADMIN_TOKEN=crie_um_token_para_admin
```

Com Docker:

```bash
docker compose up --build
```

## Perguntas para testar

- Qual produto você recomenda para presente?
- Quero um perfume floral e confortável para o dia a dia.
- Qual é a política de troca?
- Tem frete grátis?
- O que fazer se o produto causar irritação?

## Observação sobre marca

Este projeto usa uma marca fictícia. Você pode adaptar nomes, cores, produtos e textos para sua própria loja, evitando reproduzir identidade visual, nome, logotipo ou conteúdo de marcas reais sem autorização.
