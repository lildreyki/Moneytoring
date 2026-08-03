# -*- coding: utf-8 -*-
"""
Gera PDFs de gastos por pessoa a partir de um data.json exportado do dashboard
(ou montado manualmente no mesmo formato).

Uso:
    pip install reportlab
    python generate_pdfs.py data.json --out ./output

Formato esperado do data.json:
{
  "Nubank": {
    "due_date": "07/ago",
    "total": 133.74,
    "entries": [
      {"installments": "", "by": "Andrey", "description": "Uber", "price": 12.9},
      ...
    ]
  },
  ...
}
"""
import argparse
import json
import os
from datetime import date

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, HRFlowable)
from reportlab.lib.enums import TA_RIGHT


def fmt(v):
    s = f"{v:,.2f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def tag_for(inst):
    if not inst:
        return "à vista"
    if inst == "*":
        return "assinatura"
    return inst


styles = getSampleStyleSheet()
title_style = ParagraphStyle("TitleX", parent=styles["Title"], fontName="Helvetica-Bold",
                              fontSize=18, textColor=colors.HexColor("#14161b"), spaceAfter=2)
sub_style = ParagraphStyle("SubX", parent=styles["Normal"], fontName="Helvetica",
                            fontSize=10, textColor=colors.HexColor("#555555"))
bank_style = ParagraphStyle("BankX", parent=styles["Heading2"], fontName="Helvetica-Bold",
                             fontSize=12.5, textColor=colors.HexColor("#14161b"),
                             spaceBefore=14, spaceAfter=2)
due_style = ParagraphStyle("DueX", parent=styles["Normal"], fontName="Helvetica",
                            fontSize=9, textColor=colors.HexColor("#787878"), spaceAfter=4)
total_style = ParagraphStyle("TotalX", parent=styles["Normal"], fontName="Helvetica-Bold",
                              fontSize=13, textColor=colors.HexColor("#14161b"), alignment=TA_RIGHT)
footer_style = ParagraphStyle("FooterX", parent=styles["Normal"], fontName="Helvetica",
                               fontSize=8, textColor=colors.HexColor("#8c8c8c"))


def build_pdf(person_label, filtered_tx, due_dates, filename):
    doc = SimpleDocTemplate(filename, pagesize=A4,
                             leftMargin=16 * mm, rightMargin=16 * mm,
                             topMargin=16 * mm, bottomMargin=16 * mm)
    story = []
    story.append(Paragraph("Moneytoring — Gastos do mês", title_style))
    story.append(Paragraph(f"Pessoa: <b>{person_label}</b>", sub_style))
    story.append(Paragraph(f"Gerado em {date.today().strftime('%d/%m/%Y')}", sub_style))
    story.append(Spacer(1, 6))
    story.append(HRFlowable(width="100%", thickness=1.4, color=colors.HexColor("#14161b")))
    story.append(Spacer(1, 10))

    total_geral = sum(t["price"] for t in filtered_tx)

    by_bank = {}
    for t in filtered_tx:
        by_bank.setdefault(t["bank"], []).append(t)

    banks_sorted = sorted(by_bank.keys(), key=lambda b: -sum(t["price"] for t in by_bank[b]))

    if not banks_sorted:
        story.append(Paragraph("Nenhuma transação encontrada para esta pessoa.", sub_style))

    for bank in banks_sorted:
        rows = sorted(by_bank[bank], key=lambda t: -t["price"])
        bank_total = sum(t["price"] for t in rows)

        header_row = [Paragraph(bank, bank_style), Paragraph(f"R$ {fmt(bank_total)}", total_style)]
        header_table = Table([header_row], colWidths=[130 * mm, 34 * mm])
        header_table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(header_table)

        due = due_dates.get(bank)
        if due:
            story.append(Paragraph(f"Vencimento: {due}", due_style))
        story.append(Spacer(1, 4))

        data = [["Por", "Descrição", "Tipo", "Valor"]]
        for t in rows:
            data.append([t["by"], t["description"], tag_for(t["installments"]), f"R$ {fmt(t['price'])}"])

        table = Table(data, colWidths=[28 * mm, 78 * mm, 26 * mm, 32 * mm], repeatRows=1)
        table.setStyle(TableStyle([
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 9),
            ("FONTSIZE", (0, 1), (-1, -1), 9),
            ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f0f0ee")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#333333")),
            ("LINEBELOW", (0, 0), (-1, 0), 1, colors.HexColor("#14161b")),
            ("LINEBELOW", (0, 1), (-1, -1), 0.4, colors.HexColor("#dddddd")),
            ("ALIGN", (3, 0), (3, -1), "RIGHT"),
            ("FONTNAME", (3, 1), (3, -1), "Helvetica-Bold"),
            ("TOPPADDING", (0, 0), (-1, -1), 3.5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(table)

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1.6, color=colors.HexColor("#14161b")))
    story.append(Spacer(1, 6))
    grand_row = [Paragraph("<b>Total geral</b>", ParagraphStyle("G", parent=styles["Normal"], fontSize=12)),
                 Paragraph(f"<b>R$ {fmt(total_geral)}</b>", total_style)]
    grand_table = Table([grand_row], colWidths=[130 * mm, 34 * mm])
    story.append(grand_table)

    story.append(Spacer(1, 16))
    story.append(Paragraph("Moneytoring · consolidado de faturas de cartão de crédito · valores em reais (R$)",
                            footer_style))

    doc.build(story)
    print("gerado:", filename)


def main():
    parser = argparse.ArgumentParser(description="Gera PDFs de gastos por pessoa a partir de um data.json")
    parser.add_argument("data_json", help="Caminho para o arquivo data.json")
    parser.add_argument("--out", default="./output", help="Pasta de saída (padrão: ./output)")
    args = parser.parse_args()

    with open(args.data_json, encoding="utf-8") as f:
        raw = json.load(f)

    os.makedirs(args.out, exist_ok=True)

    due_dates = {bank: info.get("due_date", "") for bank, info in raw.items()}

    tx = []
    for bank, info in raw.items():
        for e in info.get("entries", []):
            if e.get("price") is None:
                continue
            tx.append({
                "bank": bank,
                "by": e.get("by", ""),
                "description": e.get("description", ""),
                "installments": e.get("installments") or "",
                "price": e["price"],
            })

    build_pdf("Todas as pessoas", tx, due_dates, os.path.join(args.out, "Moneytoring_Todos.pdf"))

    people = sorted(set(t["by"] for t in tx if t["by"]))
    for p in people:
        filtered = [t for t in tx if t["by"] == p]
        build_pdf(p, filtered, due_dates, os.path.join(args.out, f"Moneytoring_{p}.pdf"))


if __name__ == "__main__":
    main()
