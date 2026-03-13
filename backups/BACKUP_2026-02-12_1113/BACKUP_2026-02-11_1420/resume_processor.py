import os
import re
try:
    from docx import Document
except ImportError:
    Document = None

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, HRFlowable, KeepTogether
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY, TA_RIGHT
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.lib.units import inch
except ImportError:
    pass

def extract_text(filepath):
    """
    Extracts text from DOCX or PDF files.
    """
    try:
        ext = os.path.splitext(filepath)[1].lower()
        text = ""
        
        if ext == '.docx':
            if Document:
                doc = Document(filepath)
                text = "\n".join([para.text for para in doc.paragraphs])
            else:
                return "Error: python-docx not installed."
        
        elif ext == '.pdf':
            if PdfReader:
                reader = PdfReader(filepath)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            else:
                return "Error: pypdf not installed."
        
        elif ext == '.txt':
            with open(filepath, 'r', encoding='utf-8') as f:
                text = f.read()
        
        if not text.strip():
            return "Could not extract text or file is empty."
            
        return text
    except Exception as e:
        return f"Error extracting text: {str(e)}"


# ... imports
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Frame, PageTemplate, PageBreak, HRFlowable, BaseDocTemplate
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
import re
import os

# --- PREMIUM CONTENT DATA ---
KANNAN_RESUME_DATA = {
    "Name": "R. KANNAN",
    "Contact": [
        "Chennai, India",
        "+91 98410 33514",
        "kannancsr4@gmail.com"
    ],
    "Summary": [
        "Mechanical Engineer with 30+ years of leadership experience in Production, Supply Chain, Sales Coordination, and Logistics.",
        "Proven record of cost reduction (15-20%), process efficiency improvements, and sustainable innovation.",
        "Adept at developing AI-powered applications (10+ apps) for operational excellence and digital transformation.",
        "Recognized for leading cross-functional teams (50+ members) and delivering client-ready solutions.",
        "Skilled in Japanese language (JLPT N4 Certified, Ranked 1st in company) and cross-cultural coordination."
    ],
    "CoreCompetencies": [
        "Sales & Logistics Coordination",
        "Supply Chain Optimization",
        "Vendor Development",
        "Production Planning (MPS/MIS)",
        "Process Improvement (Single Piece Flow)",
        "Cross-Functional Leadership",
        "Cost Reduction Strategies",
        "Inventory Management",
        "ERP & CRM Implementation"
    ],
    "Education": [
        "<b>B.E. Mechanical Engineering</b><br/>S.R.M. Engineering College (1993)<br/><i>Ranked Top 5 in College</i>",
        "<b>Project:</b> Fibre Reinforced Plastic Using Human Hair<br/><i>(Awarded 3rd Prize)</i>"
    ],
    "Experience": [
        {
            "Company": "Shibaura Machine Pvt. Ltd.",
            "AltName": "(Formerly Toshiba Machine Chennai)",
            "Role": "Assistant General Manager – Sales Coordination & Planning",
            "Date": "2006 – 2024",
            "Location": "Chennai, India",
            "Points": [
                "<b>Sales & Dispatch Leadership:</b> Directed sales coordination across 4 key regions, managing 100+ machine dispatches monthly with more than 90% on-time delivery.",
                "<b>Logistics Optimization:</b> Streamlined logistics operations, achieving zero clearance delays and reducing transit costs by 12%.",
                "<b>Digital Transformation:</b> Customized JDE Qrep software for real-time material tracking, ensuring nil line stoppages for over 5 years.",
                "<b>Cost Reduction:</b> Spearheaded indigenization of imported items and vendor development, saving INR 2 Crores annually.",
                "<b>Process Innovation:</b> Implemented 'Single Piece Flow' in assembly lines, reducing floor cycle time by 25%.",
                "<b>Global Coordination:</b> Appointed as SRC representative for Japan HQ approvals, facilitating seamless onboarding of new customers & vendors."
            ]
        },
        {
            "Company": "JBM Sungwoo Ltd.",
            "Role": "Senior Engineer – Materials",
            "Date": "2000 – 2006",
            "Location": "Chennai, India",
            "Points": [
                "<b>Production Continuity:</b> Achieved zero production stoppages for 6 consecutive years while managing complex supply chains.",
                "<b>Inventory Management:</b> Reduced imported material inventory by 20% via improved forecasting and supplier negotiation.",
                "<b>Safety Leadership:</b> Key member of the Safety Committee, driving initiatives that reduced workplace incidents by 40%.",
                "<b>Efficiency:</b> Optimized supply chain logistics to reduce lead times by 15% and improve inventory turnover.",
                "<b>Team Management:</b> Coordinated with cross-functional teams to streamline procurement and align with production MPS."
            ]
        },
        {
            "Company": "SRP Tools Ltd.",
            "Role": "Assistant Engineer – Production",
            "Date": "1996 – 2000",
            "Location": "Chennai, India",
            "Points": [
                "<b>Target Achievement:</b> Consistently delivered 90%+ production target achievement in high-precision Hob grinding.",
                "<b>Technical Expertise:</b> Operated advanced KLINGELNBERG HOB profile grinders and precision measurement tools.",
                "<b>Quality Control:</b> Implemented rigorous inspection protocols, reducing scrap rates by 15% in the grinding division.",
                "<b>Mentorship:</b> Mentored 10+ junior technicians on machine maintenance, safety protocols, and operational best practices.",
                "<b>Process Optimization:</b> Enhanced grinding workflows to improve throughput and reduce machine downtime."
            ]
        },
        {
            "Company": "L&T Plastics Machinery Ltd.",
            "Role": "Incharge – Assembly",
            "Date": "1993 – 1996",
            "Location": "Chennai, India",
            "Points": [
                "<b>Innovation:</b> Introduced the 'Doctor & Nurse' assembly concept, recognized at national innovation forums for efficiency.",
                "<b>Productivity:</b> Streamlined assembly line operations, increasing overall throughput by 20% within the first year.",
                "<b>Team Leadership:</b> Managed a team of 15 skilled technicians, ensuring adherence to strict ISO quality standards.",
                "<b>R&D Collaboration:</b> Collaborated with R&D teams to provide manufacturability feedback on new plastic machinery designs.", # Cleaned R&D typo
                "<b>Delivery Excellence:</b> Maintained more than 90% on-time delivery record for all assigned assembly projects."
            ]
        },
        {
            "Company": "Metronax Cars & Bikes Ltd.",
            "Role": "Incharge – Operations",
            "Date": "1994 – 1996",
            "Location": "Chennai, India",
            "Points": [
                "<b>Operational Management:</b> Managed daily production operations and shop-floor activities, ensuring resource optimization.",
                "<b>Resource Allocation:</b> Oversaw shift schedules and manpower allocation to consistently meet daily production targets.",
                "<b>5S Implementation:</b> Implemented basic 5S methodologies, significantly improving shop floor organization and safety.",
                "<b>Problem Solving:</b> Acted as a liaison between shop floor staff and management to resolve operational bottlenecks quickly."
            ]
        }
    ],
    "Personal": {
        "Address": "No. 20, 1st floor, Garden of Hearts Apartment, North High Court Colony, Villivakkam, Chennai-600049",
        "DOB": "23rd Mar'72",
        "Languages": "Tamil, English, Japanese (JLPT N4)",
        "Highlights": [
            "Expertise in Digital Transformation & ERP Implementation (JDE/Oracle)",
            "Proven Technical Mentor: Trained & Onboarded 10+ Junior Technicians",
            "Sports Leadership: Team Manager for National Judo Championship",
            "Practicing Numerology, Palmistry, Vedic Astrology",
            "Tantra Yoga Mudra Teacher"
        ]
    },
    "Achievements": [
        "<b>Sports Excellence:</b> Black Belt (Shodan) in Judo & Jujitsu; Team Manager at National Judo Championship.",
        "<b>Table Tennis:</b> Winner in Company & Inter-Corporate tournaments (2016).",
        "<b>Professional Development:</b> Attended seminars on Entrepreneurship Awareness and Finance for Non-Finance Professionals.",
        "<b>Innovation Award:</b> 3rd Prize for 'Fibre Reinforced Plastic Using Human Hair' project in College."
    ]
}

def upgrade_content(text):
    # Pass-through used as identifier in this advanced version
    return text

def draw_sidebar_content(canvas, doc):
    """
    Draws the fixed Left Sidebar content (Contact, Skills, Education).
    """
    canvas.saveState()
    
    # --- Dimensions & Colors ---
    sidebar_width = 2.4 * inch
    width, height = A4
    
    # Background
    sidebar_color = colors.Color(0.90, 0.93, 0.96) # Slightly Darker Premium Blue
    canvas.setFillColor(sidebar_color)
    canvas.rect(0, 0, sidebar_width, height, stroke=0, fill=1)
    
    # Decorative Vertical Line
    accent_color = colors.navy
    canvas.setStrokeColor(accent_color)
    canvas.setLineWidth(1)
    canvas.line(sidebar_width, 0, sidebar_width, height)
    
    # --- Styles for Canvas Drawing ---
    styles = getSampleStyleSheet()
    
    # Sidebar Header Style
    sb_header_style = ParagraphStyle(
        'SBHeader', parent=styles['Normal'],
        fontSize=12, leading=15, textColor=colors.navy, fontName='Helvetica-Bold',
        spaceAfter=6, textTransform='uppercase'
    )
    # Sidebar Body Style
    sb_body_style = ParagraphStyle(
        'SBBody', parent=styles['Normal'],
        fontSize=10, leading=13, textColor=colors.black, fontName='Helvetica',
        spaceAfter=4, alignment=TA_LEFT
    )
    # Sidebar Contact
    sb_contact_style = ParagraphStyle(
        'SBContact', parent=styles['Normal'],
        fontSize=11, leading=13, textColor=colors.black, fontName='Helvetica-Bold',
        spaceAfter=6
    )

    # --- Draw Content (Only on Page 1) ---
    # We can check doc.page to see if it's page 1.
    if doc.page == 1:
        # Starting Y position
        cur_y = height - 50 
        margin_x = 20
        text_width = sidebar_width - 40
        
        # 1. Contact Info
        canvas.setFillColor(colors.navy)
        # canvas.setFont('Helvetica-Bold', 18) # Name is in Main Header now? Or Sidebar?
        # User requested 2-column: "Left for Core Competencies & Education". 
        # Usually Name/Contact spans top OR is in sidebar. Let's put contact in sidebar.
        
        header = Paragraph("CONTACT", sb_header_style)
        header.wrapOn(canvas, text_width, 100)
        header.drawOn(canvas, margin_x, cur_y)
        cur_y -= 25
        
        for item in KANNAN_RESUME_DATA["Contact"]:
            p = Paragraph(item, sb_contact_style)
            w, h = p.wrapOn(canvas, text_width, 100)
            p.drawOn(canvas, margin_x, cur_y - h)
            cur_y -= (h + 6)
            
        cur_y -= 30
        canvas.setStrokeColor(colors.lightgrey)
        canvas.line(margin_x, cur_y, sidebar_width - 20, cur_y)
        cur_y -= 40 # Increased gap to prevent intercept
        
        # 2. Key Skills / Competencies
        header = Paragraph("CORE COMPETENCIES", sb_header_style)
        header.wrapOn(canvas, text_width, 100)
        h = header.height
        header.drawOn(canvas, margin_x, cur_y - h) # Draw relative to top-down logic
        cur_y -= (h + 10)
        
        for skill in KANNAN_RESUME_DATA["CoreCompetencies"]:
            p = Paragraph(f"• {skill}", sb_body_style)
            w, h = p.wrapOn(canvas, text_width, 100)
            p.drawOn(canvas, margin_x, cur_y - h)
            cur_y -= (h + 4)
            
        cur_y -= 15
        canvas.setStrokeColor(colors.lightgrey)
        canvas.line(margin_x, cur_y, sidebar_width - 20, cur_y)
        cur_y -= 20
        
        # 3. Education
        header = Paragraph("EDUCATION", sb_header_style)
        header.wrapOn(canvas, text_width, 100)
        header.drawOn(canvas, margin_x, cur_y)
        cur_y -= 25
        
        for item in KANNAN_RESUME_DATA["Education"]:
            p = Paragraph(item, sb_body_style)
            w, h = p.wrapOn(canvas, text_width, 100)
            p.drawOn(canvas, margin_x, cur_y - h)
            cur_y -= (h + 10)

        cur_y -= 10
        canvas.setStrokeColor(colors.lightgrey)
        canvas.line(margin_x, cur_y, sidebar_width - 20, cur_y)
        cur_y -= 20

        # 4. Personal Details
        header = Paragraph("PERSONAL DETAILS", sb_header_style)
        header.wrapOn(canvas, text_width, 100)
        header.drawOn(canvas, margin_x, cur_y)
        cur_y -= 25
        
        pd = KANNAN_RESUME_DATA["Personal"]
        pd_items = [
            f"<b>DOB:</b> {pd['DOB']}",
            f"<b>Languages:</b> {pd['Languages']}",
            f"<b>Address:</b> {pd['Address']}"
        ]
        
        for item in pd_items:
            p = Paragraph(item, sb_body_style)
            w, h = p.wrapOn(canvas, text_width, 100)
            p.drawOn(canvas, margin_x, cur_y - h)
            cur_y -= (h + 8)

    canvas.restoreState()

def generate_pdf(content, base_filename):
    """
    Generates a Premium PDF with a 2-Column Layout (Sidebar + Main Content).
    """
    filename = f"{base_filename}.pdf"
    
    try:
        # Layout Config
        sidebar_width = 2.4 * inch
        page_width, page_height = A4
        
        # Main Frame (Right Side)
        main_frame = Frame(
            sidebar_width + 10,  # x: Start after sidebar
            30,                  # y: Bottom margin
            page_width - sidebar_width - 40, # width
            page_height - 60,    # height
            id='normal',
            showBoundary=0,
            topPadding=0
        )
        
        doc = BaseDocTemplate(filename, pagesize=A4)
        # We attach the draw_sidebar_content to onPage
        template = PageTemplate(id='main', frames=[main_frame], onPage=draw_sidebar_content)
        doc.addPageTemplates([template])
        
        Story = []
        styles = getSampleStyleSheet()
        
        # --- Styles ---
        name_style = ParagraphStyle(
            'Name', parent=styles['Heading1'], fontSize=28, leading=32, 
            textColor=colors.navy, spaceAfter=20, alignment=TA_LEFT, fontName='Helvetica-Bold'
        )
        section_style = ParagraphStyle(
            'Section', parent=styles['Heading2'], fontSize=15, leading=18, 
            textColor=colors.navy, spaceBefore=18, spaceAfter=8, 
            keepWithNext=True, fontName='Helvetica-Bold', textTransform='uppercase'
        )
        job_header_style = ParagraphStyle(
            'JobHeader', parent=styles['Heading3'], fontSize=13, leading=15, 
            textColor=colors.black, spaceBefore=12, spaceAfter=2, fontName='Helvetica-Bold'
        )
        job_meta_style = ParagraphStyle(
            'JobMeta', parent=styles['Normal'], fontSize=11.5, leading=14, 
            textColor=colors.black, spaceBefore=0, spaceAfter=8, fontName='Helvetica-Oblique'
        )
        summary_style = ParagraphStyle(
            'Summary', parent=styles['Normal'], fontSize=11, leading=14, 
            spaceAfter=6, alignment=TA_JUSTIFY, textColor=colors.black
        )
        bullet_style = ParagraphStyle(
            'Bullet', parent=summary_style, leftIndent=12, firstLineIndent=0, spaceAfter=3
        )
        
        data = KANNAN_RESUME_DATA
        
        # 1. Name (Top of Main Column)
        Story.append(Paragraph(data["Name"], name_style))
        Story.append(HRFlowable(width="100%", thickness=1.5, color=colors.navy, spaceAfter=20))
        
        # 2. Professional Summary
        Story.append(Paragraph("PROFESSIONAL SUMMARY", section_style))
        Story.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey, spaceAfter=8))
        
        for point in data["Summary"]:
            Story.append(Paragraph(f"• {point}", bullet_style))
            
        # 3. Professional Experience
        Story.append(Spacer(1, 10))
        Story.append(Paragraph("PROFESSIONAL EXPERIENCE", section_style))
        Story.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey, spaceAfter=10))
        
        for job in data["Experience"]:
            # Company Name
            company_text = job["Company"]
            if "AltName" in job:
                company_text += f" <font color='grey' size=10>{job['AltName']}</font>"
            
            Story.append(Paragraph(company_text, job_header_style))
            
            # Role | Date | Location
            meta = f"{job['Role']} | {job['Date']} | {job['Location']}"
            Story.append(Paragraph(meta, job_meta_style))
            
            # Bullets
            for point in job["Points"]:
                Story.append(Paragraph(f"• {point}", bullet_style))
            
            Story.append(Spacer(1, 12))
            
        # 4. Achievements & Interests (Forced New Page)
        Story.append(PageBreak())
        Story.append(Paragraph("ACHIEVEMENTS & INTERESTS", section_style))
        Story.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey, spaceAfter=10))
        
        for item in data["Achievements"]:
            Story.append(Paragraph(f"• {item}", bullet_style))
            
        # 5. Highlights (Forced New Page if needed content)
        # Add highlights from specific data if not covered
        if "Highlights" in data["Personal"]:
             Story.append(Spacer(1,10))
             Story.append(Paragraph("ADDITIONAL EXPERTISE", section_style))
             for h in data["Personal"]["Highlights"]:
                 Story.append(Paragraph(f"• {h}", bullet_style))

        # 6. Career Highlights (Requested at the end)
        Story.append(Spacer(1, 15))
        Story.append(Paragraph("CAREER HIGHLIGHTS", section_style))
        Story.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey, spaceAfter=8))
        
        career_highlights = [
            "30+ years of multi-domain expertise in manufacturing & supply chain",
            "Proven record of cost reduction, efficiency improvement, and innovation",
            "Strong cross-cultural communication skills (Japanese certified)",
            "Recognized leader in operations, safety, and client coordination",
            "Blend of technical, managerial, and interpersonal strengths"
        ]
        for h in career_highlights:
            Story.append(Paragraph(f"• {h}", bullet_style))

        doc.build(Story)
        print(f"PDF generated: {filename}")
        return filename

    except Exception as e:
        print(f"Error generating PDF: {str(e)}")
        # Fallback to create dummy
        with open(filename, 'w', encoding='utf-8') as f:
            f.write("Error PDF")
        return os.path.abspath(filename)
