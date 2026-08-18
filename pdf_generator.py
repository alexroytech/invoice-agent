from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_invoice_pdf(
    path,
    business,
    invoice_number,
    invoice_date,
    client,
    items,
    subtotal,
    tps,
    tvq,
    total,
    tax_registered,
):
    doc = SimpleDocTemplate(path, pagesize=letter, topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph(business["name"], styles["Title"]))
    if business.get("address"):
        elements.append(Paragraph(business["address"].replace("\n", "<br/>"), styles["Normal"]))
    if business.get("phone"):
        elements.append(Paragraph(f"Tél : {business['phone']}", styles["Normal"]))
    if business.get("email"):
        elements.append(Paragraph(business["email"], styles["Normal"]))
    if tax_registered:
        elements.append(Paragraph(f"N° TPS : {business.get('gst_number', '')}", styles["Normal"]))
        elements.append(Paragraph(f"N° TVQ : {business.get('qst_number', '')}", styles["Normal"]))

    elements.append(Spacer(1, 0.6 * cm))
    elements.append(Paragraph(f"Facture {invoice_number}", styles["Heading2"]))
    elements.append(Paragraph(f"Date : {invoice_date}", styles["Normal"]))
    elements.append(Spacer(1, 0.4 * cm))

    elements.append(Paragraph("Facturé à :", styles["Heading4"]))
    elements.append(Paragraph(client["name"], styles["Normal"]))
    if client.get("address"):
        elements.append(Paragraph(client["address"].replace("\n", "<br/>"), styles["Normal"]))
    if client.get("email"):
        elements.append(Paragraph(client["email"], styles["Normal"]))
    elements.append(Spacer(1, 0.6 * cm))

    table_data = [["Description", "Qté", "Prix unitaire", "Montant"]]
    for item in items:
        amount = item["qty"] * item["unit_price"]
        table_data.append(
            [item["description"], str(item["qty"]), f"{item['unit_price']:.2f} $", f"{amount:.2f} $"]
        )
    items_table = Table(table_data, colWidths=[8 * cm, 2 * cm, 3.5 * cm, 3.5 * cm])
    items_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2b2b2b")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
            ]
        )
    )
    elements.append(items_table)
    elements.append(Spacer(1, 0.5 * cm))

    totals_data = [["Sous-total", f"{subtotal:.2f} $"]]
    if tax_registered:
        totals_data.append(["TPS (5%)", f"{tps:.2f} $"])
        totals_data.append(["TVQ (9,975%)", f"{tvq:.2f} $"])
    totals_data.append(["Total", f"{total:.2f} $"])
    totals_table = Table(totals_data, colWidths=[13.5 * cm, 3.5 * cm])
    totals_table.setStyle(
        TableStyle(
            [
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("LINEABOVE", (0, -1), (-1, -1), 1, colors.black),
            ]
        )
    )
    elements.append(totals_table)

    doc.build(elements)
