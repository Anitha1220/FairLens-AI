from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

def generate_pdf_report(filename, summary_text):
    doc = SimpleDocTemplate(filename)
    styles = getSampleStyleSheet()

    content = [
        Paragraph("FairLens AI Audit Report", styles["Title"]),
        Paragraph(summary_text, styles["BodyText"])
    ]

    doc.build(content)
