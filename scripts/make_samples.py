"""Generate the FICTIONAL demonstration documents used by the VPA demo.

Every value here is invented for teaching. Deliberate traps for testing:
  * maximum spindle speed differs between the specification (12000 rpm) and the manual (10000 rpm)
  * several requirements have no acceptance criteria, or vague ones ("adequate", "TBD")
  * some risk scores are blank and must stay blank
"""
from pathlib import Path

from docx import Document
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

OUT = Path(__file__).resolve().parent.parent / "knowledge" / "equipment"
BANNER = "HERE AND NOW Medical Technology Company (fictional). FICTIONAL DEMONSTRATION DATA. Not for production use."
EQUIP = "Illustrative 5-axis CNC machining center 'DemoMill 5X' (fictional)"


def spec_pdf(path):
    st = getSampleStyleSheet()
    body = [Paragraph(BANNER, st["Italic"]), Paragraph("CNC Equipment Technical Specification", st["Title"]),
            Paragraph(f"Equipment: {EQUIP}. Document TS-CNC-001, revision A.", st["Normal"])]

    def h(t):
        body.append(Spacer(1, 8)); body.append(Paragraph(t, st["Heading2"]))

    def p(t):
        body.append(Paragraph(t, st["Normal"]))

    h("1 Operating Limits")
    p("The maximum spindle speed shall be 12000 rpm.")
    p("The coolant temperature shall be between 18 and 24 °C during machining.")
    p("Acceptance criterion: coolant temperature 18 to 24 °C measured at the supply tank.")
    p("The compressed air pressure shall be at least 6 bar at the machine inlet.")
    h("2 Performance")
    p("The positioning accuracy shall not exceed 0.005 mm on the X, Y and Z axes.")
    p("Acceptance criterion: positioning error no more than 0.005 mm on each of the X, Y and Z axes.")
    p("The machine shall provide adequate surface finish on titanium alloy implant blanks.")
    h("3 Safety")
    p("The guard door interlock shall stop spindle rotation when the door is opened.")
    p("Acceptance criterion: spindle rotation stops when the guard door is opened in automatic mode.")
    p("An emergency stop button shall be accessible from the operator position.")
    body.append(PageBreak())
    h("4 Installation and Environment")
    p("The machine shall be installed on a level foundation specified by the manufacturer.")
    p("The ambient temperature shall be between 18 and 24 °C.")
    p("The relative humidity should be below 60 %.")
    p("The supply voltage shall be 400 V three-phase.")
    h("5 Controls")
    p("The control system shall record alarm history with date and time.")
    p("The machine shall raise an alarm when coolant level is low.")
    SimpleDocTemplate(str(path), pagesize=A4).build(body)


def manual_docx(path):
    d = Document()
    d.add_paragraph(BANNER)
    d.add_heading("DemoMill 5X Operating Manual (fictional manufacturer)", 0)
    d.add_heading("Safe operation", 1)
    d.add_paragraph("Do not exceed a maximum spindle speed of 10000 rpm with the standard tool holder.")
    d.add_paragraph("Operators should warm up the spindle before the first cut of the shift.")
    d.add_paragraph("Guard doors must be closed before starting an automatic cycle.")
    d.add_heading("Maintenance", 1)
    d.add_paragraph("We recommend checking way lubrication level weekly.")
    d.add_paragraph("Coolant filters should be replaced every 500 operating hours.")
    d.save(path)


def calibration_docx(path):
    d = Document()
    d.add_paragraph(BANNER)
    d.add_heading("Equipment Calibration Requirements", 0)
    d.add_heading("Instruments", 1)
    t = d.add_table(rows=1, cols=4)
    for i, h in enumerate(["Parameter", "Instrument", "Calibration interval", "Requirement"]):
        t.rows[0].cells[i].text = h
    for row in [
        ("Coolant temperature", "Calibrated digital thermometer", "12 months",
         "The coolant temperature sensor shall be calibrated before qualification."),
        ("Positioning accuracy", "Laser interferometer", "12 months",
         "The axis measuring instrument shall have a current calibration certificate."),
        ("Spindle speed", "Optical tachometer", "12 months",
         "The tachometer shall have a current calibration certificate."),
        ("Compressed air pressure", "Calibrated pressure gauge", "",
         "The inlet pressure gauge shall be calibrated."),
    ]:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = v
    d.save(path)


def _xlsx(path, title, header, rows):
    wb = Workbook()
    ws = wb.active
    ws.title = title
    ws.append([BANNER])
    ws.append(header)
    for r in rows:
        ws.append(r)
    for c in ws[2]:
        c.font = Font(bold=True)
    for col, w in zip("ABCDEFGHI", (12, 62, 52, 10, 24, 14, 14, 14, 30)):
        ws.column_dimensions[col].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    wb.save(path)


def checklist_xlsx(path):
    _xlsx(path, "Installation checklist", ["Item ID", "Requirement", "Acceptance Criteria", "Stage"], [
        ["IC-01", "The equipment nameplate shall match the purchase order model and serial number.",
         "Nameplate model and serial number are identical to the purchase order.", "IQ"],
        ["IC-02", "Utility connections shall be labeled.", "Every utility connection carries a legible label.", "IQ"],
        ["IC-03", "The machine foundation shall be level.", "", "IQ"],
        ["IC-04", "The operating manual and electrical drawings shall be available at the machine.",
         "Current revisions of both documents are present.", "IQ"],
        ["IC-05", "Protective earth connection shall be verified.", "TBD", "IQ"],
    ])


def requirements_xlsx(path):
    _xlsx(path, "Validation requirements",
          ["Item ID", "Requirement", "Acceptance Criteria", "Stage", "Verification Method", "Criticality"], [
              ["URS-01", "The machine shall produce implant blank dimensions within the drawing tolerance.",
               "", "PQ", "Dimensional inspection of production samples", "High"],
              ["URS-02", "The machine shall run three consecutive production batches without unplanned stoppage.",
               "Three consecutive batches complete with zero unplanned stoppages.", "PQ", "Observation", "High"],
              ["URS-03", "The control system shall prevent program changes by unauthorized users.",
               "A user without engineer rights cannot save a program change.", "OQ", "Functional test", "Medium"],
              ["URS-04", "The coolant system shall be easy to clean.", "", "DQ", "Design review", "Low"],
          ])


def risk_xlsx(path):
    _xlsx(path, "Risk assessment (sample)",
          ["Risk ID", "Risk Description", "Failure Mode", "Effect", "Severity", "Occurrence", "Detectability",
           "Mitigation"], [
              ["RA-01", "Spindle speed deviation", "Spindle runs faster or slower than programmed",
               "Surface finish or dimensional defects", 7, 3, 4, "Periodic speed verification"],
              ["RA-02", "Coolant temperature drift", "Coolant outside the operating range",
               "Thermal growth causing dimensional error", 6, None, None, "Temperature monitoring"],
              ["RA-03", "Guard interlock failure", "Interlock does not stop the spindle",
               "Operator injury", 9, 2, 3, "Interlock test at start of qualification"],
          ])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    spec_pdf(OUT / "01_technical_specification.pdf")
    checklist_xlsx(OUT / "02_installation_checklist.xlsx")
    manual_docx(OUT / "03_operating_manual.docx")
    calibration_docx(OUT / "04_calibration_requirements.docx")
    risk_xlsx(OUT / "05_sample_risk_assessment.xlsx")
    requirements_xlsx(OUT / "06_validation_requirements.xlsx")
    print("wrote", len(list(OUT.iterdir())), "documents to", OUT)


if __name__ == "__main__":
    main()
