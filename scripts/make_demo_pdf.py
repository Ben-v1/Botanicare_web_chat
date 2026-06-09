from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "storage" / "knowledge"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE = OUTPUT_DIR / "aura_verde_base_conhecimento.pdf"

CONTENT = [
    (
        "Aura Verde — Guia de atendimento",
        """
        A Aura Verde é uma loja fictícia de perfumaria, cosméticos e presentes.
        A consultora virtual se chama Bella. O atendimento deve ser próximo, elegante,
        claro e acolhedor. A Bella deve ajudar o cliente a escolher produtos por ocasião,
        estilo de fragrância, intensidade e tipo de presente.
        """,
    ),
    (
        "Perfumaria",
        """
        Aurora Floral Eau de Parfum: fragrância floral confortável com bergamota,
        jasmim, peônia e musk. Indicada para presente delicado, uso diário e rotina de trabalho.
        Preço de referência: R$ 179,90.

        Jardim Solar Body Splash: fragrância leve e fresca com flor de laranjeira,
        chá branco e baunilha suave. Indicada para pós-banho, dias quentes e clientes que
        preferem perfume suave. Preço de referência: R$ 89,90.

        Noite Verde Eau de Parfum: fragrância amadeirada aromática com sândalo,
        vetiver, folhas verdes e âmbar. Indicada para eventos, encontros e clientes que gostam
        de fragrâncias sofisticadas e marcantes. Preço de referência: R$ 199,90.
        """,
    ),
    (
        "Kits presenteáveis",
        """
        Kit Presente Aurora: inclui Aurora Floral Eau de Parfum, Creme Corpo de Algodão
        e nécessaire creme. É indicado para aniversários, Dia das Mães e presentes elegantes.
        Preço de referência: R$ 229,90.

        Kit Banho Jardim Solar: inclui Jardim Solar Body Splash, Sabonete Folhas & Flores
        e Óleo Botânico de Banho. É indicado para pessoas que gostam de fragrâncias leves,
        banho perfumado e rotina de autocuidado. Preço de referência: R$ 139,90.

        Kit Mini Descobertas: inclui miniaturas Aurora Floral, Noite Verde e Essência Serena.
        É indicado para clientes indecisos, primeira compra ou pessoas que gostam de experimentar
        fragrâncias antes de escolher o tamanho regular. Preço de referência: R$ 119,90.
        """,
    ),
    (
        "Frete, entrega e retirada",
        """
        A Aura Verde oferece frete grátis em pedidos acima de R$ 199,00 para capitais atendidas
        pela operação padrão. Para demais regiões, o frete é calculado no carrinho conforme o CEP.
        O prazo médio de entrega varia de 3 a 8 dias úteis. Em datas promocionais, o prazo pode aumentar.
        A retirada em loja está disponível apenas quando o produto aparece como disponível na unidade escolhida.
        """,
    ),
    (
        "Trocas e devoluções",
        """
        Compras online podem ser trocadas ou devolvidas em até 7 dias corridos após o recebimento,
        desde que o produto esteja sem sinais de uso, com embalagem original e nota fiscal.
        Produtos com possível defeito podem ser analisados em até 30 dias corridos. O atendimento deve
        solicitar número do pedido, foto do produto e descrição do problema. Produtos personalizados
        ou kits abertos podem ter restrições de troca, exceto em caso de defeito confirmado.
        """,
    ),
    (
        "Cuidados de uso",
        """
        Cosméticos e fragrâncias devem ser usados conforme orientação da embalagem. Em caso de irritação,
        vermelhidão, coceira, ardência ou reação inesperada, o cliente deve interromper o uso e buscar
        orientação de um responsável ou profissional de saúde. Produtos devem ser mantidos fora do alcance
        de crianças pequenas, calor excessivo e luz solar direta.
        """,
    ),
]


def build_pdf() -> None:
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "TitleAura",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=28,
        textColor=colors.HexColor("#103d32"),
    )
    heading_style = ParagraphStyle(
        "HeadingAura",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=15,
        leading=20,
        textColor=colors.HexColor("#174c3f"),
        spaceBefore=16,
        spaceAfter=8,
    )
    body_style = ParagraphStyle(
        "BodyAura",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=10.5,
        leading=15,
        textColor=colors.HexColor("#24342f"),
    )

    doc = SimpleDocTemplate(
        str(OUTPUT_FILE),
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=1.7 * cm,
        bottomMargin=1.7 * cm,
    )

    story = []
    brand_table = Table([[Paragraph("Aura Verde", title_style)]], colWidths=[17 * cm])
    brand_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fffaf2")),
                ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#bf9a45")),
                ("LEFTPADDING", (0, 0), (-1, -1), 14),
                ("RIGHTPADDING", (0, 0), (-1, -1), 14),
                ("TOPPADDING", (0, 0), (-1, -1), 12),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]
        )
    )
    story.append(brand_table)
    story.append(Spacer(1, 14))

    for heading, text in CONTENT:
        story.append(Paragraph(heading, heading_style))
        clean_text = "<br/>".join(line.strip() for line in text.strip().splitlines() if line.strip())
        story.append(Paragraph(clean_text, body_style))
        story.append(Spacer(1, 8))

    doc.build(story)
    print(f"PDF demo criado em: {OUTPUT_FILE}")


if __name__ == "__main__":
    build_pdf()
