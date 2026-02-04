"""
CV Generator Pro - Backend API
FastAPI + ReportLab PDF Generation with Multiple Template Support
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import io
import os
import base64
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.pdfgen import canvas
from PIL import Image as PILImage

# Initialize FastAPI
app = FastAPI(
    title="CV Generator Pro API",
    description="Professional CV yaratish uchun API",
    version="2.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Template paths
TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "Template")


# ========================================
# Pydantic Models
# ========================================

class Education(BaseModel):
    school: str
    degree: str
    startDate: Optional[str] = ""
    endDate: Optional[str] = ""


class Experience(BaseModel):
    company: str
    position: str
    startDate: Optional[str] = ""
    endDate: Optional[str] = ""
    description: Optional[str] = ""


class Language(BaseModel):
    name: str
    level: Optional[str] = ""


class CVData(BaseModel):
    templateId: Optional[int] = 1
    photo: Optional[str] = None  # Base64 encoded image
    fullName: str
    jobTitle: str
    email: str
    phone: str
    location: Optional[str] = ""
    linkedin: Optional[str] = ""
    summary: Optional[str] = ""
    education: List[Education] = []
    experience: List[Experience] = []
    skills: List[str] = []
    languages: List[Language] = []


# ========================================
# Helper Functions
# ========================================

def get_language_level_text(level: str) -> str:
    """Convert language level code to Uzbek text"""
    levels = {
        "native": "Ona tili",
        "fluent": "Ravon",
        "intermediate": "O'rta",
        "basic": "Boshlang'ich"
    }
    return levels.get(level, level)


def decode_base64_image(base64_string: str) -> bytes:
    """Decode base64 image string to bytes"""
    if "," in base64_string:
        base64_string = base64_string.split(",")[1]
    return base64.b64decode(base64_string)


def wrap_text(text: str, max_width: float, font_name: str, font_size: int, canvas_obj) -> List[str]:
    """Wrap text to fit within max_width - returns list of lines"""
    if not text:
        return []
    
    words = text.split()
    lines = []
    current_line = ""
    
    for word in words:
        test_line = current_line + " " + word if current_line else word
        width = canvas_obj.stringWidth(test_line, font_name, font_size)
        
        if width <= max_width:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            # If single word is too long, split it
            if canvas_obj.stringWidth(word, font_name, font_size) > max_width:
                # Truncate with ellipsis
                truncated = word
                while canvas_obj.stringWidth(truncated + "...", font_name, font_size) > max_width and len(truncated) > 1:
                    truncated = truncated[:-1]
                lines.append(truncated + "...")
                current_line = ""
            else:
                current_line = word
    
    if current_line:
        lines.append(current_line)
    
    return lines


def draw_circular_photo(c, img_data: bytes, center_x: float, center_y: float, radius: float):
    """Draw a photo clipped to circle"""
    try:
        img = PILImage.open(io.BytesIO(img_data))
        
        # Convert to RGB
        if img.mode in ('RGBA', 'P'):
            img = img.convert('RGB')
        
        # Crop to square
        min_side = min(img.width, img.height)
        left = (img.width - min_side) // 2
        top = (img.height - min_side) // 2
        img = img.crop((left, top, left + min_side, top + min_side))
        img = img.resize((200, 200), PILImage.LANCZOS)
        
        # Save to buffer
        temp_img = io.BytesIO()
        img.save(temp_img, format='JPEG', quality=95)
        temp_img.seek(0)
        
        from reportlab.lib.utils import ImageReader
        img_reader = ImageReader(temp_img)
        
        # White border
        c.setFillColorRGB(1, 1, 1)
        c.circle(center_x, center_y, radius + 3, fill=True, stroke=False)
        
        # Clip to circle
        c.saveState()
        path = c.beginPath()
        path.circle(center_x, center_y, radius)
        c.clipPath(path, stroke=0, fill=0)
        
        # Draw image
        c.drawImage(img_reader, center_x - radius, center_y - radius,
                   width=radius * 2, height=radius * 2,
                   preserveAspectRatio=True, anchor='c')
        
        c.restoreState()
        
        # White border stroke
        c.setStrokeColorRGB(1, 1, 1)
        c.setLineWidth(2)
        c.circle(center_x, center_y, radius, fill=False, stroke=True)
        
        return True
    except Exception as e:
        print(f"Error drawing photo: {e}")
        return False


# ========================================
# Template 1 - Zamonaviy (Dark Sidebar)
# ========================================

def generate_template_1(data: CVData) -> io.BytesIO:
    """Modern template with dark sidebar - resume1.pdf style"""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    
    sidebar_width = 200
    sidebar_color = (0.216, 0.255, 0.318)  # Dark gray-blue
    accent_color = (0.6, 0.8, 1.0)  # Light blue
    
    # Draw sidebar
    c.setFillColorRGB(*sidebar_color)
    c.rect(0, 0, sidebar_width, height, fill=True, stroke=False)
    
    # Photo
    photo_y = height - 110
    photo_x = sidebar_width / 2
    photo_radius = 50
    
    if data.photo:
        img_data = decode_base64_image(data.photo)
        if not draw_circular_photo(c, img_data, photo_x, photo_y, photo_radius):
            c.setFillColorRGB(0.4, 0.4, 0.5)
            c.circle(photo_x, photo_y, photo_radius, fill=True, stroke=False)
    else:
        c.setFillColorRGB(0.4, 0.4, 0.5)
        c.circle(photo_x, photo_y, photo_radius, fill=True, stroke=False)
    
    # Name
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 14)
    name_y = photo_y - photo_radius - 25
    
    # Wrap name if too long
    max_sidebar_text = sidebar_width - 20
    name_lines = wrap_text(data.fullName.upper(), max_sidebar_text, "Helvetica-Bold", 14, c)
    for i, line in enumerate(name_lines):
        c.drawCentredString(photo_x, name_y - i * 18, line)
    
    # Job Title
    c.setFillColorRGB(*accent_color)
    c.setFont("Helvetica", 10)
    job_y = name_y - len(name_lines) * 18 - 8
    job_lines = wrap_text(data.jobTitle, max_sidebar_text, "Helvetica", 10, c)
    for i, line in enumerate(job_lines):
        c.drawCentredString(photo_x, job_y - i * 13, line)
    
    # Contact Section
    current_y = job_y - len(job_lines) * 13 - 30
    c.setFillColorRGB(*accent_color)
    c.setFont("Helvetica-Bold", 11)
    c.drawString(15, current_y, "ALOQA")
    
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica", 9)
    current_y -= 18
    
    contact_items = [
        (data.phone, "📱"),
        (data.email, "✉️"),
        (data.location, "📍"),
        (data.linkedin, "🔗")
    ]
    
    for value, icon in contact_items:
        if value:
            lines = wrap_text(f"{value}", max_sidebar_text - 20, "Helvetica", 9, c)
            for i, line in enumerate(lines):
                prefix = f"{icon} " if i == 0 else "   "
                c.drawString(15, current_y, prefix + line)
                current_y -= 13
            current_y -= 3
    
    # Skills Section
    if data.skills:
        current_y -= 15
        c.setFillColorRGB(*accent_color)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(15, current_y, "KO'NIKMALAR")
        
        c.setFillColorRGB(1, 1, 1)
        c.setFont("Helvetica", 9)
        current_y -= 18
        
        for skill in data.skills[:12]:
            lines = wrap_text(skill, max_sidebar_text - 25, "Helvetica", 9, c)
            for i, line in enumerate(lines):
                prefix = "• " if i == 0 else "  "
                c.drawString(18, current_y, prefix + line)
                current_y -= 12
    
    # Languages Section
    if data.languages:
        current_y -= 15
        c.setFillColorRGB(*accent_color)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(15, current_y, "TILLAR")
        
        c.setFillColorRGB(1, 1, 1)
        c.setFont("Helvetica", 9)
        current_y -= 18
        
        for lang in data.languages:
            level_text = get_language_level_text(lang.level)
            c.drawString(18, current_y, f"• {lang.name}")
            c.setFont("Helvetica-Oblique", 8)
            c.drawString(22, current_y - 11, f"({level_text})")
            c.setFont("Helvetica", 9)
            current_y -= 25
    
    # ========== RIGHT CONTENT ==========
    content_x = sidebar_width + 25
    content_y = height - 50
    content_width = width - sidebar_width - 50
    
    # Summary
    if data.summary:
        c.setFillColorRGB(0.2, 0.25, 0.3)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(content_x, content_y, "QISQACHA MA'LUMOT")
        
        c.setStrokeColorRGB(0.4, 0.4, 0.9)
        c.setLineWidth(2)
        c.line(content_x, content_y - 4, content_x + 140, content_y - 4)
        
        content_y -= 22
        c.setFillColorRGB(0.3, 0.3, 0.4)
        c.setFont("Helvetica", 10)
        
        summary_lines = wrap_text(data.summary, content_width, "Helvetica", 10, c)
        for line in summary_lines[:6]:
            c.drawString(content_x, content_y, line)
            content_y -= 14
    
    # Experience
    if data.experience:
        content_y -= 20
        c.setFillColorRGB(0.2, 0.25, 0.3)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(content_x, content_y, "ISH TAJRIBASI")
        
        c.setStrokeColorRGB(0.4, 0.4, 0.9)
        c.line(content_x, content_y - 4, content_x + 110, content_y - 4)
        
        content_y -= 22
        
        for exp in data.experience[:4]:
            if content_y < 100:
                c.showPage()
                content_y = height - 50
            
            c.setFillColorRGB(0.15, 0.15, 0.2)
            c.setFont("Helvetica-Bold", 11)
            pos_lines = wrap_text(exp.position, content_width, "Helvetica-Bold", 11, c)
            for line in pos_lines:
                c.drawString(content_x, content_y, line)
                content_y -= 14
            
            c.setFillColorRGB(0.4, 0.4, 0.9)
            c.setFont("Helvetica", 10)
            comp_lines = wrap_text(exp.company, content_width, "Helvetica", 10, c)
            for line in comp_lines:
                c.drawString(content_x, content_y, line)
                content_y -= 13
            
            if exp.startDate or exp.endDate:
                c.setFillColorRGB(0.5, 0.5, 0.5)
                c.setFont("Helvetica-Oblique", 9)
                c.drawString(content_x, content_y, f"{exp.startDate} - {exp.endDate}")
                content_y -= 13
            
            if exp.description:
                c.setFillColorRGB(0.35, 0.35, 0.4)
                c.setFont("Helvetica", 9)
                desc_lines = wrap_text(exp.description, content_width - 10, "Helvetica", 9, c)
                for line in desc_lines[:4]:
                    c.drawString(content_x + 8, content_y, line)
                    content_y -= 12
            
            content_y -= 12
    
    # Education
    if data.education:
        content_y -= 10
        c.setFillColorRGB(0.2, 0.25, 0.3)
        c.setFont("Helvetica-Bold", 13)
        c.drawString(content_x, content_y, "TA'LIM")
        
        c.setStrokeColorRGB(0.4, 0.4, 0.9)
        c.line(content_x, content_y - 4, content_x + 70, content_y - 4)
        
        content_y -= 22
        
        for edu in data.education[:3]:
            c.setFillColorRGB(0.15, 0.15, 0.2)
            c.setFont("Helvetica-Bold", 11)
            deg_lines = wrap_text(edu.degree, content_width, "Helvetica-Bold", 11, c)
            for line in deg_lines:
                c.drawString(content_x, content_y, line)
                content_y -= 14
            
            c.setFillColorRGB(0.4, 0.4, 0.9)
            c.setFont("Helvetica", 10)
            sch_lines = wrap_text(edu.school, content_width, "Helvetica", 10, c)
            for line in sch_lines:
                c.drawString(content_x, content_y, line)
                content_y -= 13
            
            if edu.startDate or edu.endDate:
                c.setFillColorRGB(0.5, 0.5, 0.5)
                c.setFont("Helvetica-Oblique", 9)
                c.drawString(content_x, content_y, f"{edu.startDate} - {edu.endDate}")
                content_y -= 13
            
            content_y -= 15
    
    c.save()
    buffer.seek(0)
    return buffer


# ========================================
# Template 2 - Klassik (Clean Professional)
# ========================================

def generate_template_2(data: CVData) -> io.BytesIO:
    """Classic professional template - resume2.pdf style"""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    
    margin = 50
    content_width = width - margin * 2
    
    # Header with photo
    header_y = height - 60
    
    # Photo on left
    photo_x = margin + 40
    photo_y = header_y - 30
    photo_radius = 40
    
    if data.photo:
        img_data = decode_base64_image(data.photo)
        draw_circular_photo(c, img_data, photo_x, photo_y, photo_radius)
    else:
        c.setFillColorRGB(0.85, 0.85, 0.85)
        c.circle(photo_x, photo_y, photo_radius, fill=True, stroke=False)
    
    # Name and title on right of photo
    name_x = photo_x + photo_radius + 25
    c.setFillColorRGB(0.15, 0.15, 0.2)
    c.setFont("Helvetica-Bold", 22)
    
    name_lines = wrap_text(data.fullName, content_width - 120, "Helvetica-Bold", 22, c)
    name_y = header_y
    for line in name_lines:
        c.drawString(name_x, name_y, line)
        name_y -= 26
    
    c.setFillColorRGB(0.4, 0.4, 0.5)
    c.setFont("Helvetica", 12)
    job_lines = wrap_text(data.jobTitle, content_width - 120, "Helvetica", 12, c)
    for line in job_lines:
        c.drawString(name_x, name_y, line)
        name_y -= 16
    
    # Contact info line
    current_y = photo_y - photo_radius - 30
    c.setFillColorRGB(0.3, 0.3, 0.4)
    c.setFont("Helvetica", 9)
    
    contact_parts = []
    if data.phone:
        contact_parts.append(data.phone)
    if data.email:
        contact_parts.append(data.email)
    if data.location:
        contact_parts.append(data.location)
    
    contact_text = " | ".join(contact_parts)
    contact_lines = wrap_text(contact_text, content_width, "Helvetica", 9, c)
    for line in contact_lines:
        c.drawString(margin, current_y, line)
        current_y -= 12
    
    if data.linkedin:
        c.setFillColorRGB(0.2, 0.4, 0.8)
        linkedin_lines = wrap_text(data.linkedin, content_width, "Helvetica", 9, c)
        for line in linkedin_lines:
            c.drawString(margin, current_y, line)
            current_y -= 12
    
    # Divider line
    current_y -= 10
    c.setStrokeColorRGB(0.8, 0.8, 0.8)
    c.setLineWidth(1)
    c.line(margin, current_y, width - margin, current_y)
    current_y -= 20
    
    def draw_section_title(title, y):
        c.setFillColorRGB(0.2, 0.3, 0.5)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(margin, y, title)
        c.setStrokeColorRGB(0.2, 0.3, 0.5)
        c.setLineWidth(1)
        c.line(margin, y - 3, margin + 80, y - 3)
        return y - 20
    
    # Summary
    if data.summary:
        current_y = draw_section_title("PROFIL", current_y)
        c.setFillColorRGB(0.3, 0.3, 0.35)
        c.setFont("Helvetica", 10)
        summary_lines = wrap_text(data.summary, content_width, "Helvetica", 10, c)
        for line in summary_lines[:5]:
            c.drawString(margin, current_y, line)
            current_y -= 14
        current_y -= 15
    
    # Experience
    if data.experience:
        current_y = draw_section_title("TAJRIBA", current_y)
        for exp in data.experience[:4]:
            if current_y < 100:
                c.showPage()
                current_y = height - 50
            
            c.setFillColorRGB(0.15, 0.15, 0.2)
            c.setFont("Helvetica-Bold", 11)
            pos_lines = wrap_text(exp.position, content_width, "Helvetica-Bold", 11, c)
            for line in pos_lines:
                c.drawString(margin, current_y, line)
                current_y -= 14
            
            c.setFillColorRGB(0.3, 0.3, 0.4)
            c.setFont("Helvetica", 10)
            c.drawString(margin, current_y, exp.company)
            if exp.startDate or exp.endDate:
                date_text = f" | {exp.startDate} - {exp.endDate}"
                c.drawString(margin + c.stringWidth(exp.company, "Helvetica", 10), current_y, date_text)
            current_y -= 14
            
            if exp.description:
                c.setFont("Helvetica", 9)
                desc_lines = wrap_text(exp.description, content_width - 15, "Helvetica", 9, c)
                for line in desc_lines[:3]:
                    c.drawString(margin + 10, current_y, line)
                    current_y -= 12
            current_y -= 12
        current_y -= 5
    
    # Education
    if data.education:
        current_y = draw_section_title("TA'LIM", current_y)
        for edu in data.education[:3]:
            c.setFillColorRGB(0.15, 0.15, 0.2)
            c.setFont("Helvetica-Bold", 11)
            deg_lines = wrap_text(edu.degree, content_width, "Helvetica-Bold", 11, c)
            for line in deg_lines:
                c.drawString(margin, current_y, line)
                current_y -= 14
            
            c.setFillColorRGB(0.3, 0.3, 0.4)
            c.setFont("Helvetica", 10)
            sch_line = edu.school
            if edu.startDate or edu.endDate:
                sch_line += f" | {edu.startDate} - {edu.endDate}"
            sch_lines = wrap_text(sch_line, content_width, "Helvetica", 10, c)
            for line in sch_lines:
                c.drawString(margin, current_y, line)
                current_y -= 13
            current_y -= 12
        current_y -= 5
    
    # Skills
    if data.skills:
        current_y = draw_section_title("KO'NIKMALAR", current_y)
        c.setFillColorRGB(0.3, 0.3, 0.35)
        c.setFont("Helvetica", 10)
        skills_text = " • ".join(data.skills[:15])
        skills_lines = wrap_text(skills_text, content_width, "Helvetica", 10, c)
        for line in skills_lines:
            c.drawString(margin, current_y, line)
            current_y -= 13
        current_y -= 10
    
    # Languages
    if data.languages:
        current_y = draw_section_title("TILLAR", current_y)
        c.setFont("Helvetica", 10)
        for lang in data.languages:
            level_text = get_language_level_text(lang.level)
            c.setFillColorRGB(0.2, 0.2, 0.25)
            c.drawString(margin, current_y, f"{lang.name}:")
            c.setFillColorRGB(0.4, 0.4, 0.5)
            c.drawString(margin + 80, current_y, level_text)
            current_y -= 14
    
    c.save()
    buffer.seek(0)
    return buffer


# ========================================
# Template 3 - Minimal (Clean & Simple)
# ========================================

def generate_template_3(data: CVData) -> io.BytesIO:
    """Minimal clean template - resume3.pdf style"""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    
    margin = 60
    content_width = width - margin * 2
    
    current_y = height - 60
    
    # Name - centered, large
    c.setFillColorRGB(0.1, 0.1, 0.15)
    c.setFont("Helvetica-Bold", 28)
    name_lines = wrap_text(data.fullName, content_width, "Helvetica-Bold", 28, c)
    for line in name_lines:
        text_width = c.stringWidth(line, "Helvetica-Bold", 28)
        c.drawString((width - text_width) / 2, current_y, line)
        current_y -= 34
    
    # Job title - centered
    c.setFillColorRGB(0.4, 0.4, 0.45)
    c.setFont("Helvetica", 14)
    job_lines = wrap_text(data.jobTitle, content_width, "Helvetica", 14, c)
    for line in job_lines:
        text_width = c.stringWidth(line, "Helvetica", 14)
        c.drawString((width - text_width) / 2, current_y, line)
        current_y -= 18
    
    # Contact - centered line
    current_y -= 15
    c.setFont("Helvetica", 9)
    c.setFillColorRGB(0.3, 0.3, 0.35)
    
    contact_parts = []
    if data.email:
        contact_parts.append(data.email)
    if data.phone:
        contact_parts.append(data.phone)
    if data.location:
        contact_parts.append(data.location)
    
    contact_text = "  •  ".join(contact_parts)
    contact_lines = wrap_text(contact_text, content_width, "Helvetica", 9, c)
    for line in contact_lines:
        text_width = c.stringWidth(line, "Helvetica", 9)
        c.drawString((width - text_width) / 2, current_y, line)
        current_y -= 12
    
    # Thin divider
    current_y -= 20
    c.setStrokeColorRGB(0.85, 0.85, 0.85)
    c.setLineWidth(0.5)
    c.line(margin, current_y, width - margin, current_y)
    current_y -= 25
    
    # Photo on right side if exists
    if data.photo:
        img_data = decode_base64_image(data.photo)
        draw_circular_photo(c, img_data, width - margin - 45, height - 90, 42)
    
    def section_header(title, y):
        c.setFillColorRGB(0.1, 0.1, 0.15)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(margin, y, title.upper())
        return y - 16
    
    # Summary
    if data.summary:
        current_y = section_header("Haqida", current_y)
        c.setFillColorRGB(0.25, 0.25, 0.3)
        c.setFont("Helvetica", 10)
        summary_lines = wrap_text(data.summary, content_width, "Helvetica", 10, c)
        for line in summary_lines[:4]:
            c.drawString(margin, current_y, line)
            current_y -= 13
        current_y -= 18
    
    # Experience
    if data.experience:
        current_y = section_header("Tajriba", current_y)
        for exp in data.experience[:3]:
            if current_y < 80:
                c.showPage()
                current_y = height - 50
            
            c.setFillColorRGB(0.1, 0.1, 0.15)
            c.setFont("Helvetica-Bold", 10)
            header = f"{exp.position} - {exp.company}"
            header_lines = wrap_text(header, content_width, "Helvetica-Bold", 10, c)
            for line in header_lines:
                c.drawString(margin, current_y, line)
                current_y -= 13
            
            if exp.startDate or exp.endDate:
                c.setFillColorRGB(0.5, 0.5, 0.55)
                c.setFont("Helvetica-Oblique", 9)
                c.drawString(margin, current_y, f"{exp.startDate} - {exp.endDate}")
                current_y -= 12
            
            if exp.description:
                c.setFillColorRGB(0.3, 0.3, 0.35)
                c.setFont("Helvetica", 9)
                desc_lines = wrap_text(exp.description, content_width - 10, "Helvetica", 9, c)
                for line in desc_lines[:3]:
                    c.drawString(margin + 5, current_y, line)
                    current_y -= 11
            current_y -= 12
        current_y -= 8
    
    # Education
    if data.education:
        current_y = section_header("Ta'lim", current_y)
        for edu in data.education[:2]:
            c.setFillColorRGB(0.1, 0.1, 0.15)
            c.setFont("Helvetica-Bold", 10)
            edu_header = f"{edu.degree} - {edu.school}"
            edu_lines = wrap_text(edu_header, content_width, "Helvetica-Bold", 10, c)
            for line in edu_lines:
                c.drawString(margin, current_y, line)
                current_y -= 13
            
            if edu.startDate or edu.endDate:
                c.setFillColorRGB(0.5, 0.5, 0.55)
                c.setFont("Helvetica-Oblique", 9)
                c.drawString(margin, current_y, f"{edu.startDate} - {edu.endDate}")
                current_y -= 12
            current_y -= 10
        current_y -= 8
    
    # Skills
    if data.skills:
        current_y = section_header("Ko'nikmalar", current_y)
        c.setFillColorRGB(0.25, 0.25, 0.3)
        c.setFont("Helvetica", 10)
        skills_text = ", ".join(data.skills[:12])
        skills_lines = wrap_text(skills_text, content_width, "Helvetica", 10, c)
        for line in skills_lines:
            c.drawString(margin, current_y, line)
            current_y -= 13
    
    c.save()
    buffer.seek(0)
    return buffer


# ========================================
# Template 4 - Kreativ (Colorful Creative)
# ========================================

def generate_template_4(data: CVData) -> io.BytesIO:
    """Creative colorful template - resume.pdf style"""
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    
    # Colors
    primary_color = (0.95, 0.6, 0.1)  # Orange
    secondary_color = (0.2, 0.5, 0.7)  # Blue
    
    # Top colored bar
    c.setFillColorRGB(*primary_color)
    c.rect(0, height - 120, width, 120, fill=True, stroke=False)
    
    # Name in header
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 26)
    name_lines = wrap_text(data.fullName, width - 180, "Helvetica-Bold", 26, c)
    name_y = height - 50
    for line in name_lines:
        c.drawString(30, name_y, line)
        name_y -= 30
    
    # Job title
    c.setFont("Helvetica", 14)
    job_lines = wrap_text(data.jobTitle, width - 180, "Helvetica", 14, c)
    for line in job_lines:
        c.drawString(30, name_y, line)
        name_y -= 18
    
    # Photo on right
    photo_x = width - 80
    photo_y = height - 70
    photo_radius = 50
    
    if data.photo:
        img_data = decode_base64_image(data.photo)
        draw_circular_photo(c, img_data, photo_x, photo_y, photo_radius)
    else:
        c.setFillColorRGB(1, 1, 1, 0.3)
        c.circle(photo_x, photo_y, photo_radius, fill=True, stroke=False)
    
    # Contact bar
    current_y = height - 140
    c.setFillColorRGB(*secondary_color)
    c.rect(0, current_y - 25, width, 30, fill=True, stroke=False)
    
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica", 9)
    contact_parts = []
    if data.phone:
        contact_parts.append(f"📱 {data.phone}")
    if data.email:
        contact_parts.append(f"✉️ {data.email}")
    if data.location:
        contact_parts.append(f"📍 {data.location}")
    
    contact_text = "  |  ".join(contact_parts)
    contact_lines = wrap_text(contact_text, width - 60, "Helvetica", 9, c)
    for line in contact_lines[:1]:
        c.drawString(30, current_y - 15, line)
    
    current_y -= 55
    margin = 40
    content_width = width - margin * 2
    
    # Two columns
    left_x = margin
    right_x = width / 2 + 20
    col_width = (width - margin * 2) / 2 - 20
    
    left_y = current_y
    right_y = current_y
    
    def colored_header(title, x, y, color):
        c.setFillColorRGB(*color)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(x, y, title)
        c.setStrokeColorRGB(*color)
        c.setLineWidth(2)
        c.line(x, y - 3, x + 60, y - 3)
        return y - 20
    
    # LEFT COLUMN
    # Summary
    if data.summary:
        left_y = colored_header("PROFIL", left_x, left_y, primary_color)
        c.setFillColorRGB(0.25, 0.25, 0.3)
        c.setFont("Helvetica", 9)
        summary_lines = wrap_text(data.summary, col_width, "Helvetica", 9, c)
        for line in summary_lines[:5]:
            c.drawString(left_x, left_y, line)
            left_y -= 12
        left_y -= 15
    
    # Skills
    if data.skills:
        left_y = colored_header("KO'NIKMALAR", left_x, left_y, secondary_color)
        c.setFillColorRGB(0.3, 0.3, 0.35)
        c.setFont("Helvetica", 9)
        for skill in data.skills[:8]:
            skill_lines = wrap_text(f"▪ {skill}", col_width, "Helvetica", 9, c)
            for line in skill_lines:
                c.drawString(left_x, left_y, line)
                left_y -= 11
        left_y -= 15
    
    # Languages
    if data.languages:
        left_y = colored_header("TILLAR", left_x, left_y, primary_color)
        c.setFont("Helvetica", 9)
        for lang in data.languages:
            level_text = get_language_level_text(lang.level)
            c.setFillColorRGB(0.2, 0.2, 0.25)
            c.drawString(left_x, left_y, f"▪ {lang.name}")
            c.setFillColorRGB(0.45, 0.45, 0.5)
            c.setFont("Helvetica-Oblique", 8)
            c.drawString(left_x + 10, left_y - 10, f"({level_text})")
            c.setFont("Helvetica", 9)
            left_y -= 22
    
    # RIGHT COLUMN
    # Experience
    if data.experience:
        right_y = colored_header("TAJRIBA", right_x, right_y, secondary_color)
        for exp in data.experience[:3]:
            c.setFillColorRGB(0.15, 0.15, 0.2)
            c.setFont("Helvetica-Bold", 10)
            pos_lines = wrap_text(exp.position, col_width, "Helvetica-Bold", 10, c)
            for line in pos_lines:
                c.drawString(right_x, right_y, line)
                right_y -= 13
            
            c.setFillColorRGB(*secondary_color)
            c.setFont("Helvetica", 9)
            comp_lines = wrap_text(exp.company, col_width, "Helvetica", 9, c)
            for line in comp_lines:
                c.drawString(right_x, right_y, line)
                right_y -= 11
            
            if exp.startDate or exp.endDate:
                c.setFillColorRGB(0.5, 0.5, 0.55)
                c.setFont("Helvetica-Oblique", 8)
                c.drawString(right_x, right_y, f"{exp.startDate} - {exp.endDate}")
                right_y -= 11
            
            if exp.description:
                c.setFillColorRGB(0.35, 0.35, 0.4)
                c.setFont("Helvetica", 8)
                desc_lines = wrap_text(exp.description, col_width - 5, "Helvetica", 8, c)
                for line in desc_lines[:2]:
                    c.drawString(right_x + 3, right_y, line)
                    right_y -= 10
            right_y -= 12
        right_y -= 10
    
    # Education
    if data.education:
        right_y = colored_header("TA'LIM", right_x, right_y, primary_color)
        for edu in data.education[:2]:
            c.setFillColorRGB(0.15, 0.15, 0.2)
            c.setFont("Helvetica-Bold", 10)
            deg_lines = wrap_text(edu.degree, col_width, "Helvetica-Bold", 10, c)
            for line in deg_lines:
                c.drawString(right_x, right_y, line)
                right_y -= 13
            
            c.setFillColorRGB(*primary_color)
            c.setFont("Helvetica", 9)
            sch_lines = wrap_text(edu.school, col_width, "Helvetica", 9, c)
            for line in sch_lines:
                c.drawString(right_x, right_y, line)
                right_y -= 11
            
            if edu.startDate or edu.endDate:
                c.setFillColorRGB(0.5, 0.5, 0.55)
                c.setFont("Helvetica-Oblique", 8)
                c.drawString(right_x, right_y, f"{edu.startDate} - {edu.endDate}")
                right_y -= 11
            right_y -= 12
    
    c.save()
    buffer.seek(0)
    return buffer


# ========================================
# Main Generator Function
# ========================================

def generate_cv_from_template(data: CVData) -> io.BytesIO:
    """Generate CV PDF based on selected template"""
    template_id = data.templateId or 1
    
    if template_id == 1:
        return generate_template_1(data)  # resume1.pdf style
    elif template_id == 2:
        return generate_template_2(data)  # resume2.pdf style
    elif template_id == 3:
        return generate_template_3(data)  # resume3.pdf style
    elif template_id == 4:
        return generate_template_4(data)  # resume.pdf style
    else:
        return generate_template_1(data)  # Default


# ========================================
# API Endpoints
# ========================================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "ok",
        "message": "CV Generator Pro API ishlamoqda!",
        "version": "2.0.0",
        "templates": ["Zamonaviy", "Klassik", "Minimal", "Kreativ"]
    }


@app.get("/health")
async def health_check():
    """Health check for monitoring"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/templates")
async def get_templates():
    """List available templates"""
    return {
        "templates": [
            {"id": 1, "name": "Zamonaviy", "file": "resume1.pdf", "description": "Qora sidebar bilan zamonaviy"},
            {"id": 2, "name": "Klassik", "file": "resume2.pdf", "description": "Professional klassik dizayn"},
            {"id": 3, "name": "Minimal", "file": "resume3.pdf", "description": "Oddiy va toza ko'rinish"},
            {"id": 4, "name": "Kreativ", "file": "resume.pdf", "description": "Rangli kreativ dizayn"}
        ]
    }


@app.post("/generate-cv")
async def generate_cv_endpoint(data: CVData):
    """Generate PDF CV from provided data using selected template"""
    try:
        pdf_buffer = generate_cv_from_template(data)
        filename = f"{data.fullName.replace(' ', '_')}_CV.pdf"
        
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"'
            }
        )
        
    except Exception as e:
        print(f"Error generating CV: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"CV yaratishda xatolik: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
