from __future__ import annotations

from backend.app.knowledge_base import KITS, POLICIES, PRODUCTS


def local_fallback_answer(question: str) -> str:
    """Resposta simples quando a Gemini API está indisponível."""
    q = question.lower()

    if any(word in q for word in ["presente", "kit", "aniversário", "mae", "mãe"]):
        kit = KITS[0]
        return (
            "Claro! Para presente, eu iria em uma opção elegante e segura:\n\n"
            f"**{kit['name']}**\n"
            f"- Vem com: {kit['items']}.\n"
            f"- Combina com: {kit['best_for']}.\n"
            f"- Preço de referência: {kit['price']}.\n\n"
            "Se a pessoa prefere algo mais leve, o **Kit Banho Jardim Solar** também é uma escolha muito agradável.\n\n"
            "_Resposta local usada porque a Gemini API não respondeu agora._"
        )

    if any(word in q for word in ["troca", "devolução", "devolver"]):
        return f"Você pode solicitar troca ou devolução seguindo esta política:\n\n{POLICIES['trocas']}\n\n_Resposta local usada porque a Gemini API não respondeu agora._"

    if any(word in q for word in ["frete", "entrega", "cep"]):
        return f"Sobre entrega: {POLICIES['frete']} {POLICIES['entrega']}\n\n_Resposta local usada porque a Gemini API não respondeu agora._"

    if any(word in q for word in ["floral", "perfume", "fragrância", "fragrancia"]):
        product = PRODUCTS[0]
        return (
            f"Uma ótima opção é o **{product['name']}**.\n\n"
            f"- Perfil: {product['profile']}.\n"
            f"- Notas: {product['notes']}.\n"
            f"- Indicado para: {product['best_for']}.\n\n"
            "_Resposta local usada porque a Gemini API não respondeu agora._"
        )

    return (
        "Posso te ajudar com perfumes, kits, presentes, frete, trocas e clube de fidelidade. "
        "Neste momento usei uma resposta local porque a Gemini API não respondeu. "
        "Tente perguntar, por exemplo: **Qual produto você recomenda para presente?**"
    )
