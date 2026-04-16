"""
Seed rich dummy data for seller dashboards.
Adds proposals from multiple buyers to each seller's services,
notifications, and messages.
"""
import asyncio
import random
from datetime import datetime, timezone, timedelta

from sqlalchemy import select
from app.db.session import async_session_factory
from app.models.user import User
from app.models.service import Service
from app.models.requirement import Requirement
from app.models.proposal import Proposal, ProposalVersion
from app.models.notification import Notification
from app.models.message import Message
from app.core.security import hash_password

PASSWORD = hash_password("Test1234!")

# Extra buyers to create volume
EXTRA_BUYERS = [
    {"name": "Rahul Kapoor", "email": "rahul@nexgentech.in", "company": "NexGen Technologies", "industry": "Technology"},
    {"name": "Meera Jain", "email": "meera@urbanretail.co", "company": "Urban Retail Group", "industry": "Manufacturing"},
    {"name": "Siddharth Rao", "email": "sid@finsecure.in", "company": "FinSecure Solutions", "industry": "Finance"},
    {"name": "Ananya Mishra", "email": "ananya@medplus.co", "company": "MedPlus Healthcare", "industry": "Healthcare"},
    {"name": "Karan Malhotra", "email": "karan@swiftlogistics.in", "company": "Swift Logistics", "industry": "Manufacturing"},
    {"name": "Pooja Deshmukh", "email": "pooja@edulearn.co", "company": "EduLearn Platform", "industry": "Technology"},
    {"name": "Nikhil Saxena", "email": "nikhil@greenpower.in", "company": "GreenPower Energy", "industry": "Manufacturing"},
    {"name": "Divya Krishnan", "email": "divya@travelease.co", "company": "TravelEase India", "industry": "Technology"},
]

DEAL_STATUSES = ["PROPOSAL_SENT", "COUNTERED", "ACCEPTED", "REJECTED", "SIGNED", "CLOSED"]
PAYMENT_TERMS = ["NET-30", "NET-60", "Milestone", "Upfront", "Monthly"]

INQUIRY_MESSAGES = [
    "Hi, we're interested in your {service} service. Can you share more details about enterprise pricing?",
    "We have an urgent requirement for {service}. What's your earliest availability?",
    "I saw your listing for {service}. We need this for our Q3 project. Budget is around ${budget}K.",
    "Can you handle {service} for a team of 500+ employees? What would the timeline look like?",
    "We're evaluating vendors for {service}. What differentiates your offering from competitors?",
    "Looking for {service} — do you offer any pilot or proof-of-concept engagement?",
    "Our board has approved budget for {service}. We'd like to move quickly. When can we start?",
    "We need {service} with SOC2 compliance. Can you confirm your certification status?",
]

REPLY_MESSAGES = [
    "Thanks for reaching out! I'd be happy to discuss our {service} offering. For enterprise clients, we typically customize pricing based on scope.",
    "Great timing! We have availability starting next month. Let me put together a tailored proposal for you.",
    "That budget range works well for our Standard tier. I'll send over a detailed proposal with timeline and deliverables.",
    "Absolutely, we've handled similar scale projects before. Typical timeline is {timeline} days. I'll share some case studies.",
    "Our key differentiator is our AI-powered approach and certified team. We have a 98% client satisfaction rate.",
    "Yes, we offer a 2-week pilot at a reduced rate. It's a great way to evaluate our quality before committing to a full engagement.",
    "Excellent! We can kick off within 2 weeks of contract signing. I'll prepare the proposal right away.",
    "Yes, we are SOC2 Type II certified. I'll include our certification documents with the proposal.",
]

NOTIF_TEMPLATES = [
    ("proposal_received", "New Proposal from {buyer}", "{buyer} sent a ${price:,.0f} proposal for {service}."),
    ("counter_received", "Counter-Proposal from {buyer}", "{buyer} countered at ${price:,.0f} for {service}. Review the new terms."),
    ("proposal_accepted", "Proposal Accepted!", "{buyer} accepted your proposal for {service} at ${price:,.0f}."),
    ("contract_signed", "Contract Signed", "Contract with {buyer} for {service} is fully signed."),
    ("new_message", "New Message from {buyer}", "{buyer} sent you a message about {service}."),
    ("deal_closed", "Deal Completed", "Your deal with {buyer} for {service} has been marked as complete."),
]


async def seed():
    async with async_session_factory() as db:
        # Get all sellers
        result = await db.execute(select(User).where(User.role == "seller"))
        sellers = result.scalars().all()

        # Get existing buyers
        result = await db.execute(select(User).where(User.role == "buyer"))
        existing_buyers = result.scalars().all()

        # Create extra buyers
        all_buyers = list(existing_buyers)
        for b in EXTRA_BUYERS:
            existing = await db.execute(select(User).where(User.email == b["email"]))
            user = existing.scalar_one_or_none()
            if user:
                all_buyers.append(user)
                continue
            user = User(
                email=b["email"], password_hash=PASSWORD, name=b["name"],
                company_name=b["company"], industry=b["industry"],
                role="buyer", is_verified=True, is_active=True,
            )
            db.add(user)
            await db.flush()
            all_buyers.append(user)
            print(f"  + Buyer: {b['company']}")

        print(f"\n  Total buyers: {len(all_buyers)}, sellers: {len(sellers)}")

        proposals_created = 0
        notifications_created = 0
        messages_created = 0

        for seller in sellers:
            # Get this seller's services
            svc_result = await db.execute(
                select(Service).where(Service.seller_id == seller.id, Service.is_active == True)
            )
            services = svc_result.scalars().all()
            if not services:
                continue

            # Check how many proposals this seller already has
            existing_props = await db.execute(
                select(Proposal).where(Proposal.seller_id == seller.id)
            )
            existing_count = len(existing_props.scalars().all())

            # Create proposals from random buyers to each service
            target_proposals = random.randint(6, 12) - existing_count
            if target_proposals <= 0:
                print(f"  ~ {seller.company_name}: already has enough proposals")
                continue

            # Pick random buyers (not the seller themselves)
            buyer_pool = [b for b in all_buyers if b.id != seller.id]
            selected_buyers = random.sample(buyer_pool, min(target_proposals, len(buyer_pool)))

            for buyer in selected_buyers:
                service = random.choice(services)
                status = random.choice(DEAL_STATUSES)

                # Create a requirement for this buyer if needed
                req_check = await db.execute(
                    select(Requirement).where(
                        Requirement.buyer_id == buyer.id,
                        Requirement.category == service.category
                    ).limit(1)
                )
                req = req_check.scalar_one_or_none()
                if not req:
                    req = Requirement(
                        buyer_id=buyer.id,
                        raw_text=f"Looking for {service.category} services — {service.subcategory}",
                        category=service.category,
                        subcategory=service.subcategory,
                        budget_min=service.base_price * 0.7,
                        budget_max=service.base_price * 1.3,
                        currency="USD",
                        timeline_days=random.randint(30, 120),
                        priority=random.choice(["high", "medium", "low"]),
                        status="matched",
                    )
                    db.add(req)
                    await db.flush()

                # Check if proposal already exists between this buyer+service
                existing = await db.execute(
                    select(Proposal).where(
                        Proposal.buyer_id == buyer.id,
                        Proposal.service_id == service.id,
                    )
                )
                if existing.scalar_one_or_none():
                    continue

                # Price negotiation
                base = service.base_price
                buyer_price = round(base * random.uniform(0.75, 1.0), -2)
                seller_counter = round(base * random.uniform(0.9, 1.15), -2)
                final_price = round((buyer_price + seller_counter) / 2, -2)

                # Number of versions based on status
                if status in ("PROPOSAL_SENT",):
                    num_versions = 1
                elif status in ("COUNTERED",):
                    num_versions = random.randint(2, 3)
                else:
                    num_versions = random.randint(2, 4)

                days_ago = random.randint(1, 90)

                proposal = Proposal(
                    requirement_id=req.id,
                    service_id=service.id,
                    buyer_id=buyer.id,
                    seller_id=seller.id,
                    status=status,
                    current_version=num_versions,
                    created_at=datetime.now(timezone.utc) - timedelta(days=days_ago),
                )
                db.add(proposal)
                await db.flush()

                # Create versions
                prices = [buyer_price]
                if num_versions >= 2:
                    prices.append(seller_counter)
                if num_versions >= 3:
                    prices.append(round((buyer_price + seller_counter * 0.9) / 2, -2))
                if num_versions >= 4:
                    prices.append(final_price)

                for v_num in range(1, num_versions + 1):
                    is_buyer = v_num % 2 == 1
                    pv = ProposalVersion(
                        proposal_id=proposal.id,
                        version_number=v_num,
                        proposed_by=buyer.id if is_buyer else seller.id,
                        price=prices[min(v_num - 1, len(prices) - 1)],
                        timeline_days=random.randint(30, 120),
                        payment_terms=random.choice(PAYMENT_TERMS),
                        liability_clause="Liability limited to 2x total contract value. Neither party liable for consequential damages.",
                        termination_clause="Either party may terminate with 30 days written notice. Early termination fees apply.",
                        created_at=datetime.now(timezone.utc) - timedelta(days=days_ago - v_num),
                    )
                    db.add(pv)

                proposals_created += 1

                # Notification for seller
                tmpl = random.choice(NOTIF_TEMPLATES)
                db.add(Notification(
                    user_id=seller.id,
                    type=tmpl[0],
                    title=tmpl[1].format(buyer=buyer.company_name, price=final_price, service=service.title[:30]),
                    message=tmpl[2].format(buyer=buyer.company_name, price=final_price, service=service.title[:30]),
                    link="/dashboard/seller/proposals",
                    is_read=random.choice([True, True, False]),
                    created_at=datetime.now(timezone.utc) - timedelta(days=random.randint(0, 30)),
                ))
                notifications_created += 1

                # Messages between buyer and seller
                svc_short = service.subcategory or service.category
                budget_k = int(buyer_price / 1000)
                msg_pairs = random.randint(1, 3)
                for m_idx in range(msg_pairs):
                    inquiry = random.choice(INQUIRY_MESSAGES).format(service=svc_short, budget=budget_k)
                    reply = random.choice(REPLY_MESSAGES).format(service=svc_short, timeline=random.randint(30, 90))

                    db.add(Message(
                        sender_id=buyer.id, receiver_id=seller.id, service_id=service.id,
                        content=inquiry, is_read=True,
                        created_at=datetime.now(timezone.utc) - timedelta(days=days_ago - m_idx, hours=random.randint(8, 20)),
                    ))
                    db.add(Message(
                        sender_id=seller.id, receiver_id=buyer.id, service_id=service.id,
                        content=reply, is_read=random.choice([True, False]),
                        created_at=datetime.now(timezone.utc) - timedelta(days=days_ago - m_idx, hours=random.randint(8, 20) + 2),
                    ))
                    messages_created += 2

            print(f"  + {seller.company_name}: seeded proposals")

        await db.commit()
        print(f"\n✅ Seller data seeded!")
        print(f"   {proposals_created} new proposals")
        print(f"   {notifications_created} notifications")
        print(f"   {messages_created} messages")


if __name__ == "__main__":
    asyncio.run(seed())
