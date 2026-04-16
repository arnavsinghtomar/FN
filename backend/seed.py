"""
Seed script — populates the database with rich dummy data.
Run: python seed.py
"""
import asyncio
from datetime import datetime, timezone, timedelta

from app.config import get_settings
from app.db.session import async_session_factory
from app.core.security import hash_password
from app.models.user import User
from app.models.service import Service, ServiceTier
from app.models.requirement import Requirement
from app.models.proposal import Proposal, ProposalVersion
from app.models.notification import Notification

settings = get_settings()

# ── Seller companies ──────────────────────────────────────

SELLERS = [
    {"name": "Rajesh Kumar", "email": "rajesh@cloudnova.in", "company": "CloudNova Solutions", "industry": "Cloud Services"},
    {"name": "Priya Sharma", "email": "priya@securefort.io", "company": "SecureFort Technologies", "industry": "Security"},
    {"name": "Amit Patel", "email": "amit@datawise.co", "company": "DataWise Analytics", "industry": "Data Analytics"},
    {"name": "Sneha Reddy", "email": "sneha@marketpulse.in", "company": "MarketPulse Digital", "industry": "Marketing"},
    {"name": "Vikram Singh", "email": "vikram@infraedge.io", "company": "InfraEdge Systems", "industry": "IT Consulting"},
    {"name": "Neha Gupta", "email": "neha@talentbridge.co", "company": "TalentBridge HR", "industry": "HR Services"},
    {"name": "Arjun Nair", "email": "arjun@codeforge.dev", "company": "CodeForge Labs", "industry": "Technology"},
    {"name": "Kavitha Iyer", "email": "kavitha@complianceai.in", "company": "ComplianceAI", "industry": "Security"},
    {"name": "Rohit Mehta", "email": "rohit@scaleops.io", "company": "ScaleOps Infrastructure", "industry": "Cloud Services"},
    {"name": "Deepika Joshi", "email": "deepika@brandcraft.co", "company": "BrandCraft Agency", "industry": "Marketing"},
]

BUYERS = [
    {"name": "Angad Singh", "email": "angad@techsolutions.in", "company": "Tech Solutions Pvt Ltd", "industry": "Technology"},
    {"name": "Taniya Sumbul", "email": "taniya@retailmax.co", "company": "RetailMax India", "industry": "Manufacturing"},
    {"name": "Yash Tiwari", "email": "yash@financeplus.in", "company": "FinancePlus Corp", "industry": "Finance"},
    {"name": "Priyanshi Verma", "email": "priyanshi@healthnet.co", "company": "HealthNet Systems", "industry": "Healthcare"},
    {"name": "Arnav Singh", "email": "arnav@logipro.in", "company": "LogiPro Enterprises", "industry": "Manufacturing"},
]

# ── Services catalog ──────────────────────────────────────

SERVICES = [
    # CloudNova Solutions
    {
        "seller_email": "rajesh@cloudnova.in",
        "title": "Enterprise Cloud Migration Service",
        "category": "Cloud Services", "subcategory": "Cloud Migration",
        "description": "Complete enterprise cloud migration from on-premise to AWS, Azure, or GCP. Our certified team handles assessment, planning, execution, and post-migration validation. We've successfully migrated 10,000+ VMs across 50 enterprise clients with zero data loss. Includes 24/7 support during migration window, automated testing, rollback procedures, and detailed documentation. SOC2 and ISO 27001 certified process.",
        "base_price": 45000, "pricing_model": "fixed",
        "timeline_min": 60, "timeline_max": 120,
        "regions": ["North America", "Europe", "Asia Pacific"],
        "certifications": ["SOC2", "ISO27001", "AWS Partner"],
        "tiers": [
            {"name": "Starter", "price": 15000, "description": "Up to 20 VMs, single cloud target"},
            {"name": "Business", "price": 45000, "description": "Up to 200 VMs, multi-cloud support"},
            {"name": "Enterprise", "price": 120000, "description": "Unlimited VMs, dedicated team, 24/7 support"},
        ],
    },
    {
        "seller_email": "rajesh@cloudnova.in",
        "title": "Cloud Infrastructure Optimization",
        "category": "Cloud Services", "subcategory": "Cost Optimization",
        "description": "Reduce your cloud spend by 30-50% with our AI-powered infrastructure optimization service. We analyze your AWS/Azure/GCP usage patterns, identify waste, right-size instances, implement reserved capacity strategies, and set up automated scaling policies. Includes monthly cost reports, anomaly detection alerts, and FinOps best practices training for your team. Typical ROI is 3-5x within the first quarter.",
        "base_price": 8000, "pricing_model": "monthly",
        "timeline_min": 30, "timeline_max": 90,
        "regions": ["North America", "Europe"],
        "certifications": ["AWS Partner", "FinOps Certified"],
        "tiers": [
            {"name": "Audit", "price": 5000, "description": "One-time cost audit and recommendations"},
            {"name": "Managed", "price": 8000, "description": "Monthly optimization with dedicated analyst"},
            {"name": "Premium", "price": 15000, "description": "Full FinOps-as-a-service with 24/7 monitoring"},
        ],
    },
    {
        "seller_email": "rohit@scaleops.io",
        "title": "Kubernetes Managed Service",
        "category": "Cloud Services", "subcategory": "Container Orchestration",
        "description": "End-to-end Kubernetes cluster management including setup, monitoring, scaling, security hardening, and CI/CD pipeline integration. We handle EKS, AKS, and GKE deployments with GitOps workflows using ArgoCD. Includes Prometheus/Grafana observability stack, Istio service mesh configuration, and automated cluster upgrades. Our SRE team provides 99.99% uptime SLA with incident response under 15 minutes.",
        "base_price": 12000, "pricing_model": "monthly",
        "timeline_min": 14, "timeline_max": 45,
        "regions": ["North America", "Europe", "Asia Pacific"],
        "certifications": ["CKA", "CKAD", "AWS Partner"],
        "tiers": [
            {"name": "Basic", "price": 6000, "description": "Single cluster, up to 20 nodes"},
            {"name": "Pro", "price": 12000, "description": "Multi-cluster, up to 100 nodes, service mesh"},
            {"name": "Enterprise", "price": 25000, "description": "Unlimited clusters, dedicated SRE team"},
        ],
    },

    # SecureFort Technologies
    {
        "seller_email": "priya@securefort.io",
        "title": "Comprehensive Penetration Testing",
        "category": "Security", "subcategory": "Penetration Testing",
        "description": "OWASP-aligned penetration testing covering web applications, APIs, mobile apps, and network infrastructure. Our OSCP/CEH-certified ethical hackers simulate real-world attack scenarios including SQL injection, XSS, CSRF, authentication bypass, and privilege escalation. Deliverables include a detailed vulnerability report with CVSS scores, proof-of-concept exploits, remediation guidance, and a free re-test within 30 days. We follow responsible disclosure practices.",
        "base_price": 18000, "pricing_model": "fixed",
        "timeline_min": 14, "timeline_max": 30,
        "regions": ["North America", "Europe", "Asia Pacific"],
        "certifications": ["SOC2", "ISO27001", "OSCP", "CEH"],
        "tiers": [
            {"name": "Web App", "price": 8000, "description": "Single web application assessment"},
            {"name": "Full Stack", "price": 18000, "description": "Web + API + infrastructure testing"},
            {"name": "Red Team", "price": 45000, "description": "Full adversary simulation with social engineering"},
        ],
    },
    {
        "seller_email": "priya@securefort.io",
        "title": "SOC2 Compliance Program",
        "category": "Security", "subcategory": "Compliance",
        "description": "End-to-end SOC2 Type I and Type II compliance program. We assess your current security posture, identify gaps against SOC2 Trust Service Criteria, implement required controls, policies, and procedures, and prepare you for auditor examination. Includes employee security awareness training, vendor risk management framework, incident response plan development, and continuous compliance monitoring dashboard. Average time to SOC2 Type I: 3 months.",
        "base_price": 35000, "pricing_model": "fixed",
        "timeline_min": 60, "timeline_max": 180,
        "regions": ["North America", "Europe"],
        "certifications": ["SOC2", "ISO27001", "CISA"],
        "tiers": [
            {"name": "Type I", "price": 25000, "description": "SOC2 Type I readiness and audit prep"},
            {"name": "Type II", "price": 35000, "description": "Full Type I + II program"},
            {"name": "Ongoing", "price": 50000, "description": "Type II + continuous compliance monitoring"},
        ],
    },
    {
        "seller_email": "kavitha@complianceai.in",
        "title": "GDPR Data Privacy Audit",
        "category": "Security", "subcategory": "Privacy Compliance",
        "description": "Comprehensive GDPR compliance assessment and remediation for organizations processing EU citizen data. Includes data mapping and inventory, lawful basis analysis, Data Protection Impact Assessments (DPIAs), privacy policy drafting, consent management framework setup, data subject rights automation, breach notification procedures, and DPO-as-a-service. Our AI-powered scanner automatically detects PII across databases, file shares, and cloud storage to ensure no data goes untracked.",
        "base_price": 22000, "pricing_model": "fixed",
        "timeline_min": 30, "timeline_max": 90,
        "regions": ["Europe", "North America"],
        "certifications": ["GDPR", "ISO27001", "CIPP/E"],
        "tiers": [
            {"name": "Assessment", "price": 12000, "description": "Gap analysis and roadmap"},
            {"name": "Implementation", "price": 22000, "description": "Full remediation program"},
            {"name": "DPO Service", "price": 35000, "description": "Implementation + ongoing DPO-as-a-service"},
        ],
    },

    # DataWise Analytics
    {
        "seller_email": "amit@datawise.co",
        "title": "Business Intelligence Dashboard Suite",
        "category": "Data Analytics", "subcategory": "BI & Reporting",
        "description": "Custom business intelligence solution built on modern data stack (dbt, Snowflake/BigQuery, Looker/Metabase). We design and implement executive dashboards, operational KPI trackers, sales pipeline analytics, and financial reporting suites. Includes ETL pipeline development, data warehouse modeling (star/snowflake schema), automated data quality checks, and user training. Self-service analytics empowers your team to create ad-hoc reports without SQL knowledge.",
        "base_price": 30000, "pricing_model": "fixed",
        "timeline_min": 30, "timeline_max": 90,
        "regions": ["North America", "Europe", "Asia Pacific"],
        "certifications": ["Google Cloud Partner", "Snowflake Partner"],
        "tiers": [
            {"name": "Starter", "price": 15000, "description": "5 dashboards, single data source"},
            {"name": "Professional", "price": 30000, "description": "15 dashboards, multi-source, ETL pipeline"},
            {"name": "Enterprise", "price": 60000, "description": "Unlimited dashboards, data warehouse, ML insights"},
        ],
    },
    {
        "seller_email": "amit@datawise.co",
        "title": "Predictive Analytics & ML Models",
        "category": "Data Analytics", "subcategory": "Machine Learning",
        "description": "Custom machine learning model development for business use cases: demand forecasting, customer churn prediction, price optimization, fraud detection, and recommendation engines. We handle the full ML lifecycle — data preparation, feature engineering, model training, hyperparameter tuning, validation, deployment on AWS SageMaker or GCP Vertex AI, and ongoing monitoring for model drift. Models are delivered with explainability reports (SHAP/LIME) and A/B testing frameworks.",
        "base_price": 50000, "pricing_model": "fixed",
        "timeline_min": 45, "timeline_max": 120,
        "regions": ["North America", "Europe"],
        "certifications": ["AWS ML Specialty", "Google Cloud ML"],
        "tiers": [
            {"name": "PoC", "price": 20000, "description": "Proof of concept with single model"},
            {"name": "Production", "price": 50000, "description": "Production-ready model with monitoring"},
            {"name": "Platform", "price": 100000, "description": "End-to-end ML platform with multiple models"},
        ],
    },

    # MarketPulse Digital
    {
        "seller_email": "sneha@marketpulse.in",
        "title": "Full-Stack Digital Marketing Campaign",
        "category": "Marketing", "subcategory": "Digital Marketing",
        "description": "360-degree digital marketing service covering SEO, SEM, social media marketing, content strategy, email automation, and conversion rate optimization. We manage Google Ads, Meta Ads, LinkedIn campaigns with AI-powered bid optimization. Includes content calendar creation, blog writing (8 posts/month), social media management across 4 platforms, monthly performance reports with ROI attribution, and dedicated account manager. Average client sees 3x ROAS within 6 months.",
        "base_price": 5000, "pricing_model": "monthly",
        "timeline_min": 90, "timeline_max": 365,
        "regions": ["North America", "Europe", "Asia Pacific"],
        "certifications": ["Google Ads Certified", "Meta Blueprint", "HubSpot"],
        "tiers": [
            {"name": "Growth", "price": 3000, "description": "SEO + 2 ad platforms, 4 blog posts/month"},
            {"name": "Scale", "price": 5000, "description": "Full stack, 4 platforms, 8 posts/month"},
            {"name": "Enterprise", "price": 12000, "description": "Dedicated team, custom strategy, unlimited content"},
        ],
    },
    {
        "seller_email": "deepika@brandcraft.co",
        "title": "Brand Identity & Design System",
        "category": "Marketing", "subcategory": "Branding",
        "description": "Complete brand identity design including logo design (5 concepts, unlimited revisions), brand guidelines document, color palette, typography system, iconography, business card design, letterhead, email signature, social media kit (templates for Instagram, LinkedIn, Twitter), pitch deck template, and website UI kit. We conduct brand workshops to understand your values, audience, and positioning. Deliverables include all source files (Figma, AI, SVG) with full commercial rights.",
        "base_price": 15000, "pricing_model": "fixed",
        "timeline_min": 21, "timeline_max": 45,
        "regions": ["North America", "Europe", "Asia Pacific"],
        "certifications": [],
        "tiers": [
            {"name": "Essential", "price": 8000, "description": "Logo + brand guidelines + business cards"},
            {"name": "Professional", "price": 15000, "description": "Full identity + social media kit + pitch deck"},
            {"name": "Premium", "price": 30000, "description": "Everything + website design + motion graphics"},
        ],
    },

    # InfraEdge Systems
    {
        "seller_email": "vikram@infraedge.io",
        "title": "IT Strategy & Digital Transformation Consulting",
        "category": "IT Consulting", "subcategory": "Digital Transformation",
        "description": "Strategic IT consulting to modernize your technology stack and business processes. We assess your current IT landscape, identify automation opportunities, design target architecture, build transformation roadmaps, and provide program management. Specialties include legacy system modernization, API-first architecture design, microservices migration, DevOps maturity assessment, and technology vendor evaluation. Our consultants have 15+ years of enterprise experience across Fortune 500 companies.",
        "base_price": 25000, "pricing_model": "fixed",
        "timeline_min": 30, "timeline_max": 90,
        "regions": ["North America", "Europe"],
        "certifications": ["TOGAF", "ITIL", "AWS Solutions Architect"],
        "tiers": [
            {"name": "Assessment", "price": 15000, "description": "Current state analysis + roadmap"},
            {"name": "Advisory", "price": 25000, "description": "Assessment + architecture design + vendor selection"},
            {"name": "Embedded CTO", "price": 50000, "description": "Fractional CTO for 6 months with full execution"},
        ],
    },
    {
        "seller_email": "vikram@infraedge.io",
        "title": "DevOps Pipeline & CI/CD Setup",
        "category": "IT Consulting", "subcategory": "DevOps",
        "description": "Complete DevOps transformation including CI/CD pipeline design and implementation using GitHub Actions, GitLab CI, or Jenkins. We set up infrastructure-as-code with Terraform/Pulumi, container orchestration with Docker and Kubernetes, monitoring with Datadog/New Relic, log aggregation with ELK stack, and automated security scanning (SAST/DAST). Includes runbook documentation, team training, and 3 months of post-implementation support.",
        "base_price": 20000, "pricing_model": "fixed",
        "timeline_min": 21, "timeline_max": 60,
        "regions": ["North America", "Europe", "Asia Pacific"],
        "certifications": ["AWS DevOps Pro", "Kubernetes CKA", "Terraform Associate"],
        "tiers": [
            {"name": "Pipeline", "price": 10000, "description": "CI/CD setup for single project"},
            {"name": "Platform", "price": 20000, "description": "Full DevOps platform with IaC and monitoring"},
            {"name": "Transformation", "price": 40000, "description": "Org-wide DevOps culture transformation"},
        ],
    },

    # TalentBridge HR
    {
        "seller_email": "neha@talentbridge.co",
        "title": "Technical Recruitment & Staffing",
        "category": "HR Services", "subcategory": "Recruitment",
        "description": "Specialized technical recruitment for software engineers, data scientists, DevOps engineers, product managers, and engineering leaders. Our AI-powered sourcing platform screens 50,000+ candidate profiles to find the best fit. Service includes job description optimization, multi-channel sourcing (LinkedIn, GitHub, Stack Overflow, referral networks), technical screening (coding assessments + system design interviews), culture fit evaluation, offer negotiation support, and 90-day replacement guarantee.",
        "base_price": 12000, "pricing_model": "fixed",
        "timeline_min": 14, "timeline_max": 45,
        "regions": ["North America", "Europe", "Asia Pacific"],
        "certifications": [],
        "tiers": [
            {"name": "Single Hire", "price": 8000, "description": "One position, up to 3 candidates shortlisted"},
            {"name": "Team Build", "price": 12000, "description": "Up to 5 positions, dedicated recruiter"},
            {"name": "RPO", "price": 25000, "description": "Recruitment process outsourcing, unlimited hires/month"},
        ],
    },
    {
        "seller_email": "neha@talentbridge.co",
        "title": "Employee Engagement & Culture Program",
        "category": "HR Services", "subcategory": "Employee Engagement",
        "description": "Design and implement a comprehensive employee engagement program. Includes pulse survey platform setup (15Five/Culture Amp integration), quarterly engagement assessments, manager coaching workshops, recognition and rewards system design, DEI (Diversity, Equity, Inclusion) strategy, remote work policy framework, and wellness program. We analyze engagement data to identify flight risks and recommend targeted interventions. Average improvement: 25% increase in engagement scores within 6 months.",
        "base_price": 18000, "pricing_model": "fixed",
        "timeline_min": 30, "timeline_max": 90,
        "regions": ["North America", "Europe"],
        "certifications": ["SHRM-SCP"],
        "tiers": [
            {"name": "Survey", "price": 8000, "description": "Engagement assessment + action plan"},
            {"name": "Program", "price": 18000, "description": "Full program design + implementation"},
            {"name": "Managed", "price": 30000, "description": "Ongoing engagement management + quarterly reviews"},
        ],
    },

    # CodeForge Labs
    {
        "seller_email": "arjun@codeforge.dev",
        "title": "Custom SaaS Application Development",
        "category": "Technology", "subcategory": "Software Development",
        "description": "Full-cycle SaaS product development from ideation to launch. Tech stack: React/Next.js frontend, Node.js/Python backend, PostgreSQL/MongoDB database, deployed on AWS/GCP with auto-scaling. We cover product discovery, UX/UI design (Figma), agile development (2-week sprints), automated testing (unit + integration + E2E), CI/CD pipeline, production deployment, and 6 months of post-launch support. Includes Stripe payment integration, multi-tenancy architecture, role-based access control, and API documentation.",
        "base_price": 80000, "pricing_model": "fixed",
        "timeline_min": 90, "timeline_max": 180,
        "regions": ["North America", "Europe", "Asia Pacific"],
        "certifications": ["AWS Partner", "ISO27001"],
        "tiers": [
            {"name": "MVP", "price": 35000, "description": "Core features, 8-week delivery"},
            {"name": "Full Product", "price": 80000, "description": "Complete product with integrations"},
            {"name": "Scale", "price": 150000, "description": "Enterprise-grade with dedicated team"},
        ],
    },
    {
        "seller_email": "arjun@codeforge.dev",
        "title": "Mobile App Development (iOS + Android)",
        "category": "Technology", "subcategory": "Mobile Development",
        "description": "Cross-platform mobile app development using React Native or Flutter. We build performant, native-feeling apps for both iOS and Android from a single codebase. Services include UX research, wireframing, UI design, development, push notifications (Firebase), analytics integration (Mixpanel/Amplitude), App Store/Play Store submission, and ASO (App Store Optimization). Includes offline-first architecture, biometric authentication, and deep linking support.",
        "base_price": 40000, "pricing_model": "fixed",
        "timeline_min": 60, "timeline_max": 120,
        "regions": ["North America", "Europe", "Asia Pacific"],
        "certifications": ["Google Developer", "Apple Developer"],
        "tiers": [
            {"name": "Lite", "price": 20000, "description": "5 screens, basic functionality"},
            {"name": "Standard", "price": 40000, "description": "15+ screens, push, analytics, offline"},
            {"name": "Premium", "price": 75000, "description": "Complex app with payments, chat, maps"},
        ],
    },
]

# ── Requirements from buyers ──────────────────────────────

REQUIREMENTS = [
    {
        "buyer_email": "angad@techsolutions.in",
        "raw_text": "We need to migrate our entire on-premise infrastructure (about 150 VMs) to AWS. Budget is 40-60K USD, needs to be done in 3 months. SOC2 compliance is mandatory. Provider must be in North America.",
        "category": "Cloud Services", "subcategory": "Cloud Migration",
        "budget_min": 40000, "budget_max": 60000, "timeline_days": 90,
        "geographic_constraint": "North America", "compliance_requirements": ["SOC2"],
        "scale_description": "150 virtual machines", "priority": "high",
    },
    {
        "buyer_email": "taniya@retailmax.co",
        "raw_text": "Looking for a digital marketing agency to handle our entire online presence. Need SEO, Google Ads, social media management. Budget around 3-6K per month, at least 6 month engagement.",
        "category": "Marketing", "subcategory": "Digital Marketing",
        "budget_min": 3000, "budget_max": 6000, "timeline_days": 180,
        "geographic_constraint": None, "compliance_requirements": [],
        "scale_description": "4 social media platforms + Google Ads", "priority": "medium",
    },
    {
        "buyer_email": "yash@financeplus.in",
        "raw_text": "We need a penetration test of our banking application and APIs. Must be done by OSCP certified testers. Budget up to 25K. Need it completed within 3 weeks. SOC2 and ISO27001 certified firm preferred.",
        "category": "Security", "subcategory": "Penetration Testing",
        "budget_min": 10000, "budget_max": 25000, "timeline_days": 21,
        "geographic_constraint": None, "compliance_requirements": ["SOC2", "ISO27001"],
        "scale_description": "1 web application + 15 API endpoints", "priority": "high",
    },
    {
        "buyer_email": "priyanshi@healthnet.co",
        "raw_text": "We're a healthcare company and need GDPR compliance for our European operations. Need data mapping, privacy policies, and DPO service. Budget 20-40K.",
        "category": "Security", "subcategory": "Privacy Compliance",
        "budget_min": 20000, "budget_max": 40000, "timeline_days": 60,
        "geographic_constraint": "Europe", "compliance_requirements": ["GDPR", "ISO27001"],
        "scale_description": "Healthcare data across 3 EU countries", "priority": "high",
    },
    {
        "buyer_email": "arnav@logipro.in",
        "raw_text": "Need a custom SaaS application for our logistics tracking. Should have real-time GPS tracking, route optimization, driver management, and customer portal. Budget 50-90K, timeline 4-6 months.",
        "category": "Technology", "subcategory": "Software Development",
        "budget_min": 50000, "budget_max": 90000, "timeline_days": 150,
        "geographic_constraint": None, "compliance_requirements": [],
        "scale_description": "Fleet of 200 vehicles, 50 drivers", "priority": "medium",
    },
]

PASSWORD = hash_password("Test1234!")


async def seed():
    async with async_session_factory() as db:
        # ── Create sellers ────────────────────────────────
        from sqlalchemy import select

        seller_map = {}
        for s in SELLERS:
            existing = await db.execute(select(User).where(User.email == s["email"]))
            user = existing.scalar_one_or_none()
            if user:
                seller_map[s["email"]] = user
                print(f"  ~ Seller exists: {s['company']} ({s['email']})")
                continue
            user = User(
                email=s["email"], password_hash=PASSWORD, name=s["name"],
                company_name=s["company"], industry=s["industry"],
                role="seller", is_verified=True, is_active=True,
            )
            db.add(user)
            await db.flush()
            seller_map[s["email"]] = user
            print(f"  + Seller: {s['company']} ({s['email']})")

        # ── Create buyers ─────────────────────────────────
        buyer_map = {}
        for b in BUYERS:
            existing = await db.execute(select(User).where(User.email == b["email"]))
            user = existing.scalar_one_or_none()
            if user:
                buyer_map[b["email"]] = user
                print(f"  ~ Buyer exists: {b['company']} ({b['email']})")
                continue
            user = User(
                email=b["email"], password_hash=PASSWORD, name=b["name"],
                company_name=b["company"], industry=b["industry"],
                role="buyer", is_verified=True, is_active=True,
            )
            db.add(user)
            await db.flush()
            buyer_map[b["email"]] = user
            print(f"  + Buyer: {b['company']} ({b['email']})")

        # ── Create services ───────────────────────────────
        service_map = {}
        for svc in SERVICES:
            seller = seller_map[svc["seller_email"]]
            existing = await db.execute(select(Service).where(Service.title == svc["title"], Service.seller_id == seller.id))
            ex_svc = existing.scalar_one_or_none()
            if ex_svc:
                service_map[svc["title"]] = ex_svc
                print(f"  ~ Service exists: {svc['title'][:50]}")
                continue
            service = Service(
                seller_id=seller.id,
                title=svc["title"], category=svc["category"], subcategory=svc["subcategory"],
                description=svc["description"], base_price=svc["base_price"],
                pricing_model=svc["pricing_model"],
                timeline_min_days=svc["timeline_min"], timeline_max_days=svc["timeline_max"],
                regions=svc["regions"], certifications=svc["certifications"],
                default_liability="Liability limited to 2x total contract value. Neither party shall be liable for indirect, incidental, or consequential damages.",
                default_termination="Either party may terminate with 30 calendar days written notice. Early termination fees apply for work already completed.",
                is_active=True,
            )
            db.add(service)
            await db.flush()

            for tier in svc["tiers"]:
                db.add(ServiceTier(service_id=service.id, name=tier["name"], price=tier["price"], description=tier["description"]))

            service_map[svc["title"]] = service
            print(f"  + Service: {svc['title']} (${svc['base_price']:,})")

        # ── Create requirements ───────────────────────────
        req_map = {}
        for req in REQUIREMENTS:
            buyer = buyer_map[req["buyer_email"]]
            existing = await db.execute(select(Requirement).where(Requirement.buyer_id == buyer.id, Requirement.category == req["category"]))
            ex_req = existing.scalar_one_or_none()
            if ex_req:
                req_map[req["buyer_email"]] = ex_req
                print(f"  ~ Requirement exists: {req['category']}")
                continue
            r = Requirement(
                buyer_id=buyer.id, raw_text=req["raw_text"],
                category=req["category"], subcategory=req["subcategory"],
                budget_min=req["budget_min"], budget_max=req["budget_max"],
                currency="USD", timeline_days=req["timeline_days"],
                geographic_constraint=req["geographic_constraint"],
                compliance_requirements=req["compliance_requirements"],
                scale_description=req["scale_description"],
                priority=req["priority"], status="matched",
            )
            db.add(r)
            await db.flush()
            req_map[req["buyer_email"]] = r
            print(f"  + Requirement: {req['category']} (${req['budget_min']:,}-${req['budget_max']:,})")

        # ── Create proposals in various states ────────────
        proposals_data = [
            # Angad's cloud migration — accepted deal
            {
                "buyer_email": "angad@techsolutions.in",
                "service_title": "Enterprise Cloud Migration Service",
                "status": "ACCEPTED",
                "versions": [
                    {"price": 50000, "timeline": 90, "payment": "NET-60", "by": "buyer"},
                    {"price": 55000, "timeline": 85, "payment": "NET-30", "by": "seller"},
                    {"price": 48000, "timeline": 85, "payment": "NET-30", "by": "buyer"},
                ],
            },
            # Taniya's marketing — countered
            {
                "buyer_email": "taniya@retailmax.co",
                "service_title": "Full-Stack Digital Marketing Campaign",
                "status": "COUNTERED",
                "versions": [
                    {"price": 4000, "timeline": 180, "payment": "Monthly", "by": "buyer"},
                    {"price": 5500, "timeline": 180, "payment": "Monthly", "by": "seller"},
                ],
            },
            # Yash's pentest — proposal sent
            {
                "buyer_email": "yash@financeplus.in",
                "service_title": "Comprehensive Penetration Testing",
                "status": "PROPOSAL_SENT",
                "versions": [
                    {"price": 15000, "timeline": 21, "payment": "Milestone", "by": "buyer"},
                ],
            },
            # Priyanshi's GDPR — signed
            {
                "buyer_email": "priyanshi@healthnet.co",
                "service_title": "GDPR Data Privacy Audit",
                "status": "SIGNED",
                "versions": [
                    {"price": 28000, "timeline": 60, "payment": "NET-30", "by": "buyer"},
                    {"price": 32000, "timeline": 75, "payment": "NET-30", "by": "seller"},
                    {"price": 30000, "timeline": 70, "payment": "NET-30", "by": "buyer"},
                ],
            },
            # Arnav's SaaS — draft
            {
                "buyer_email": "arnav@logipro.in",
                "service_title": "Custom SaaS Application Development",
                "status": "DRAFT",
                "versions": [
                    {"price": 70000, "timeline": 120, "payment": "Milestone", "by": "buyer"},
                ],
            },
        ]

        for pd in proposals_data:
            buyer = buyer_map[pd["buyer_email"]]
            service = service_map.get(pd["service_title"])
            req = req_map.get(pd["buyer_email"])
            if not req or not service:
                continue

            existing = await db.execute(select(Proposal).where(Proposal.buyer_id == buyer.id, Proposal.service_id == service.id))
            if existing.scalar_one_or_none():
                print(f"  ~ Proposal exists: {pd['service_title'][:40]}...")
                continue

            proposal = Proposal(
                requirement_id=req.id, service_id=service.id,
                buyer_id=buyer.id, seller_id=service.seller_id,
                status=pd["status"], current_version=len(pd["versions"]),
            )
            db.add(proposal)
            await db.flush()

            for i, v in enumerate(pd["versions"], 1):
                proposer = buyer.id if v["by"] == "buyer" else service.seller_id
                pv = ProposalVersion(
                    proposal_id=proposal.id, version_number=i, proposed_by=proposer,
                    price=v["price"], timeline_days=v["timeline"],
                    payment_terms=v["payment"],
                    liability_clause="Liability limited to 2x total contract value.",
                    termination_clause="Either party may terminate with 30 days written notice.",
                    created_at=datetime.now(timezone.utc) - timedelta(days=len(pd["versions"]) - i),
                )
                db.add(pv)

            print(f"  + Proposal: {pd['service_title'][:40]}... → {pd['status']}")

        # ── Notifications ─────────────────────────────────
        notifs = [
            ("angad@techsolutions.in", "proposal_accepted", "Proposal Accepted", "Your cloud migration proposal has been accepted by CloudNova Solutions.", "/dashboard/buyer/proposals"),
            ("taniya@retailmax.co", "counter_received", "Counter-Proposal Received", "MarketPulse Digital has countered your digital marketing proposal at $5,500/mo.", "/dashboard/buyer/proposals"),
            ("yash@financeplus.in", "proposal_sent", "Proposal Sent", "Your penetration testing proposal has been sent to SecureFort Technologies.", "/dashboard/buyer/proposals"),
            ("priyanshi@healthnet.co", "contract_signed", "Contract Signed", "Your GDPR compliance contract with ComplianceAI is now fully signed.", "/dashboard/buyer/contracts"),
        ]
        for email, ntype, title, message, link in notifs:
            user = buyer_map.get(email)
            if user:
                db.add(Notification(user_id=user.id, type=ntype, title=title, message=message, link=link))

        await db.commit()
        print("\n✅ Seed complete!")
        print(f"   {len(SELLERS)} sellers, {len(BUYERS)} buyers")
        print(f"   {len(SERVICES)} services, {len(REQUIREMENTS)} requirements")
        print(f"   {len(proposals_data)} proposals")
        print(f"\n   All passwords: Test1234!")


if __name__ == "__main__":
    asyncio.run(seed())
