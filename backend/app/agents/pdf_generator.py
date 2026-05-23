import os
import subprocess
from typing import Dict, Any

def convert_text_to_styled_html(text: str) -> str:
    """Converts raw resume text into a highly styled modern HTML structure."""
    lines = text.split('\n')
    formatted_body = ""
    in_list = False
    
    for line in lines:
        line_strip = line.strip()
        if not line_strip:
            if in_list:
                formatted_body += "</ul>\n"
                in_list = False
            continue
            
        # Check if it's a section header
        if line_strip.isupper() and len(line_strip) < 40 and not line_strip.startswith(("-", "*", "•")):
            if in_list:
                formatted_body += "</ul>\n"
                in_list = False
            formatted_body += f"<h2>{line_strip}</h2>\n"
            
        # Check if it's a bullet point
        elif line_strip.startswith(("-", "*", "•")):
            if not in_list:
                formatted_body += '<ul class="exp-details">\n'
                in_list = True
            content = line_strip.lstrip("-*• ").strip()
            formatted_body += f"<li>{content}</li>\n"
            
        # Check if it's a job experience header (e.g. TECH MAHINDRA | SI Head | ...)
        elif "|" in line_strip:
            if in_list:
                formatted_body += "</ul>\n"
                in_list = False
            parts = [p.strip() for p in line_strip.split("|")]
            formatted_body += '<div class="exp-header">'
            formatted_body += '<div class="exp-title-group">'
            if len(parts) >= 2:
                formatted_body += f'<span class="exp-company">{parts[0]}</span>'
                formatted_body += '<span class="exp-separator">|</span>'
                formatted_body += f'<span class="exp-role">{parts[1]}</span>'
                for part in parts[2:-1]:
                    formatted_body += '<span class="exp-separator">|</span>'
                    formatted_body += f'<span>{part}</span>'
            else:
                formatted_body += f'<span>{line_strip}</span>'
            formatted_body += '</div>'
            if len(parts) >= 1:
                formatted_body += f'<span class="exp-dates">{parts[-1]}</span>'
            formatted_body += '</div>\n'
            
        # Regular paragraph/content
        else:
            if in_list:
                formatted_body += "</ul>\n"
                in_list = False
                
            if "@" in line_strip or "+" in line_strip or "linkedin.com" in line_strip:
                formatted_body += f'<div class="contact-info">{line_strip}</div>\n'
            elif len(line_strip) < 60 and ("Bachelor" in line_strip or "University" in line_strip or "Degree" in line_strip or "School" in line_strip):
                formatted_body += f'<div class="edu-item">{line_strip}</div>\n'
            else:
                formatted_body += f'<p class="summary">{line_strip}</p>\n'
                
    if in_list:
        formatted_body += "</ul>\n"
        
    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Optimized Resume</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}
        body {{
            font-family: 'Inter', sans-serif;
            color: #334155;
            background: #fff;
            line-height: 1.45;
            padding: 30px;
            font-size: 13px;
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
        }}
        h2 {{
            font-size: 14px;
            font-weight: 700;
            color: #1e293b;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            border-bottom: 2px solid #cbd5e1;
            padding-bottom: 4px;
            margin-top: 15px;
            margin-bottom: 10px;
            page-break-after: avoid;
        }}
        p.summary {{
            text-align: justify;
            color: #334155;
            font-size: 12.5px;
            margin-bottom: 10px;
        }}
        .contact-info {{
            display: flex;
            justify-content: center;
            flex-wrap: wrap;
            gap: 15px;
            margin-top: 8px;
            margin-bottom: 15px;
            font-size: 12px;
            color: #475569;
            border-bottom: 1px solid #cbd5e1;
            padding-bottom: 10px;
        }}
        .exp-header {{
            display: flex;
            justify-content: space-between;
            font-size: 13px;
            margin-top: 10px;
            margin-bottom: 4px;
            page-break-after: avoid;
        }}
        .exp-title-group {{
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            font-weight: 600;
        }}
        .exp-company {{
            color: #0f172a;
        }}
        .exp-separator {{
            color: #94a3b8;
        }}
        .exp-role {{
            color: #0d9488;
        }}
        .exp-dates {{
            font-weight: 500;
            color: #64748b;
            font-size: 12px;
        }}
        .exp-details {{
            list-style-type: disc;
            margin-left: 18px;
            font-size: 12px;
            color: #334155;
        }}
        .exp-details li {{
            margin-bottom: 3px;
            text-align: justify;
            padding-left: 2px;
        }}
        .edu-item {{
            font-weight: 600;
            color: #1e293b;
            margin-bottom: 6px;
            font-size: 12.5px;
        }}
        @media print {{
            body {{
                padding: 0;
                font-size: 11px;
            }}
            .container {{
                max-width: 100%;
            }}
            .exp-details {{
                margin-left: 15px;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        {formatted_body}
    </div>
</body>
</html>"""
    return html_content

def run_pdf_generator_agent(state: Dict[str, Any]) -> Dict[str, Any]:
    print("[PDF Generation Agent] Converting optimized resume to PDF...")
    
    # We use 'suggested_resume_text' which the human approved to become the final resume
    final_resume_text = state.get("suggested_resume_text", "")
    if not final_resume_text:
        final_resume_text = state.get("resume_text", "No resume provided.")
        
    html_content = convert_text_to_styled_html(final_resume_text)
    os.makedirs("downloads", exist_ok=True)
    
    # Save the styled HTML copy
    html_path = f"downloads/resume_{state.get('user_id', 'unknown')}.html"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
        
    pdf_path = f"downloads/resume_{state.get('user_id', 'unknown')}.pdf"
    
    # Try using Headless Edge (Chromium) on Windows to print to PDF without watermarks
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    if os.path.exists(edge_path):
        try:
            print("[PDF Generation Agent] Generating PDF via Microsoft Edge Headless...")
            subprocess.run([
                edge_path,
                "--headless",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                html_path
            ], check=True, capture_output=True)
            state["pdf_url"] = f"/{pdf_path}"
            print(f"[PDF Generation Agent] Successfully generated watermark-free PDF: {pdf_path}")
            return state
        except subprocess.CalledProcessError as e:
            error_msg = e.stderr.decode(errors='ignore') if e.stderr else str(e)
            print(f"[PDF Generation Agent] Edge conversion failed: {error_msg}")
            if "used by another process" in error_msg or "access" in error_msg.lower():
                print("[PDF Generation Agent] ERROR: PDF file is locked/open in another process.")
    
    # Try WeasyPrint fallback if Edge is not found or fails
    try:
        from weasyprint import HTML
        print("[PDF Generation Agent] Attempting WeasyPrint conversion...")
        HTML(string=html_content).write_pdf(pdf_path)
        state["pdf_url"] = f"/{pdf_path}"
        print(f"[PDF Generation Agent] Successfully generated via WeasyPrint: {pdf_path}")
        
    except ImportError:
        print("[PDF Generation Agent] WeasyPrint not installed. Falling back to HTML file URL.")
        state["pdf_url"] = f"/{html_path}"
        
    except Exception as e:
        print(f"[PDF Generation Agent] Error generating PDF: {e}")
        print("[PDF Generation Agent] Falling back to HTML file URL.")
        state["pdf_url"] = f"/{html_path}"
        
    return state
