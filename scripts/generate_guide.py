"""Render docs/working-guide.md to a local PDF with ReportLab."""

from html import escape
from pathlib import Path
import re

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Table, TableStyle, XPreformatted

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "working-guide.md"
OUTPUT = ROOT / "output" / "pdf" / "agentflow-ai-working-guide.pdf"
INK = colors.HexColor("#172B4D")
TEAL = colors.HexColor("#087E83")
MUTED = colors.HexColor("#50647A")
PALE = colors.HexColor("#EDF5F5")

STYLES = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=29, leading=34,
                            textColor=INK, spaceAfter=12),
    "section": ParagraphStyle("section", fontName="Helvetica-Bold", fontSize=13, leading=17,
                              textColor=TEAL, spaceBefore=2, spaceAfter=12),
    "sub": ParagraphStyle("sub", fontName="Helvetica-Bold", fontSize=12, leading=16,
                          textColor=INK, spaceBefore=9, spaceAfter=4),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=15,
                           textColor=INK, spaceAfter=8, alignment=TA_LEFT),
    "step": ParagraphStyle("step", fontName="Helvetica", fontSize=10.5, leading=15,
                           textColor=INK, leftIndent=12, firstLineIndent=-12, spaceAfter=4),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=8.2, leading=12,
                           textColor=INK),
}


def inline(text: str) -> str:
    """Format the small Markdown subset used in the guide."""
    text = escape(text, quote=True)
    text = re.sub(r"`([^`]+)`", r'<font name="Courier" color="#087E83">\1</font>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^ )]+)\)",
                  r'<a href="\2" color="#087E83"><u>\1</u></a>', text)
    return text


def blocks(source: str):
    lines = source.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        i += 1
        if not line:
            continue
        if line == "<!-- pagebreak -->":
            yield PageBreak()
        elif line.startswith("```"):
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            box = Table([[XPreformatted(escape("\n".join(code)), STYLES["code"])]], colWidths=[504])
            box.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), PALE),
                ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#C8DEDE")),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ]))
            box.spaceAfter = 9
            yield box
        elif line.startswith("### "):
            yield Paragraph(inline(line[4:]), STYLES["sub"])
        elif line.startswith("## "):
            yield Paragraph(inline(line[3:]), STYLES["section"])
        elif line.startswith("# "):
            yield Paragraph(inline(line[2:]), STYLES["title"])
        elif re.match(r"^\d+\. ", line):
            yield Paragraph(inline(line), STYLES["step"])
        else:
            parts = [line]
            while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith(
                ("#", "```", "<!--")
            ) and not re.match(r"^\d+\. ", lines[i].strip()):
                parts.append(lines[i].strip())
                i += 1
            yield Paragraph(inline(" ".join(parts)), STYLES["body"])


def frame(canvas, doc):
    width, height = letter
    canvas.saveState()
    canvas.setFillColor(TEAL)
    canvas.rect(0, height - 7, width, 7, fill=1, stroke=0)
    canvas.setFont("Helvetica-Bold", 9)
    canvas.setFillColor(MUTED)
    canvas.drawString(54, height - 34, "AGENTFLOW AI  /  WORKING GUIDE")
    canvas.setStrokeColor(colors.HexColor("#D7E3E5"))
    canvas.line(54, 39, width - 54, 39)
    canvas.setFont("Helvetica", 9)
    canvas.drawString(54, 25, "AgentFlow AI  |  Deployment and workflow guide")
    canvas.drawRightString(width - 54, 25, str(doc.page))
    canvas.restoreState()


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=letter, leftMargin=54, rightMargin=54,
                            topMargin=53, bottomMargin=53, title="AgentFlow AI Working Guide",
                            author="AgentFlow AI")
    doc.build(list(blocks(SOURCE.read_text(encoding="utf-8"))), onFirstPage=frame, onLaterPages=frame)
    print(OUTPUT)


if __name__ == "__main__":
    main()
