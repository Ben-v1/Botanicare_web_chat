BRAND_NAME = "Aura Verde"
ASSISTANT_NAME = "Bella"

STORE_SUMMARY = """
A Aura Verde é uma loja fictícia de perfumaria, cosméticos e presentes com inspiração botânica.
A linguagem da marca deve ser acolhedora, elegante, clara e próxima, como uma consultora de loja.
A assistente virtual se chama Bella.
"""

PRODUCTS = [
    {
        "name": "Aurora Floral Eau de Parfum",
        "category": "Perfumaria",
        "profile": "floral, confortável, levemente cítrico",
        "notes": "bergamota, jasmim, peônia e musk",
        "best_for": "presente delicado, rotina de trabalho e uso diário",
        "price": "R$ 179,90",
    },
    {
        "name": "Jardim Solar Body Splash",
        "category": "Perfumaria leve",
        "profile": "leve, fresco e iluminado",
        "notes": "flor de laranjeira, chá branco e baunilha suave",
        "best_for": "pós-banho, dias quentes e presente seguro",
        "price": "R$ 89,90",
    },
    {
        "name": "Noite Verde Eau de Parfum",
        "category": "Perfumaria",
        "profile": "amadeirado aromático, sofisticado e marcante",
        "notes": "sândalo, vetiver, folhas verdes e âmbar",
        "best_for": "eventos, encontros e quem gosta de fragrâncias intensas",
        "price": "R$ 199,90",
    },
    {
        "name": "Creme Corpo de Algodão",
        "category": "Cuidados corporais",
        "profile": "hidratação confortável com toque macio",
        "notes": "algodão, musk limpo e flores brancas",
        "best_for": "pele ressecada e rotina diária",
        "price": "R$ 64,90",
    },
]

KITS = [
    {
        "name": "Kit Presente Aurora",
        "items": "Aurora Floral Eau de Parfum, Creme Corpo de Algodão e nécessaire creme",
        "best_for": "aniversários, Dia das Mães e presente sofisticado",
        "price": "R$ 229,90",
    },
    {
        "name": "Kit Banho Jardim Solar",
        "items": "Jardim Solar Body Splash, Sabonete Folhas & Flores e Óleo Botânico de Banho",
        "best_for": "pessoas que gostam de fragrâncias leves e banho perfumado",
        "price": "R$ 139,90",
    },
    {
        "name": "Kit Mini Descobertas",
        "items": "miniaturas Aurora Floral, Noite Verde e Essência Serena",
        "best_for": "cliente indeciso ou primeira compra",
        "price": "R$ 119,90",
    },
]

POLICIES = {
    "frete": "Frete grátis em pedidos acima de R$ 199,00 para capitais atendidas. Para outras regiões, o frete é calculado no carrinho.",
    "entrega": "O prazo médio de entrega varia de 3 a 8 dias úteis conforme o CEP. Em campanhas promocionais, o prazo pode aumentar.",
    "trocas": "Compras online podem ser trocadas ou devolvidas em até 7 dias corridos após o recebimento, com produto sem uso, embalagem original e nota fiscal.",
    "defeito": "Produtos com possível defeito podem ser analisados em até 30 dias corridos. O atendimento deve solicitar número do pedido, foto e descrição do problema.",
    "fidelidade": "O Clube Aura Verde acumula pontos em compras identificadas com CPF cadastrado. Os pontos podem virar descontos, brindes ou vantagens em campanhas.",
}


def local_knowledge_text() -> str:
    product_lines = [
        f"- {p['name']}: {p['profile']}. Notas: {p['notes']}. Melhor para: {p['best_for']}. Preço: {p['price']}."
        for p in PRODUCTS
    ]
    kit_lines = [
        f"- {k['name']}: {k['items']}. Melhor para: {k['best_for']}. Preço: {k['price']}."
        for k in KITS
    ]
    policy_lines = [f"- {name}: {text}" for name, text in POLICIES.items()]

    return "\n".join(
        [STORE_SUMMARY, "\nProdutos:", *product_lines, "\nKits:", *kit_lines, "\nPolíticas:", *policy_lines]
    )
