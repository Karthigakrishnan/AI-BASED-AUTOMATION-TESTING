import os
import re
from fpdf import FPDF

class ProjectReport(FPDF):
    def header(self):
        self.set_font('helvetica', 'B', 15)
        self.cell(0, 10, 'AI Mobile Test Automation Platform - Progress Report', border=False, align='C')
        self.ln(15)

    def footer(self):
        self.set_y(-15)
        self.set_font('helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def generate_pdf(md_path, pdf_path):
    pdf = ProjectReport()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=15)

    if not os.path.exists(md_path):
        print(f"Error: {md_path} not found.")
        return

    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Simple Markdown Parsing
    lines = content.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            pdf.ln(5)
            continue
            
        # Headings
        if line.startswith('###'):
            pdf.set_font('helvetica', 'B', 12)
            pdf.cell(0, 10, line.replace('###', '').strip(), ln=True)
            pdf.ln(2)
        elif line.startswith('##'):
            pdf.set_font('helvetica', 'B', 14)
            pdf.cell(0, 10, line.replace('##', '').strip(), ln=True)
            pdf.ln(3)
        elif line.startswith('#'):
            # Skip main title since it's in header
            continue
            
        # Tables (Simplified)
        elif line.startswith('|'):
            if '---' in line: continue
            pdf.set_font('helvetica', '', 10)
            parts = [p.strip() for p in line.split('|') if p.strip()]
            if parts:
                for part in parts:
                    pdf.write(5, f" {part} |")
                pdf.ln(7)
                
        # Bullet points
        elif line.startswith('- ') or line.startswith('* '):
            pdf.set_font('helvetica', '', 11)
            text = line[2:].strip()
            # Clean up bolding
            text = text.replace('**', '')
            pdf.cell(5)
            pdf.multi_cell(0, 7, f"• {text}")
            
        # Blockquotes/Alerts
        elif line.startswith('>'):
            pdf.set_font('helvetica', 'I', 10)
            text = line.replace('>', '').replace('[!IMPORTANT]', 'IMPORTANT:').strip()
            pdf.set_fill_color(240, 240, 240)
            pdf.multi_cell(0, 7, text, fill=True)
            pdf.ln(2)
            
        # Numbered lists
        elif re.match(r'^\d+\.', line):
            pdf.set_font('helvetica', '', 11)
            pdf.cell(5)
            pdf.multi_cell(0, 7, line)
            
        # Normal text
        else:
            pdf.set_font('helvetica', '', 11)
            # Remove basic markdown formatting
            text = line.replace('**', '').replace('`', '')
            pdf.multi_cell(0, 7, text)

    pdf.output(pdf_path)
    print(f"PDF generated successfully: {pdf_path}")

if __name__ == "__main__":
    artifact_path = r"C:\Users\HP\.gemini\antigravity\brain\c6185041-4888-409f-a2a1-99613e7fd168\project_summary.md"
    output_pdf = "Report.pdf"
    
    # Check if old summary exists and remove it to avoid confusion
    old_summary = "Capstone_Project_Summary.pdf"
    if os.path.exists(old_summary):
        try:
            os.remove(old_summary)
            print(f"Cleaned up old summary: {old_summary}")
        except Exception as e:
            print(f"Warning: Could not remove old summary: {e}")

    generate_pdf(artifact_path, output_pdf)
