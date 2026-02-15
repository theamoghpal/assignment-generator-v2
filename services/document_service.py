"""
Document Service
Handles Word document creation with professional formatting
"""

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pathlib import Path
import re
from datetime import datetime


class DocumentService:
    """Service for creating professionally formatted Word documents"""
    
    def __init__(self):
        self.first_line_indent = Inches(0.5)
        self.hanging_indent_left = Inches(0.5)
        self.hanging_indent_by = Inches(0.5)
    
    def _setup_document_style(self, doc: Document):
        """Configure document-wide styles"""
        style = doc.styles["Normal"]
        font = style.font
        font.name = "Times New Roman"
        font.size = Pt(12)
        style._element.rPr.rFonts.set(qn("w:ascii"), "Times New Roman")
        style._element.rPr.rFonts.set(qn("w:hAnsi"), "Times New Roman")
    
    def _tighten_spacing(self, paragraph):
        """Apply consistent paragraph spacing"""
        pf = paragraph.paragraph_format
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 2  # Double spacing
        return paragraph
    
    def _add_title(self, doc: Document, text: str):
        """Add centered, bold title"""
        text = text.replace("Title:", "").strip()
        p = self._tighten_spacing(doc.add_paragraph())
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(12)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = None
        return p
    
    def _add_heading(self, doc: Document, text: str):
        """Add bold heading"""
        p = self._tighten_spacing(doc.add_paragraph())
        run = p.add_run(text)
        run.bold = True
        p.paragraph_format.first_line_indent = None
        return p
    
    def _add_body_paragraph(self, doc: Document, text: str):
        """Add body paragraph with first-line indent"""
        p = self._tighten_spacing(doc.add_paragraph(text))
        p.paragraph_format.first_line_indent = self.first_line_indent
        return p
    
    def _add_references_section(self, doc: Document, references: list):
        """Add references on new page with hanging indent"""
        if not references:
            return
        
        # New page
        doc.add_page_break()
        
        # Centered "References" heading
        ref_heading = self._tighten_spacing(doc.add_paragraph())
        ref_heading.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = ref_heading.add_run("References")
        run.bold = True
        run.font.size = Pt(12)
        ref_heading.paragraph_format.first_line_indent = None
        
        # Add each reference with hanging indent
        for ref in references:
            # Remove [REF] prefix if present
            ref_text = ref.strip()
            if ref_text.startswith("[REF]"):
                ref_text = ref_text[5:].strip()
            
            p = self._tighten_spacing(doc.add_paragraph(ref_text))
            pf = p.paragraph_format
            pf.first_line_indent = -self.hanging_indent_by  # Negative = hanging
            pf.left_indent = self.hanging_indent_left
    
    def create_document(
        self,
        content: str,
        references: list,
        output_path: Path
    ) -> Path:
        """
        Create a professionally formatted Word document
        
        Args:
            content: Article content with Title:/H1:/H2: markers
            references: List of APA7 references
            output_path: Where to save the document
            
        Returns:
            Path to created document
        """
        doc = Document()
        self._setup_document_style(doc)
        
        lines = content.splitlines()
        
        # Find and add title (first non-empty line)
        title_found = False
        content_start_idx = 0
        
        for i, line in enumerate(lines):
            line = line.strip()
            if line:
                self._add_title(doc, line)
                title_found = True
                content_start_idx = i + 1
                break
        
        # Process remaining lines
        for line in lines[content_start_idx:]:
            line = line.strip()
            if not line:
                continue
            
            # Check if it's a heading
            is_heading = (
                line.startswith(("H1:", "H2:")) or
                (len(line) < 80 and line.endswith(":"))
            )
            
            # Clean heading markers
            clean_line = line.replace("H1:", "").replace("H2:", "").strip()
            
            if is_heading:
                self._add_heading(doc, clean_line)
            else:
                self._add_body_paragraph(doc, clean_line)
        
        # Add references section
        self._add_references_section(doc, references)
        
        # Save document
        output_path.parent.mkdir(parents=True, exist_ok=True)
        doc.save(str(output_path))
        
        return output_path
