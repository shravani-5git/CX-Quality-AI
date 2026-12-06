from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether
)
from reportlab.lib.units import inch

def generate_pdf_report(result, overall_score, quality, conversation):
    """Generate a downloadable PDF evaluation report."""

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    story = []

    # Custom styles
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#166534"),
        alignment=TA_CENTER,
        fontSize=22,
        spaceAfter=8
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#166534"),
        fontSize=14,
        spaceBefore=14,
        spaceAfter=8
    )

    body_style = styles["BodyText"]

    # Report title
    story.append(Paragraph("CX Quality AI", title_style))
    story.append(Spacer(1, 20))

    # Original conversation
    story.append(Paragraph("Original Customer-Agent Conversation", heading_style))

    conversation_style = ParagraphStyle(
        "ConversationStyle",
        parent=styles["BodyText"],
        fontSize=9,
        leading=14,
        backColor=colors.HexColor("#F0FDF4"),
        borderColor=colors.HexColor("#BBF7D0"),
        borderWidth=0.5,
        borderPadding=10,
        spaceAfter=12
    )

    # Escape special characters before adding conversation to PDF
    from xml.sax.saxutils import escape

    formatted_conversation = escape(conversation).replace("\n", "<br/>")

    story.append(Paragraph(formatted_conversation, conversation_style))
    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "Customer Support Conversation Evaluation Report",
        ParagraphStyle(
            "Subtitle",
            parent=body_style,
            alignment=TA_CENTER,
            textColor=colors.grey
        )
    ))
    story.append(Spacer(1, 20))

    # Overall score
    story.append(Paragraph("Overall Evaluation", heading_style))
    story.append(Paragraph(
        f"<b>Overall Quality Score:</b> {overall_score}/100",
        body_style
    ))
    story.append(Paragraph(
        f"<b>Quality Classification:</b> {quality}",
        body_style
    ))
    story.append(Spacer(1, 12))

    # Evaluation criteria
    story.append(Paragraph("Detailed Quality Scores", heading_style))

    criteria = [
        ("Empathy", result.empathy),
        ("Professionalism", result.professionalism),
        ("Communication Clarity", result.communication_clarity),
        ("Issue Resolution", result.issue_resolution),
        ("Active Listening", result.active_listening)
    ]

    score_data = [["Evaluation Parameter", "Score"]]

    for name, evaluation in criteria:
        score_data.append([name, f"{evaluation.score}/10"])

    score_table = Table(
        score_data,
        colWidths=[350, 100]
    )

    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#166534")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (1, 0), (1, -1), "CENTER"),
    ]))

    story.append(score_table)
    story.append(Spacer(1, 12))


    # Detailed evidence and suggestions
    story.append(Paragraph("Detailed Evaluation and Feedback", heading_style))

    for name, evaluation in criteria:
        section_content = [
            Paragraph(f"<b>{name} — {evaluation.score}/10</b>", body_style),
            Spacer(1, 5),
            Paragraph(
                f"<b>Evidence:</b> {evaluation.evidence}",
                body_style
            ),
            Spacer(1, 5),
            Paragraph(
                f"<b>Explanation:</b> {evaluation.explanation}",
                body_style
            ),
            Spacer(1, 5),
            Paragraph(
                f"<b>Suggestion:</b> {evaluation.suggestion}",
                body_style
            ),
            Spacer(1, 12)
        ]

        story.append(KeepTogether(section_content))

    # Overall feedback
    story.append(Paragraph("Overall Feedback", heading_style))
    story.append(Paragraph(result.overall_feedback, body_style))
    story.append(Spacer(1, 12))

    # Areas for improvement
    story.append(Paragraph("Areas for Improvement", heading_style))

    for weakness in result.weaknesses:
        story.append(Paragraph(f"• {weakness}", body_style))
        story.append(Spacer(1, 5))

    # Improved agent response
    story.append(Paragraph(
        "Suggested Improved Agent Response",
        heading_style
    ))
    story.append(Paragraph(result.improved_response, body_style))

    # Generate PDF
    doc.build(story)

    buffer.seek(0)
    return buffer.getvalue()
