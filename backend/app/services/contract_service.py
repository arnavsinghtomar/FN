import hashlib
import os
import uuid
from datetime import datetime, timezone
from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.proposal import Proposal, ProposalVersion
from app.models.contract import Contract, Signature
from app.models.user import User
from app.models.service import Service
from app.core.exceptions import NotFoundError, InvalidStateTransition, ForbiddenError

CONTRACTS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "contracts")
os.makedirs(CONTRACTS_DIR, exist_ok=True)


async def generate_contract(proposal_id: str, db: AsyncSession) -> Contract:
    """Generate a PDF contract from an accepted proposal."""
    result = await db.execute(
        select(Proposal)
        .where(Proposal.id == proposal_id, Proposal.status == "ACCEPTED")
        .options(
            selectinload(Proposal.versions),
            selectinload(Proposal.buyer),
            selectinload(Proposal.seller),
            selectinload(Proposal.service),
        )
    )
    proposal = result.scalar_one_or_none()
    if not proposal:
        raise NotFoundError("Accepted proposal not found")

    # Get latest version terms
    latest = max(proposal.versions, key=lambda v: v.version_number)

    # Generate PDF
    filename = f"contract_{proposal.id}.pdf"
    filepath = os.path.join(CONTRACTS_DIR, filename)

    _build_pdf(filepath, proposal, latest)

    # Compute hash
    with open(filepath, "rb") as f:
        doc_hash = hashlib.sha256(f.read()).hexdigest()

    # Create contract record
    contract = Contract(
        proposal_id=proposal.id,
        status="PENDING_SIGNATURE",
        version="1.0",
        document_url=f"/api/v1/contracts/{proposal.id}/download",
        document_hash=doc_hash,
    )
    db.add(contract)
    await db.commit()
    await db.refresh(contract)

    return contract


async def record_signature(
    contract_id: str,
    user_id: str,
    signature_data: str,
    method: str,
    db: AsyncSession,
) -> dict:
    """Record a party's signature on a contract."""
    result = await db.execute(
        select(Contract).where(Contract.id == contract_id).options(selectinload(Contract.signatures))
    )
    contract = result.scalar_one_or_none()
    if not contract:
        raise NotFoundError("Contract not found")

    if contract.status != "PENDING_SIGNATURE":
        raise InvalidStateTransition("Contract is not pending signature")

    # Verify user is a party
    prop_result = await db.execute(select(Proposal).where(Proposal.id == contract.proposal_id))
    proposal = prop_result.scalar_one()
    user_uuid = uuid.UUID(user_id)
    if user_uuid not in (proposal.buyer_id, proposal.seller_id):
        raise ForbiddenError("Not a party to this contract")

    # Check not already signed by this user
    for sig in contract.signatures:
        if sig.user_id == user_uuid:
            return {"signed": True, "both_signed": _both_signed(contract, proposal), "message": "Already signed"}

    # Record signature
    sig = Signature(
        contract_id=contract.id,
        user_id=user_uuid,
        method=method,
        signature_data=signature_data,
    )
    db.add(sig)
    await db.flush()

    # Check if both parties signed
    contract.signatures.append(sig)
    both = _both_signed(contract, proposal)

    if both:
        contract.status = "SIGNED"
        proposal.status = "SIGNED"

    await db.commit()

    return {
        "signed": True,
        "both_signed": both,
        "message": "Contract fully signed. Deal is now active." if both else "Signature recorded. Waiting for the other party.",
    }


def _both_signed(contract: Contract, proposal: Proposal) -> bool:
    signer_ids = {sig.user_id for sig in contract.signatures}
    return proposal.buyer_id in signer_ids and proposal.seller_id in signer_ids


def _build_pdf(filepath: str, proposal: Proposal, version: ProposalVersion):
    """Build a professional contract PDF using ReportLab."""
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=inch, rightMargin=inch, topMargin=inch, bottomMargin=inch)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("ContractTitle", parent=styles["Title"], fontSize=18, spaceAfter=6)
    center_style = ParagraphStyle("Center", parent=styles["Normal"], alignment=TA_CENTER, spaceAfter=12)
    heading_style = ParagraphStyle("SectionHead", parent=styles["Heading2"], fontSize=13, spaceBefore=16, spaceAfter=8)
    body_style = styles["BodyText"]
    body_style.spaceAfter = 6

    elements = []

    # Title
    elements.append(Paragraph("SERVICE AGREEMENT", title_style))
    elements.append(Paragraph(f"Contract Date: {datetime.now(timezone.utc).strftime('%B %d, %Y')}", center_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e67e22"), spaceAfter=12))

    # Parties
    elements.append(Paragraph("1. Parties", heading_style))
    buyer_name = proposal.buyer.company_name if proposal.buyer else "Buyer"
    seller_name = proposal.seller.company_name if proposal.seller else "Seller"
    elements.append(Paragraph(f"<b>Buyer:</b> {buyer_name} ({proposal.buyer.name})", body_style))
    elements.append(Paragraph(f"<b>Seller:</b> {seller_name} ({proposal.seller.name})", body_style))

    # Service
    elements.append(Paragraph("2. Service Description", heading_style))
    svc_title = proposal.service.title if proposal.service else "Service"
    elements.append(Paragraph(f"<b>Service:</b> {svc_title}", body_style))
    if proposal.service:
        elements.append(Paragraph(f"{proposal.service.description[:500]}", body_style))

    # Terms
    elements.append(Paragraph("3. Commercial Terms", heading_style))
    terms_data = [
        ["Item", "Value"],
        ["Contract Price", f"${version.price:,.2f}"],
        ["Timeline", f"{version.timeline_days} days"],
        ["Payment Terms", version.payment_terms],
    ]
    t = Table(terms_data, colWidths=[2.5 * inch, 3.5 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e67e22")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cccccc")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f9f3ec")]),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 12))

    # Clauses
    elements.append(Paragraph("4. Liability", heading_style))
    elements.append(Paragraph(version.liability_clause, body_style))

    elements.append(Paragraph("5. Termination", heading_style))
    elements.append(Paragraph(version.termination_clause, body_style))

    if version.special_terms:
        elements.append(Paragraph("6. Special Terms", heading_style))
        elements.append(Paragraph(version.special_terms, body_style))

    # Signatures
    elements.append(Spacer(1, 40))
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.grey, spaceAfter=12))
    elements.append(Paragraph("Signatures", heading_style))

    sig_data = [
        ["Buyer", "Seller"],
        ["", ""],
        [f"Name: {proposal.buyer.name}" if proposal.buyer else "Name: ___________",
         f"Name: {proposal.seller.name}" if proposal.seller else "Name: ___________"],
        ["Signature: ___________________", "Signature: ___________________"],
        ["Date: ___________________", "Date: ___________________"],
    ]
    sig_table = Table(sig_data, colWidths=[3 * inch, 3 * inch])
    sig_table.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    elements.append(sig_table)

    doc.build(elements)

    with open(filepath, "wb") as f:
        f.write(buf.getvalue())
