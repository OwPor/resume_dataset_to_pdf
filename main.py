import pandas as pd
import re
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT, TA_CENTER
import os
from datetime import datetime

class ResumeParser:
    """Parse resume text and extract structured information"""
    
    def __init__(self, resume_text):
        self.resume_text = resume_text
        self.sections = self._parse_sections()
    
    def _parse_sections(self):
        """Extract different sections from resume text"""
        sections = {
            'name': '',
            'contact': '',
            'skills': '',
            'education': '',
            'experience': '',
            'projects': '',
            'other': ''
        }
        
        # Split text into lines for processing
        lines = self.resume_text.split('\n')
        current_section = 'other'
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
                
            # Identify section headers
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in ['skill', 'technical', 'programming']):
                current_section = 'skills'
            elif any(keyword in line_lower for keyword in ['education', 'degree', 'university', 'college']):
                current_section = 'education'
            elif any(keyword in line_lower for keyword in ['experience', 'work', 'employment', 'company']):
                current_section = 'experience'
            elif any(keyword in line_lower for keyword in ['project', 'development']):
                current_section = 'projects'
            elif any(keyword in line_lower for keyword in ['contact', 'email', 'phone']):
                current_section = 'contact'
            
            # Add content to appropriate section
            if sections[current_section]:
                sections[current_section] += '\n' + line
            else:
                sections[current_section] = line
        
        # Extract name (usually first meaningful line)
        sections['name'] = self._extract_name()
        
        return sections
    
    def _extract_name(self):
        """Extract candidate name from resume text"""
        lines = self.resume_text.split('\n')
        for line in lines[:10]:  # Check first 10 lines
            line = line.strip()
            if line and len(line) < 50 and not any(keyword in line.lower() 
                for keyword in ['skill', 'education', 'experience', 'company', 'details']):
                # Simple heuristic: if it's short and doesn't contain common section keywords
                if re.match(r'^[A-Za-z\s\.]+$', line):
                    return line
        return "Resume Candidate"

class ATSResumePDFGenerator:
    """Generate ATS-compliant PDF resumes"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom styles for ATS compliance"""
        # Name style
        self.styles.add(ParagraphStyle(
            name='Name',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=12,
            spaceAfter=6,
            spaceBefore=12,
            fontName='Helvetica-Bold',
            textColor='black'
        ))
        
        # Content style
        self.styles.add(ParagraphStyle(
            name='Content',
            parent=self.styles['Normal'],
            fontSize=10,
            spaceAfter=6,
            fontName='Helvetica',
            leftIndent=0
        ))
    
    def generate_pdf(self, resume_parser, output_filename):
        """Generate ATS-compliant PDF from parsed resume data"""
        doc = SimpleDocTemplate(
            output_filename,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        story = []
        
        # Add name
        if resume_parser.sections['name']:
            story.append(Paragraph(resume_parser.sections['name'], self.styles['Name']))
            story.append(Spacer(1, 12))
        
        # Add contact information
        if resume_parser.sections['contact']:
            story.append(Paragraph("CONTACT INFORMATION", self.styles['SectionHeader']))
            story.append(Paragraph(self._clean_text(resume_parser.sections['contact']), self.styles['Content']))
            story.append(Spacer(1, 12))
        
        # Add skills
        if resume_parser.sections['skills']:
            story.append(Paragraph("SKILLS", self.styles['SectionHeader']))
            story.append(Paragraph(self._clean_text(resume_parser.sections['skills']), self.styles['Content']))
            story.append(Spacer(1, 12))
        
        # Add experience
        if resume_parser.sections['experience']:
            story.append(Paragraph("PROFESSIONAL EXPERIENCE", self.styles['SectionHeader']))
            story.append(Paragraph(self._clean_text(resume_parser.sections['experience']), self.styles['Content']))
            story.append(Spacer(1, 12))
        
        # Add projects
        if resume_parser.sections['projects']:
            story.append(Paragraph("PROJECTS", self.styles['SectionHeader']))
            story.append(Paragraph(self._clean_text(resume_parser.sections['projects']), self.styles['Content']))
            story.append(Spacer(1, 12))
        
        # Add education
        if resume_parser.sections['education']:
            story.append(Paragraph("EDUCATION", self.styles['SectionHeader']))
            story.append(Paragraph(self._clean_text(resume_parser.sections['education']), self.styles['Content']))
            story.append(Spacer(1, 12))
        
        # Add other information
        if resume_parser.sections['other'] and len(resume_parser.sections['other'].strip()) > 20:
            story.append(Paragraph("ADDITIONAL INFORMATION", self.styles['SectionHeader']))
            story.append(Paragraph(self._clean_text(resume_parser.sections['other']), self.styles['Content']))
        
        doc.build(story)
    
    def _clean_text(self, text):
        """Clean text for ATS compliance"""
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Replace special characters that might cause issues
        text = text.replace('â¢', '•')
        text = text.replace('Ã¯', 'i')
        text = text.replace('Ã ', 'a')
        
        # Ensure proper line breaks for readability
        text = text.replace('. ', '.<br/>')
        text = text.replace('* ', '<br/>• ')
        
        return text

def main():
    """Main function to process CSV and generate PDFs"""
    
    # Configuration
    csv_file = "UpdatedResumeDataSet.csv"
    output_dir = "generated_resumes"
    
    # Create output directory
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    
    print(f"Starting resume PDF generation at {datetime.now()}")
    print(f"Reading CSV file: {csv_file}")
    
    try:
        # Read CSV file
        df = pd.read_csv(csv_file)
        print(f"Found {len(df)} resumes to process")
        
        # Initialize PDF generator
        pdf_generator = ATSResumePDFGenerator()
        
        # Process each resume
        for index, row in df.iterrows():
            try:
                category = row['Category']
                resume_text = row['Resume']
                
                # Parse resume
                parser = ResumeParser(resume_text)
                
                # Generate filename
                safe_name = re.sub(r'[^\w\s-]', '', parser.sections['name'])
                safe_name = re.sub(r'[-\s]+', '_', safe_name)
                if not safe_name or safe_name == "Resume_Candidate":
                    safe_name = f"{category}_Resume_{index + 1}"
                
                output_filename = os.path.join(output_dir, f"{safe_name}.pdf")
                
                # Generate PDF
                pdf_generator.generate_pdf(parser, output_filename)
                
                print(f"Generated: {output_filename}")
                
            except Exception as e:
                print(f"Error processing resume {index + 1}: {str(e)}")
                continue
        
        print(f"\nCompleted! Generated PDFs are saved in '{output_dir}' directory")
        print(f"Process finished at {datetime.now()}")
        
    except FileNotFoundError:
        print(f"Error: Could not find CSV file '{csv_file}'")
        print("Please ensure the CSV file is in the same directory as this script")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    main()