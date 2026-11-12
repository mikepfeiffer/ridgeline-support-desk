# Maintainer tool: creates sample-data/invoice.pdf.
# Students do not need to run this. Requires:  pip install reportlab

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

styles = getSampleStyleSheet()
doc = SimpleDocTemplate("sample-data/invoice.pdf", pagesize=letter,
                        title="Invoice INV-20418", author="Summit Thread Supply Co.")

items = [
    ("Aluminum tent pole set", 40, 12.50),
    ("Waterproof zipper, 24 inch", 25, 3.20),
    ("Ripstop nylon roll, 50 yd", 10, 64.00),
]
subtotal = sum(qty * price for _, qty, price in items)
tax = round(subtotal * 0.08, 2)
total = subtotal + tax

rows = [["Description", "Quantity", "Unit price", "Amount"]]
for description, qty, price in items:
    rows.append([description, str(qty), f"${price:,.2f}", f"${qty * price:,.2f}"])
rows += [
    ["", "", "Subtotal", f"${subtotal:,.2f}"],
    ["", "", "Tax (8%)", f"${tax:,.2f}"],
    ["", "", "Total due", f"${total:,.2f}"],
]

table = Table(rows, colWidths=[3.2 * inch, 1 * inch, 1.3 * inch, 1.3 * inch])
table.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2F4F4F")),
    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("GRID", (0, 0), (-1, len(items)), 0.5, colors.grey),
    ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
    ("FONTNAME", (2, -1), (-1, -1), "Helvetica-Bold"),
]))

doc.build([
    Paragraph("Summit Thread Supply Co.", styles["Title"]),
    Paragraph("4410 Foundry Road, Boulder, CO 80301", styles["Normal"]),
    Spacer(1, 0.3 * inch),
    Paragraph("INVOICE", styles["Heading1"]),
    Paragraph("Invoice number: INV-20418", styles["Normal"]),
    Paragraph("Invoice date: October 12, 2026", styles["Normal"]),
    Paragraph("Due date: November 11, 2026", styles["Normal"]),
    Paragraph("Purchase order: PO-7731", styles["Normal"]),
    Spacer(1, 0.2 * inch),
    Paragraph("Bill to:", styles["Heading3"]),
    Paragraph("Ridgeline Outfitters<br/>218 Canyon Street<br/>Durango, CO 81301", styles["Normal"]),
    Spacer(1, 0.3 * inch),
    table,
    Spacer(1, 0.4 * inch),
    Paragraph("Payment terms: Net 30. Thank you for your business.", styles["Normal"]),
    Paragraph("This is a fictional invoice created for the AI-901 course demos.", styles["Italic"]),
])
print(f"Created sample-data/invoice.pdf (subtotal {subtotal:.2f}, tax {tax:.2f}, total {total:.2f})")
