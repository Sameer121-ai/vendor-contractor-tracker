import pandas as pd
from reportlab.lib.pagesizes import landscape, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime

def export_to_excel(vendors, filename="vendor_report.xlsx"):
    data = []
    for v in vendors:
        data.append({
            "Vendor Name": v["vendor_name"],
            "Contact Name": v["contact_name"],
            "Contact Email": v["contact_email"],
            "Contact Phone": v["contact_phone"],
            "Work Order": v["work_order"],
            "Site Name": v["site_name"],
            "Work Type": v["work_type"],
            "Start Date": v["start_date"],
            "End Date": v["end_date"],
            "Engineer": v["engineer"],
            "Status": v["status"],
            "Quality Score": v["quality_score"],
            "Quality Accepted": "Yes" if v["quality_accepted"] else "No",
            "Created Date": v["created_date"],
            "Last Updated": v["last_updated"],
            "Notes": v["notes"]
        })
    df = pd.DataFrame(data)
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Vendor Tracker", index=False)
    return filename

def export_to_pdf(vendors, filename="vendor_report.pdf"):
    doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
    styles = getSampleStyleSheet()
    elements = []
    elements.append(Paragraph("Vendor & Contractor Tracker Report", styles["Title"]))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}", styles["Normal"]))
    elements.append(Spacer(1, 12))
    headers = ["Vendor", "Work Order", "Site", "Work Type", "Engineer", "Status", "Quality", "Accepted"]
    rows = [headers]
    for v in vendors:
        rows.append([v["vendor_name"], v["work_order"], v["site_name"], v["work_type"], v["engineer"], v["status"], str(v["quality_score"]), "Yes" if v["quality_accepted"] else "No"])
    t = Table(rows, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
    ]))
    elements.append(t)
    doc.build(elements)
    return filename
