import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = Presentation()
    # 16:9 Widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Color Palette (Samsung One UI Enterprise Theme)
    C_BLUE = RGBColor(0, 114, 222)      # #0072DE
    C_BLACK = RGBColor(15, 23, 42)      # #0F172A
    C_WHITE = RGBColor(255, 255, 255)  # #FFFFFF
    C_BG = RGBColor(248, 249, 250)      # #F8F9FA
    C_CARD_BG = RGBColor(255, 255, 255)
    C_BORDER = RGBColor(226, 232, 240)  # #E2E8F0
    C_MUTED = RGBColor(100, 116, 139)   # #64748B
    C_GREEN = RGBColor(16, 185, 129)    # #10B981
    C_AMBER = RGBColor(245, 158, 11)    # #F59E0B
    C_ROSE = RGBColor(225, 29, 72)      # #E11D48
    C_LIGHT_BLUE = RGBColor(239, 246, 255) # #EFF6FF

    blank_layout = prs.slide_layouts[6]

    def set_slide_background(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = C_BG
        bg.line.fill.background()
        return bg

    def add_header(slide, subtitle, title):
        # Header container
        tx_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.733), Inches(1.1))
        tf = tx_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p0 = tf.paragraphs[0]
        p0.text = subtitle.upper()
        p0.font.size = Pt(11)
        p0.font.bold = True
        p0.font.color.rgb = C_BLUE
        p0.font.name = "Segoe UI"

        p1 = tf.add_paragraph()
        p1.text = title
        p1.font.size = Pt(24)
        p1.font.bold = True
        p1.font.color.rgb = C_BLACK
        p1.font.name = "Segoe UI"

    def add_card(slide, left, top, width, height, bg_color=C_CARD_BG, border_color=C_BORDER):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        if border_color:
            card.line.color.rgb = border_color
            card.line.width = Pt(1.5)
        else:
            card.line.fill.background()
        return card

    # =========================================================================
    # SLIDE 1: Title Slide
    # =========================================================================
    slide1 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide1)

    # Accent decorative bar
    bar = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.8), Inches(11.733), Inches(0.08))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_BLUE
    bar.line.fill.background()

    # Title Box
    t_box = slide1.shapes.add_textbox(Inches(0.8), Inches(1.2), Inches(11.733), Inches(2.6))
    tf1 = t_box.text_frame
    tf1.word_wrap = True

    p = tf1.paragraphs[0]
    p.text = "PYTHON DEVELOPER INTERNSHIP — WEEK 2"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_BLUE
    p.font.name = "Segoe UI"

    p2 = tf1.add_paragraph()
    p2.text = "Enterprise Employee Document &\nCompliance Automation System"
    p2.font.size = Pt(36)
    p2.font.bold = True
    p2.font.color.rgb = C_BLACK
    p2.font.name = "Segoe UI"
    p2.space_before = Pt(8)

    p3 = tf1.add_paragraph()
    p3.text = "Centralized Python Backend, Automated Compliance Engine & REST APIs"
    p3.font.size = Pt(16)
    p3.font.color.rgb = C_MUTED
    p3.font.name = "Segoe UI"
    p3.space_before = Pt(8)

    # Presenter Card
    add_card(slide1, Inches(0.8), Inches(4.3), Inches(6.8), Inches(2.4), C_CARD_BG, C_BORDER)
    c_box = slide1.shapes.add_textbox(Inches(1.1), Inches(4.5), Inches(6.2), Inches(2.0))
    ctf = c_box.text_frame
    ctf.word_wrap = True

    cp1 = ctf.paragraphs[0]
    cp1.text = "STUDENT & PROJECT DETAILS"
    cp1.font.size = Pt(11)
    cp1.font.bold = True
    cp1.font.color.rgb = C_BLUE

    cp2 = ctf.add_paragraph()
    cp2.text = "Intern Name : Sarthak Dattatray Wakchaure\nRole        : Python Developer Intern\nProject ID  : PY-W2-001\nDomain      : HR Technology / Enterprise Compliance Automation"
    cp2.font.size = Pt(13)
    cp2.font.name = "Consolas"
    cp2.font.color.rgb = C_BLACK
    cp2.space_before = Pt(6)

    # Technology Stack Card
    add_card(slide1, Inches(7.8), Inches(4.3), Inches(4.733), Inches(2.4), C_CARD_BG, C_BORDER)
    tech_box = slide1.shapes.add_textbox(Inches(8.1), Inches(4.5), Inches(4.2), Inches(2.0))
    ttf = tech_box.text_frame
    ttf.word_wrap = True

    tp1 = ttf.paragraphs[0]
    tp1.text = "CORE TECHNOLOGY STACK"
    tp1.font.size = Pt(11)
    tp1.font.bold = True
    tp1.font.color.rgb = C_BLUE

    tp2 = ttf.add_paragraph()
    tp2.text = "• Backend  : Python 3.14 & Flask REST APIs\n• Database : SQLAlchemy ORM (SQLite / MySQL)\n• Analysis : Pandas 3.x DataFrames\n• Testing  : Pytest (51 Automated Tests)\n• UI Layer : React 19 + TypeScript + Tailwind"
    tp2.font.size = Pt(12)
    tp2.font.name = "Segoe UI"
    tp2.font.color.rgb = C_BLACK
    tp2.space_before = Pt(6)

    # =========================================================================
    # SLIDE 2: Business Problem & Solution Objectives
    # =========================================================================
    slide2 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide2)
    add_header(slide2, "Industry Problem & Project Objectives", "Overcoming Manual Document Compliance Bottlenecks")

    # Left Card: Problem
    add_card(slide2, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), C_CARD_BG, RGBColor(254, 205, 211))
    p_box = slide2.shapes.add_textbox(Inches(1.1), Inches(2.0), Inches(5.0), Inches(4.5))
    ptf = p_box.text_frame
    ptf.word_wrap = True

    pp1 = ptf.paragraphs[0]
    pp1.text = "THE CORPORATE CHALLENGE"
    pp1.font.size = Pt(13)
    pp1.font.bold = True
    pp1.font.color.rgb = C_ROSE

    bullets_p = [
        ("Manual HR Overhead: ", "Managing thousands of onboarding documents in folders and spreadsheets leads to lost records."),
        ("Compliance Blindspots: ", "HR has no immediate visibility into which employees have missing mandatory identity records."),
        ("Lapsed Document Penalties: ", "Unmonitored expirations (visas, passports, certifications) trigger severe regulatory fines."),
        ("Verification Delays: ", "Submitted documents sit unverified for weeks without audit trails or reviewer feedback.")
    ]
    for title, desc in bullets_p:
        para = ptf.add_paragraph()
        para.space_before = Pt(12)
        r1 = para.add_run()
        r1.text = "• " + title
        r1.font.bold = True
        r1.font.size = Pt(12)
        r1.font.color.rgb = C_BLACK
        r2 = para.add_run()
        r2.text = desc
        r2.font.size = Pt(12)
        r2.font.color.rgb = C_MUTED

    # Right Card: Solution
    add_card(slide2, Inches(6.9), Inches(1.8), Inches(5.6), Inches(5.0), C_CARD_BG, RGBColor(191, 219, 254))
    s_box = slide2.shapes.add_textbox(Inches(7.2), Inches(2.0), Inches(5.0), Inches(4.5))
    stf = s_box.text_frame
    stf.word_wrap = True

    sp1 = stf.paragraphs[0]
    sp1.text = "THE AUTOMATED SOLUTION"
    sp1.font.size = Pt(13)
    sp1.font.bold = True
    sp1.font.color.rgb = C_BLUE

    bullets_s = [
        ("Centralized Employee Dossiers: ", "Automated disk directory provisioning using Python pathlib for every personnel."),
        ("Policy-Driven Document Master: ", "Configure mandatory rules and validity periods for PAN, Aadhaar, Agreements, etc."),
        ("Real-Time Compliance Scoring: ", "Mathematical formula dynamically categorizing employees into risk tiers."),
        ("Autonomous Background Schedulers: ", "Self-operating jobs that detect expiries, missing files, and send alerts.")
    ]
    for title, desc in bullets_s:
        para = stf.add_paragraph()
        para.space_before = Pt(12)
        r1 = para.add_run()
        r1.text = "• " + title
        r1.font.bold = True
        r1.font.size = Pt(12)
        r1.font.color.rgb = C_BLACK
        r2 = para.add_run()
        r2.text = desc
        r2.font.size = Pt(12)
        r2.font.color.rgb = C_MUTED

    # =========================================================================
    # SLIDE 3: System Architecture & Relational Database Design
    # =========================================================================
    slide3 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide3)
    add_header(slide3, "System Architecture & Engineering Design", "Modular Multi-Layered Backend & Relational Schema")

    # 4 Architecture Layer Cards
    layers = [
        ("1. Presentation", "React 19 + TypeScript\nTailwind CSS (Samsung One UI)\nRecharts Data Analytics", C_BLUE),
        ("2. REST API Layer", "Flask Blueprints\nJWT Stateless Tokens\nRole-Based Access Control", C_BLACK),
        ("3. Services Layer", "ComplianceEngine & Scoring\nVerification State Machine\nPandas Analytics Generator", C_GREEN),
        ("4. Storage Layer", "SQLAlchemy ORM (7 Tables)\nSandboxed documents/<id>/\n3-Tier Rotating Logs", RGBColor(126, 34, 206))
    ]

    card_w = Inches(2.75)
    card_gap = Inches(0.24)
    start_x = Inches(0.8)

    for i, (l_title, l_desc, l_color) in enumerate(layers):
        x = start_x + i * (card_w + card_gap)
        add_card(slide3, x, Inches(1.8), card_w, Inches(2.5), C_CARD_BG, C_BORDER)
        box = slide3.shapes.add_textbox(x + Inches(0.15), Inches(1.95), card_w - Inches(0.3), Inches(2.2))
        btf = box.text_frame
        btf.word_wrap = True

        p = btf.paragraphs[0]
        p.text = l_title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = l_color

        p2 = btf.add_paragraph()
        p2.text = l_desc
        p2.font.size = Pt(11)
        p2.font.color.rgb = C_BLACK
        p2.space_before = Pt(8)

    # Bottom Database Schema Summary Card
    add_card(slide3, Inches(0.8), Inches(4.6), Inches(11.733), Inches(2.2), C_CARD_BG, C_BORDER)
    db_box = slide3.shapes.add_textbox(Inches(1.1), Inches(4.8), Inches(11.1), Inches(1.8))
    dtf = db_box.text_frame
    dtf.word_wrap = True

    dp = dtf.paragraphs[0]
    dp.text = "DATABASE ENTITIES & RELATIONAL ARCHITECTURE (7 CORE TABLES)"
    dp.font.size = Pt(12)
    dp.font.bold = True
    dp.font.color.rgb = C_BLUE

    dp2 = dtf.add_paragraph()
    dp2.text = "1. employees           : Personnel profile, department, designation, employment status, manager.\n2. document_types     : Master registry defining mandatory rules, validity periods, applicability.\n3. employee_documents : Uploaded file metadata, versioning, relative storage paths, expiry dates.\n4. document_verifications: Full review history, approval status, reviewer ID, mandatory rejection reasons.\n5. compliance_records : Live compliance scores, risk tier, missing document counts, calculation timestamp.\n6. notifications      : Deduplicated reminder alerts, due dates, action required text, read status.\n7. audit_logs         : System-wide activity audit trail recording user, action, entity, timestamp, IP."
    dp2.font.size = Pt(11)
    dp2.font.name = "Consolas"
    dp2.font.color.rgb = C_BLACK
    dp2.space_before = Pt(6)

    # =========================================================================
    # SLIDE 4: Core Functional Modules
    # =========================================================================
    slide4 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide4)
    add_header(slide4, "Core Functional Modules", "End-to-End Employee Lifecycle & Verification Workflow")

    modules = [
        ("1. Employee Management Module", 
         "• Full CRUD operations via /api/employees\n• Search by name, ID, and department filtering\n• Automatic directory sandboxing: documents/<emp_id>/\n• Comprehensive employment status tracking (ACTIVE/INACTIVE)", 
         Inches(0.8), Inches(1.8)),
        
        ("2. Document Types Configuration", 
         "• Master policy registry for required company files\n• Pre-seeded with 9 enterprise document types\n• Mandatory policy flag (True/False)\n• Configurable validity periods (e.g. 730 days, Permanent)", 
         Inches(6.9), Inches(1.8)),
        
        ("3. Secure File Upload Pipeline", 
         "• Dual validation: checks extension (.pdf, .jpg, .png)\n• 16 MB maximum file size limit enforced\n• Binary Magic-Byte header sniffing (%PDF-, \\xFF\\xD8\\xFF)\n• Path traversal prevention with werkzeug secure_filename", 
         Inches(0.8), Inches(4.4)),
        
        ("4. HR Verification Adjudication", 
         "• Workflow: SUBMITTED -> UNDER_REVIEW -> VERIFIED / REJECTED\n• Rejection mandates explicit reason for employee resubmission\n• Immutable audit history for every verification action\n• Direct integration with real-time compliance calculation", 
         Inches(6.9), Inches(4.4))
    ]

    for m_title, m_desc, m_x, m_y in modules:
        add_card(slide4, m_x, m_y, Inches(5.6), Inches(2.4), C_CARD_BG, C_BORDER)
        mbox = slide4.shapes.add_textbox(m_x + Inches(0.2), m_y + Inches(0.15), Inches(5.2), Inches(2.1))
        mtf = mbox.text_frame
        mtf.word_wrap = True

        p = mtf.paragraphs[0]
        p.text = m_title
        p.font.size = Pt(13)
        p.font.bold = True
        p.font.color.rgb = C_BLUE

        p2 = mtf.add_paragraph()
        p2.text = m_desc
        p2.font.size = Pt(11)
        p2.font.color.rgb = C_BLACK
        p2.space_before = Pt(6)

    # =========================================================================
    # SLIDE 5: The Compliance Validation Engine
    # =========================================================================
    slide5 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide5)
    add_header(slide5, "Compliance Validation Engine", "Automated Mathematical Scoring & Risk Tiering")

    # Formula Card
    add_card(slide5, Inches(0.8), Inches(1.8), Inches(11.733), Inches(1.5), C_LIGHT_BLUE, RGBColor(191, 219, 254))
    fbox = slide5.shapes.add_textbox(Inches(1.1), Inches(1.95), Inches(11.1), Inches(1.2))
    ftf = fbox.text_frame
    ftf.word_wrap = True

    fp1 = ftf.paragraphs[0]
    fp1.text = "COMPLIANCE SCORE MATHEMATICAL FORMULA"
    fp1.font.size = Pt(11)
    fp1.font.bold = True
    fp1.font.color.rgb = C_BLUE

    fp2 = ftf.add_paragraph()
    fp2.text = "Compliance Score (%) = ( Verified Mandatory Documents / Total Applicable Mandatory Documents ) × 100"
    fp2.font.size = Pt(16)
    fp2.font.bold = True
    fp2.font.color.rgb = C_BLACK
    fp2.space_before = Pt(6)

    # 3 Tier Cards
    tiers = [
        ("FULLY COMPLIANT", "90% – 100%", 
         "• All mandatory documents uploaded & verified\n• Zero expired or overdue documents\n• Low organizational risk status", 
         C_GREEN, Inches(0.8)),
        
        ("PARTIALLY COMPLIANT", "70% – 89%", 
         "• Documents submitted and under HR review\n• Non-critical optional documents pending\n• Monitored closely by HR", 
         C_AMBER, Inches(4.8)),
        
        ("HIGH RISK", "< 70%", 
         "• Critical mandatory documents missing or expired\n• Immediate escalation notification dispatched\n• Flagged for management intervention", 
         C_ROSE, Inches(8.8))
    ]

    for t_name, t_score, t_desc, t_color, t_x in tiers:
        add_card(slide5, t_x, Inches(3.6), Inches(3.733), Inches(3.2), C_CARD_BG, t_color)
        tbox = slide5.shapes.add_textbox(t_x + Inches(0.2), Inches(3.8), Inches(3.333), Inches(2.8))
        ttf = tbox.text_frame
        ttf.word_wrap = True

        p1 = ttf.paragraphs[0]
        p1.text = t_name
        p1.font.size = Pt(14)
        p1.font.bold = True
        p1.font.color.rgb = t_color

        p2 = ttf.add_paragraph()
        p2.text = t_score
        p2.font.size = Pt(22)
        p2.font.bold = True
        p2.font.color.rgb = C_BLACK
        p2.space_before = Pt(4)

        p3 = ttf.add_paragraph()
        p3.text = t_desc
        p3.font.size = Pt(11)
        p3.font.color.rgb = C_MUTED
        p3.space_before = Pt(8)

    # =========================================================================
    # SLIDE 6: Background Automation & Reminder System
    # =========================================================================
    slide6 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide6)
    add_header(slide6, "Autonomous Background Operations", "Automated Schedulers & Smart Reminder Engine")

    # Left Column: The 4 Automation Scripts
    add_card(slide6, Inches(0.8), Inches(1.8), Inches(6.0), Inches(5.0), C_CARD_BG, C_BORDER)
    lbox = slide6.shapes.add_textbox(Inches(1.1), Inches(2.0), Inches(5.4), Inches(4.5))
    ltf = lbox.text_frame
    ltf.word_wrap = True

    lp1 = ltf.paragraphs[0]
    lp1.text = "THE 4 AUTONOMOUS ENGINES (automation/)"
    lp1.font.size = Pt(12)
    lp1.font.bold = True
    lp1.font.color.rgb = C_BLUE

    engines = [
        ("1. Expiry Checker (expiry_checker.py):", "Daily scan detecting documents with expiry_date < today. Auto-updates status to EXPIRED and recalculates scores."),
        ("2. Compliance Checker (compliance_checker.py):", "Full sweep over active employees, refreshing compliance scores and risk tier classifications."),
        ("3. Reminder Generator (reminder_generator.py):", "Scans for missing mandatory documents, 30-day upcoming expiries, and 7-day overdue verifications."),
        ("4. Report Generator (report_generator.py):", "Exports automated text summaries and CSV datasets directly into documents/reports/.")
    ]
    for ename, edesc in engines:
        p = ltf.add_paragraph()
        p.space_before = Pt(10)
        r1 = p.add_run()
        r1.text = ename + "\n"
        r1.font.bold = True
        r1.font.size = Pt(11)
        r1.font.color.rgb = C_BLACK
        r2 = p.add_run()
        r2.text = edesc
        r2.font.size = Pt(11)
        r2.font.color.rgb = C_MUTED

    # Right Column: Unified Scheduler & Deduplication
    add_card(slide6, Inches(7.1), Inches(1.8), Inches(5.433), Inches(5.0), C_CARD_BG, C_BORDER)
    rbox = slide6.shapes.add_textbox(Inches(7.4), Inches(2.0), Inches(4.8), Inches(4.5))
    rtf = rbox.text_frame
    rtf.word_wrap = True

    rp1 = rtf.paragraphs[0]
    rp1.text = "SCHEDULER ORCHESTRATION & NOTIFICATIONS"
    rp1.font.size = Pt(12)
    rp1.font.bold = True
    rp1.font.color.rgb = C_BLUE

    r_items = [
        ("Unified Daily Cycle Command:", "python run.py run-scheduler\nRuns the full 4-stage compliance cycle in ~1.0 second."),
        ("Smart Notification Deduplication:", "Enforces a strict 24-hour deduplication window so employees are never spammed with duplicate reminder alerts."),
        ("Action-Oriented Reminder Messages:", "'Submit mandatory Address Proof within 5 days to ensure corporate compliance.'"),
        ("SMTP Email Integration:", "Production-ready email dispatch via smtplib with TLS and safe local mock simulation.")
    ]
    for rtitle, rdesc in r_items:
        p = rtf.add_paragraph()
        p.space_before = Pt(10)
        r1 = p.add_run()
        r1.text = rtitle + "\n"
        r1.font.bold = True
        r1.font.size = Pt(11)
        r1.font.color.rgb = C_BLACK
        r2 = p.add_run()
        r2.text = rdesc
        r2.font.size = Pt(11)
        r2.font.color.rgb = C_MUTED

    # =========================================================================
    # SLIDE 7: Executive HR Analytics & Security Controls
    # =========================================================================
    slide7 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide7)
    add_header(slide7, "Executive Analytics & Security Hardening", "Actionable Compliance Reporting & Enterprise Protection")

    # Left: Analytics
    add_card(slide7, Inches(0.8), Inches(1.8), Inches(5.6), Inches(5.0), C_CARD_BG, C_BORDER)
    abox = slide7.shapes.add_textbox(Inches(1.1), Inches(2.0), Inches(5.0), Inches(4.5))
    atf = abox.text_frame
    atf.word_wrap = True

    ap1 = atf.paragraphs[0]
    ap1.text = "EXECUTIVE HR ANALYTICS"
    ap1.font.size = Pt(12)
    ap1.font.bold = True
    ap1.font.color.rgb = C_BLUE

    a_items = [
        ("Real-Time KPI Dashboard: ", "Overall active workforce, average organization compliance score, missing & expired counts."),
        ("Department-Wise Breakdown: ", "Comparative performance across Engineering, HR, Finance, Operations, Legal, and Marketing."),
        ("Pandas-Powered CSV Export: ", "Live downloadable CSV dataset containing Employee ID, Department, Score, Risk Level, and dynamic 'Action Required' directives.")
    ]
    for atitle, adesc in a_items:
        p = atf.add_paragraph()
        p.space_before = Pt(14)
        r1 = p.add_run()
        r1.text = "• " + atitle
        r1.font.bold = True
        r1.font.size = Pt(11)
        r1.font.color.rgb = C_BLACK
        r2 = p.add_run()
        r2.text = adesc
        r2.font.size = Pt(11)
        r2.font.color.rgb = C_MUTED

    # Right: Security
    add_card(slide7, Inches(6.9), Inches(1.8), Inches(5.6), Inches(5.0), C_CARD_BG, C_BORDER)
    sec_box = slide7.shapes.add_textbox(Inches(7.2), Inches(2.0), Inches(5.0), Inches(4.5))
    sectf = sec_box.text_frame
    sectf.word_wrap = True

    sec1 = sectf.paragraphs[0]
    sec1.text = "OWASP-GRADE ENTERPRISE SECURITY"
    sec1.font.size = Pt(12)
    sec1.font.bold = True
    sec1.font.color.rgb = C_GREEN

    sec_items = [
        ("JWT Authentication & RBAC: ", "Stateless HS256 tokens enforcing role boundaries for ADMIN, HR, and EMPLOYEE."),
        ("IDOR Multi-Tenant Isolation: ", "Employees cannot download documents of other personnel (returns 403 Forbidden)."),
        ("Custom Domain Exceptions: ", "Centralized error handling (EmployeeNotFoundError, DuplicateDocumentError, etc.)."),
        ("3-Tier Rotating Logging: ", "Separated application.log, errors.log, and compliance.log with automatic 10MB rotation.")
    ]
    for stitle, sdesc in sec_items:
        p = sectf.add_paragraph()
        p.space_before = Pt(14)
        r1 = p.add_run()
        r1.text = "✔ " + stitle
        r1.font.bold = True
        r1.font.size = Pt(11)
        r1.font.color.rgb = C_BLACK
        r2 = p.add_run()
        r2.text = sdesc
        r2.font.size = Pt(11)
        r2.font.color.rgb = C_MUTED

    # =========================================================================
    # SLIDE 8: Quality Assurance, Verification & Submission
    # =========================================================================
    slide8 = prs.slides.add_slide(blank_layout)
    set_slide_background(slide8)
    add_header(slide8, "Verification & Final Deliverables", "100% Quality Assurance & Submission Package")

    # 3 Summary Metric Cards
    metrics = [
        ("Pytest Test Suite", "51 / 51", "100% Tests Passed (~15s)", C_GREEN, Inches(0.8)),
        ("Frontend Build", "0 Errors", "TypeScript & Vite Bundled", C_BLUE, Inches(4.8)),
        ("Deliverables Package", "22 / 22", "All Requirements Fulfilled", C_BLACK, Inches(8.8))
    ]

    for m_label, m_val, m_sub, m_col, m_x in metrics:
        add_card(slide8, m_x, Inches(1.8), Inches(3.733), Inches(1.6), C_CARD_BG, C_BORDER)
        mbox = slide8.shapes.add_textbox(m_x + Inches(0.15), Inches(1.9), Inches(3.4), Inches(1.4))
        mtf = mbox.text_frame
        mtf.word_wrap = True

        p1 = mtf.paragraphs[0]
        p1.text = m_label.upper()
        p1.font.size = Pt(10)
        p1.font.bold = True
        p1.font.color.rgb = C_MUTED

        p2 = mtf.add_paragraph()
        p2.text = m_val
        p2.font.size = Pt(22)
        p2.font.bold = True
        p2.font.color.rgb = m_col
        p2.space_before = Pt(2)

        p3 = mtf.add_paragraph()
        p3.text = m_sub
        p3.font.size = Pt(10)
        p3.font.color.rgb = C_MUTED

    # Deliverables Inventory Box
    add_card(slide8, Inches(0.8), Inches(3.7), Inches(11.733), Inches(3.1), C_CARD_BG, C_BORDER)
    inv_box = slide8.shapes.add_textbox(Inches(1.1), Inches(3.9), Inches(11.1), Inches(2.7))
    itf = inv_box.text_frame
    itf.word_wrap = True

    ip1 = itf.paragraphs[0]
    ip1.text = "FINAL DELIVERABLES (Section 28 Fulfillment):"
    ip1.font.size = Pt(12)
    ip1.font.bold = True
    ip1.font.color.rgb = C_BLUE

    ip2 = itf.add_paragraph()
    ip2.text = "• Complete Python Flask Application & REST APIs\n• Relational Database Models (SQLite / MySQL)\n• 4 Automation Scripts & Background Scheduler\n• Realistic Demo Workforce Seeder (run.py seed-demo)\n• Postman REST API Collection (postman_collection.json)\n• Full Technical Architecture Manual (ARCHITECTURE.md & README.md)\n• Packaged Single ZIP Deliverable: Enterprise_Employee_Document_Compliance_System_Week2_Deliverables.zip"
    ip2.font.size = Pt(11)
    ip2.font.color.rgb = C_BLACK
    ip2.space_before = Pt(6)

    output_path = "Enterprise_Employee_Document_Compliance_System_Presentation.pptx"
    prs.save(output_path)
    print(f"PowerPoint Presentation successfully created: {output_path}")

if __name__ == "__main__":
    create_presentation()
