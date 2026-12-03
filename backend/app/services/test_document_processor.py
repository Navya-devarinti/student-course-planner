from pathlib import Path

from reportlab.pdfgen import canvas

from app.services.document_processor import process_pdf


def test_process_pdf():
    pdf_path = Path("/tmp/test_course_processor.pdf")

    pdf = canvas.Canvas(str(pdf_path))
    pdf.drawString(100, 750, "MS Computer Science Requirements")
    pdf.drawString(
        100,
        720,
        "CS 501 - Advanced Computer Science - 3 credits",
    )
    pdf.drawString(
        100,
        690,
        "CS 502 - Machine Learning - 3 credits",
    )
    pdf.save()

    extracted_text = process_pdf(str(pdf_path))

    assert "MS Computer Science Requirements" in extracted_text
    assert "CS 501 - Advanced Computer Science - 3 credits" in extracted_text
    assert "CS 502 - Machine Learning - 3 credits" in extracted_text

    pdf_path.unlink(missing_ok=True)
