from pathlib import Path
import sys

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
load_dotenv(PROJECT_ROOT / ".env")

from backend.app.config import get_settings  # noqa: E402
from backend.app.gemini_client import GeminiClient  # noqa: E402
from backend.app.rag import RAGService  # noqa: E402


def main() -> None:
    settings = get_settings()
    gemini = GeminiClient(
        api_key=settings.gemini_api_key,
        model=settings.gemini_model,
        fallback_models=settings.fallback_model_list,
        embedding_model=settings.gemini_embedding_model,
        max_retries=1,
    )
    rag = RAGService(settings, gemini)
    result = rag.ingest_knowledge_dir()
    print("Base indexada com sucesso!")
    print(f"Arquivos: {', '.join(result['files'])}")
    print(f"Páginas: {result['pages']}")
    print(f"Chunks: {result['chunks']}")


if __name__ == "__main__":
    main()
