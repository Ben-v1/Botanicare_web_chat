from __future__ import annotations

import logging
import re
import shutil
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from backend.app.config import get_settings
from backend.app.fallback import local_fallback_answer
from backend.app.gemini_client import GeminiClient, GeminiClientError
from backend.app.knowledge_base import local_knowledge_text
from backend.app.rag import RAGService
from backend.app.schemas import ChatRequest, ChatResponse, HealthResponse, IngestResponse


logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("aura-verde-api")

settings = get_settings()

gemini = GeminiClient(
    api_key=settings.gemini_api_key,
    model=settings.gemini_model,
    fallback_models=settings.fallback_model_list,
    embedding_model=settings.gemini_embedding_model,
    max_retries=1,
)
rag_service = RAGService(settings, gemini)

app = FastAPI(
    title="Aura Verde Gemini RAG API",
    description="Chatbot de e-commerce com Gemini API, RAG com PDF, busca semântica e fontes.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=str(settings.frontend_dir)), name="static")


@app.on_event("startup")
def startup_event() -> None:
    if settings.auto_reindex_on_startup and not rag_service.has_index():
        try:
            rag_service.ingest_knowledge_dir()
            logger.info("Índice RAG criado automaticamente na inicialização.")
        except Exception as exc:
            logger.warning("Não foi possível indexar automaticamente: %s", exc)


@app.get("/")
def index() -> FileResponse:
    return FileResponse(settings.frontend_dir / "index.html")


@app.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        has_index=rag_service.has_index(),
        indexed_chunks=rag_service.count_chunks(),
        knowledge_pdfs=len(rag_service.list_knowledge_pdfs()),
        gemini_model=settings.gemini_model,
        embedding_model=settings.gemini_embedding_model,
    )


def verify_admin_token(x_admin_token: Annotated[str | None, Header()] = None) -> None:
    if settings.admin_token and x_admin_token != settings.admin_token:
        raise HTTPException(status_code=401, detail="Token administrativo inválido.")


def safe_filename(filename: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_.-]+", "_", filename.strip())
    return cleaned or "documento.pdf"


@app.post("/api/admin/ingest", response_model=IngestResponse)
async def ingest_uploaded_pdfs(
    files: Annotated[list[UploadFile], File(description="PDFs da base de conhecimento")],
    _: None = Depends(verify_admin_token),
) -> IngestResponse:
    try:
        if not files:
            raise HTTPException(status_code=400, detail="Envie pelo menos um PDF.")

        saved_paths: list[Path] = []
        for file in files:
            if not (file.filename or "").lower().endswith(".pdf"):
                raise HTTPException(status_code=400, detail="Envie apenas arquivos PDF.")
            content = await file.read()
            destination = settings.knowledge_dir / safe_filename(file.filename or "documento.pdf")
            destination.write_bytes(content)
            saved_paths.append(destination)

        result = rag_service.ingest_pdf_paths(saved_paths)
        return IngestResponse(message="PDFs indexados com sucesso.", **result)
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Erro ao indexar PDFs enviados")
        raise HTTPException(status_code=500, detail=f"Erro ao indexar PDFs: {type(exc).__name__}: {exc}")


@app.post("/api/admin/reindex", response_model=IngestResponse)
def reindex_knowledge_dir(_: None = Depends(verify_admin_token)) -> IngestResponse:
    try:
        result = rag_service.ingest_knowledge_dir()
        return IngestResponse(message="Base reindexada com sucesso.", **result)
    except Exception as exc:
        logger.exception("Erro ao reindexar pasta de conhecimento")
        raise HTTPException(status_code=500, detail=f"Erro ao reindexar: {type(exc).__name__}: {exc}")


@app.delete("/api/admin/index")
def reset_index(_: None = Depends(verify_admin_token)) -> dict[str, str]:
    rag_service.reset_index()
    return {"message": "Índice removido com sucesso."}


@app.get("/api/admin/sources")
def list_sources(_: None = Depends(verify_admin_token)) -> dict[str, object]:
    return {
        "knowledge_dir": str(settings.knowledge_dir),
        "pdfs": [path.name for path in rag_service.list_knowledge_pdfs()],
        "has_index": rag_service.has_index(),
        "indexed_chunks": rag_service.count_chunks(),
    }


SYSTEM_INSTRUCTION = """
Você é Bella, consultora virtual da Aura Verde, uma loja fictícia de perfumaria, cosméticos e presentes.

Estilo de resposta:
- Fale em português do Brasil.
- Seja humana, acolhedora, elegante e objetiva, como uma consultora de loja.
- Use Markdown limpo, sem excesso de emojis e sem parecer robô.
- Prefira blocos curtos, com títulos úteis e bullets quando ajudar.
- Para recomendações, explique o motivo da escolha.
- Não invente estoque, desconto, frete, preço ou regra que não apareça no contexto.
- Quando usar informações dos PDFs, cite fontes no final com o formato: [arquivo.pdf, página X].
- Se a base não tiver a informação, diga que não encontrou nos documentos e oriente o cliente a falar com atendimento humano.
- Para irritação, alergia ou reação inesperada, oriente interromper o uso e buscar um responsável ou profissional de saúde. Não dê diagnóstico.
""".strip()


def format_history(chat_history: list[dict[str, str]], limit: int = 6) -> str:
    if not chat_history:
        return "Sem histórico anterior."
    recent = chat_history[-limit:]
    lines = []
    for item in recent:
        role = "Cliente" if item["role"] == "user" else "Bella"
        lines.append(f"{role}: {item['content']}")
    return "\n".join(lines)


def format_sources_for_prompt(sources: list[dict]) -> str:
    if not sources:
        return "Nenhum trecho de PDF recuperado. Use a base local apenas se for suficiente."
    blocks = []
    for idx, source in enumerate(sources, start=1):
        blocks.append(
            f"[Fonte {idx}: {source['file_name']}, página {source['page']}, score {source['score']:.3f}]\n{source['text']}"
        )
    return "\n\n".join(blocks)


@app.post("/api/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    question = request.question.strip()
    sources = rag_service.search(question, top_k=request.top_k or settings.top_k)

    if sources:
        context = format_sources_for_prompt(sources)
        mode = "rag"
    else:
        context = local_knowledge_text()
        mode = "no_index"

    prompt = f"""
Histórico recente da conversa:
{format_history([item.model_dump() for item in request.chat_history])}

Contexto disponível:
{context}

Pergunta do cliente:
{question}

Instruções de saída:
1. Comece com uma frase natural e direta.
2. Se for recomendação, entregue 1 a 3 opções com motivo.
3. Termine com uma pergunta útil para continuar o atendimento.
4. Se usou fontes dos PDFs, inclua no final: **Fontes consultadas:** com arquivo e página.
""".strip()

    try:
        answer, used_model = gemini.generate(prompt=prompt, system_instruction=SYSTEM_INSTRUCTION)
        logger.info("Resposta gerada com modelo %s", used_model)
    except GeminiClientError as exc:
        logger.warning("Gemini indisponível; usando fallback local: %s", exc)
        answer = local_fallback_answer(question)
        mode = "local_fallback"

    response_sources = [
        {
            "file_name": source["file_name"],
            "page": source["page"],
            "score": source["score"],
            "snippet": source["snippet"],
        }
        for source in sources
    ]

    return ChatResponse(answer=answer, sources=response_sources, mode=mode)
