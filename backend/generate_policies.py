"""Generate sample policy PDFs for testing."""
import os
from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "sample_policies")
os.makedirs(OUTPUT_DIR, exist_ok=True)

styles = getSampleStyleSheet()
title_style = ParagraphStyle("Title2", parent=styles["Title"], fontSize=18, textColor=colors.HexColor("#e67e22"))
heading = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=14, spaceBefore=16, spaceAfter=8)
body = styles["BodyText"]
body.spaceAfter = 8


def build_pdf(filename, title, sections):
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=inch, rightMargin=inch, topMargin=inch, bottomMargin=inch)
    elements = []
    elements.append(Paragraph(title, title_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e67e22"), spaceAfter=16))
    elements.append(Paragraph("CONFIDENTIAL — For internal use only", ParagraphStyle("Center", parent=body, alignment=TA_CENTER, textColor=colors.grey)))
    elements.append(Spacer(1, 16))

    for i, (heading_text, content) in enumerate(sections, 1):
        elements.append(Paragraph(f"{i}. {heading_text}", heading))
        elements.append(Paragraph(content, body))
        elements.append(Spacer(1, 6))

    doc.build(elements)
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "wb") as f:
        f.write(buf.getvalue())
    print(f"  + {filename} ({len(buf.getvalue())} bytes)")


# 1. Liability Policy
build_pdf("liability_policy.pdf", "Standard Liability Policy", [
    ("Scope of Liability", "The Service Provider's total aggregate liability under this agreement shall not exceed two (2) times the total contract value. This limitation applies to all claims arising from breach of contract, negligence, or any other cause of action."),
    ("Exclusions", "Neither party shall be liable for any indirect, incidental, special, consequential, or punitive damages, including but not limited to loss of profits, revenue, data, or business opportunity, regardless of whether such damages were foreseeable."),
    ("Indemnification", "Each party agrees to indemnify and hold harmless the other party from and against any third-party claims, damages, losses, and expenses arising from the indemnifying party's breach of this agreement, gross negligence, or willful misconduct."),
    ("Force Majeure", "Neither party shall be liable for any failure or delay in performance due to circumstances beyond its reasonable control, including but not limited to natural disasters, pandemics, government actions, strikes, or internet/telecommunications failures."),
    ("Insurance Requirements", "The Service Provider shall maintain professional liability insurance (errors and omissions) with a minimum coverage of $1,000,000 per occurrence and $2,000,000 aggregate for the duration of this agreement plus twelve (12) months following completion."),
    ("Data Breach Liability", "In the event of a data breach caused by the Service Provider's negligence, the Service Provider shall bear the costs of notification, credit monitoring for affected individuals (up to 12 months), and regulatory fines directly attributable to the breach, subject to the overall liability cap."),
])

# 2. Termination Policy
build_pdf("termination_policy.pdf", "Service Termination Policy", [
    ("Termination for Convenience", "Either party may terminate this agreement for any reason by providing thirty (30) calendar days' written notice to the other party. During the notice period, the Service Provider shall continue to perform services and the Client shall continue to pay for services rendered."),
    ("Termination for Cause", "Either party may terminate this agreement immediately upon written notice if the other party: (a) materially breaches the agreement and fails to cure within fifteen (15) days of written notice; (b) becomes insolvent or files for bankruptcy; (c) engages in illegal activities related to the services."),
    ("Effect of Termination", "Upon termination: (a) the Client shall pay for all services performed through the termination date; (b) the Service Provider shall deliver all work product completed to date; (c) each party shall return or destroy confidential information of the other party within thirty (30) days."),
    ("Transition Assistance", "Upon request, the Service Provider shall provide reasonable transition assistance for up to sixty (60) days following termination at the Service Provider's then-current hourly rates. This includes knowledge transfer, documentation, and handover to successor service providers."),
    ("Survival Clauses", "The following provisions shall survive termination: confidentiality obligations (3 years), indemnification, limitation of liability, intellectual property ownership, and any accrued payment obligations."),
])

# 3. Privacy Policy
build_pdf("privacy_policy.pdf", "Data Privacy & Protection Policy", [
    ("Data Collection", "We collect personal data necessary for service delivery, including: contact information (name, email, phone), company details, financial information for billing, usage analytics, and communication logs. Data is collected directly from users and through automated means (cookies, logs)."),
    ("Lawful Basis for Processing", "Personal data is processed under the following lawful bases as defined by GDPR Article 6: (a) contractual necessity — data required to perform services; (b) legitimate interest — analytics and service improvement; (c) consent — marketing communications; (d) legal obligation — tax and regulatory compliance."),
    ("Data Storage & Security", "All personal data is encrypted at rest (AES-256) and in transit (TLS 1.3). Data is stored in SOC2-certified data centers within the European Economic Area. Access is restricted to authorized personnel on a need-to-know basis with multi-factor authentication. Regular penetration testing and vulnerability assessments are conducted quarterly."),
    ("Data Subject Rights", "Individuals have the right to: (a) access their personal data; (b) rectification of inaccurate data; (c) erasure ('right to be forgotten'); (d) restriction of processing; (e) data portability; (f) object to processing; (g) not be subject to automated decision-making. Requests will be processed within 30 days."),
    ("Data Retention", "Personal data is retained for the duration of the business relationship plus three (3) years for legal compliance. Financial records are retained for seven (7) years. Data is securely deleted using industry-standard methods upon expiration of retention periods."),
    ("International Transfers", "When data is transferred outside the EEA, we ensure adequate protection through: Standard Contractual Clauses (SCCs), adequacy decisions, or binding corporate rules. A Data Protection Impact Assessment is conducted for high-risk transfers."),
    ("Breach Notification", "In the event of a personal data breach, we will notify the relevant supervisory authority within 72 hours and affected individuals without undue delay when the breach is likely to result in a high risk to their rights and freedoms."),
])

# 4. NDA
build_pdf("nda_template.pdf", "Mutual Non-Disclosure Agreement", [
    ("Definition of Confidential Information", "Confidential Information means any non-public information disclosed by either party, including but not limited to: trade secrets, business plans, financial data, customer lists, technical specifications, source code, algorithms, pricing strategies, marketing plans, and any information marked as 'Confidential' or that a reasonable person would understand to be confidential."),
    ("Obligations of Receiving Party", "The Receiving Party agrees to: (a) hold Confidential Information in strict confidence; (b) not disclose to third parties without prior written consent; (c) use only for the purpose of evaluating or performing under the business relationship; (d) limit internal access to employees with a need to know; (e) protect with the same degree of care as its own confidential information, but no less than reasonable care."),
    ("Exclusions", "Confidential Information does not include information that: (a) is or becomes publicly available through no fault of the Receiving Party; (b) was already known to the Receiving Party; (c) is independently developed without reference to Confidential Information; (d) is received from a third party without restriction; (e) is required to be disclosed by law, provided reasonable notice is given."),
    ("Term and Duration", "This Agreement remains in effect for two (2) years from the Effective Date. Confidentiality obligations survive for three (3) years after termination of this Agreement or the underlying business relationship, whichever is later."),
    ("Remedies", "The parties acknowledge that breach of this Agreement may cause irreparable harm for which monetary damages would be inadequate. The non-breaching party shall be entitled to seek injunctive relief in addition to any other remedies available at law or in equity."),
])

# 5. SLA
build_pdf("sla_template.pdf", "Service Level Agreement (SLA)", [
    ("Service Availability", "The Service Provider guarantees 99.9% uptime for all production services, measured monthly. Uptime is calculated as: (Total minutes in month - Downtime minutes) / Total minutes in month x 100. Scheduled maintenance windows (communicated 48 hours in advance) are excluded from downtime calculations."),
    ("Response Time Targets", "Incident Priority Levels: P1 (Critical - service down): Response within 15 minutes, resolution target 4 hours. P2 (Major - significant degradation): Response within 1 hour, resolution target 8 hours. P3 (Minor - limited impact): Response within 4 hours, resolution target 24 hours. P4 (Low - cosmetic/minor): Response within 1 business day, resolution target 5 business days."),
    ("Performance Metrics", "The following performance benchmarks apply: API response time < 200ms (p95), Page load time < 2 seconds, Database query time < 100ms (p95), Error rate < 0.1% of total requests. Metrics are monitored continuously and reported monthly."),
    ("Service Credits", "If monthly uptime falls below guaranteed levels, the Client is entitled to service credits: 99.0%-99.9% uptime: 10% credit on monthly fee. 95.0%-99.0% uptime: 25% credit. Below 95.0%: 50% credit. Credits are applied to the next invoice and do not exceed 50% of the monthly fee. Credits must be requested within 30 days."),
    ("Support Hours", "Standard support: Monday-Friday, 9:00 AM - 6:00 PM IST. Premium support (included in Enterprise tier): 24/7/365 coverage with dedicated support engineer. All support requests are tracked via ticketing system with full audit trail."),
    ("Reporting", "Monthly service reports include: uptime statistics, incident log with root cause analysis, performance metrics dashboard, capacity utilization, and upcoming maintenance schedule. Reports are delivered within 5 business days of month end."),
])

print(f"\n✅ Generated 5 sample policy PDFs in {OUTPUT_DIR}")
