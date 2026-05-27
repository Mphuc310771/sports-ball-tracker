import os
import subprocess
import markdown

def convert_report_to_pdf():
    md_path = r"d:\Code\HKII-2026\CV-TH\doanbu\23120098_23120156_23120167\Report\Bao_cao_tong_ket.md"
    html_path = r"d:\Code\HKII-2026\CV-TH\doanbu\23120098_23120156_23120167\Report\Bao_cao_tong_ket.html"
    pdf_path = r"d:\Code\HKII-2026\CV-TH\doanbu\23120098_23120156_23120167\Report\Bao_cao_tong_ket.pdf"
    
    if not os.path.exists(md_path):
        print("[ERROR] Không tìm thấy file markdown báo cáo!")
        return
        
    with open(md_path, 'r', encoding='utf-8') as f:
        md_text = f.read()
        
    # Render markdown to HTML
    body_html = markdown.markdown(md_text, extensions=['extra', 'tables'])
    
    # Beautiful CSS template for the Report
    html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
    @page {{
        size: A4;
        margin: 20mm;
    }}
    body {{
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        line-height: 1.6;
        color: #1e293b;
        font-size: 11pt;
    }}
    h1, h2, h3, h4 {{
        color: #1e3a8a;
        font-weight: bold;
    }}
    h1 {{
        font-size: 20pt;
        border-bottom: 2px solid #1e3a8a;
        padding-bottom: 8px;
        margin-top: 30pt;
        page-break-before: always;
    }}
    h1:first-of-type {{
        page-break-before: avoid;
    }}
    h2 {{
        font-size: 16pt;
        border-bottom: 1px solid #cbd5e1;
        padding-bottom: 5px;
        margin-top: 20pt;
    }}
    h3 {{
        font-size: 13pt;
        margin-top: 15pt;
    }}
    p {{
        margin-bottom: 12pt;
        text-align: justify;
    }}
    ul, ol {{
        margin-bottom: 12pt;
        padding-left: 20pt;
    }}
    li {{
        margin-bottom: 4pt;
    }}
    table {{
        width: 100%;
        border-collapse: collapse;
        margin: 20pt 0;
    }}
    table th, table td {{
        border: 1px solid #cbd5e1;
        padding: 8pt 10pt;
        text-align: left;
    }}
    table th {{
        background-color: #f1f5f9;
        color: #1e3a8a;
        font-weight: bold;
    }}
    table tr:nth-child(even) {{
        background-color: #f8fafc;
    }}
    code {{
        background-color: #f1f5f9;
        padding: 2px 4px;
        border-radius: 4px;
        font-family: Consolas, monospace;
        font-size: 9.5pt;
        color: #0f172a;
    }}
    pre {{
        background-color: #f8fafc;
        border: 1px solid #e2e8f0;
        padding: 12pt;
        border-radius: 6px;
        overflow-x: auto;
        margin: 15pt 0;
    }}
    pre code {{
        background-color: transparent;
        padding: 0;
        font-size: 9pt;
    }}
    @media print {{
        h1, h2, h3 {{
            page-break-after: avoid;
        }}
        tr, pre {{
            page-break-inside: avoid;
        }}
    }}
</style>
</head>
<body>
    {body_html}
</body>
</html>
"""
    
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
        
    print("[INFO] Đang tạo file PDF báo cáo bằng MS Edge...")
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    cmd = [
        edge_path,
        "--headless",
        "--disable-gpu",
        f"--print-to-pdf={pdf_path}",
        html_path
    ]
    subprocess.run(cmd, check=True)
    print("[SUCCESS] Đã tạo xong file PDF báo cáo:", pdf_path)
    
    # Clean up temporary HTML
    if os.path.exists(html_path):
        os.remove(html_path)

def convert_presentation_to_pdf():
    md_path = r"d:\Code\HKII-2026\CV-TH\doanbu\23120098_23120156_23120167\Presentation\Slide_thuyet_trinh.md"
    html_path = r"d:\Code\HKII-2026\CV-TH\doanbu\23120098_23120156_23120167\Presentation\Slide_thuyet_trinh.html"
    pdf_path = r"d:\Code\HKII-2026\CV-TH\doanbu\23120098_23120156_23120167\Presentation\Slide_thuyet_trinh.pdf"
    
    if not os.path.exists(md_path):
        print("[ERROR] Không tìm thấy file markdown slide!")
        return
        
    with open(md_path, 'r', encoding='utf-8') as f:
        md_text = f.read()
        
    # Split slide sections by "---"
    sections = md_text.split('\n---\n')
    if len(sections) <= 1:
        sections = md_text.split('\n---')
        
    slides_html = ""
    for sec in sections:
        sec = sec.strip()
        if not sec:
            continue
        # Convert each slide markdown to html
        sec_html = markdown.markdown(sec, extensions=['extra', 'tables'])
        slides_html += f'<div class="slide">\n{sec_html}\n</div>\n'
        
    # Beautiful CSS template for A4 Landscape Slides
    html_content = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
    @page {{
        size: A4 landscape;
        margin: 0;
    }}
    body {{
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        color: #1e293b;
        margin: 0;
        padding: 0;
        background-color: #f8fafc;
        -webkit-print-color-adjust: exact;
    }}
    .slide {{
        width: 297mm;
        height: 210mm;
        box-sizing: border-box;
        padding: 25mm 30mm;
        page-break-after: always;
        break-after: page;
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        position: relative;
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
    }}
    .slide::after {{
        content: "Topic 2.5 - Sports Ball Tracker | Nhóm 23120098_23120156_23120167";
        position: absolute;
        bottom: 12mm;
        right: 30mm;
        font-size: 10pt;
        color: #64748b;
    }}
    h1 {{
        font-size: 26pt;
        color: #1e3a8a;
        margin-top: 0;
        margin-bottom: 20pt;
        border-bottom: 4px solid #3b82f6;
        padding-bottom: 10pt;
    }}
    h2 {{
        font-size: 22pt;
        color: #1e3a8a;
        margin-top: 0;
        margin-bottom: 15pt;
        border-bottom: 3px solid #3b82f6;
        padding-bottom: 8pt;
    }}
    h3 {{
        font-size: 16pt;
        color: #0f172a;
        margin-top: 10pt;
    }}
    p {{
        font-size: 14pt;
        line-height: 1.6;
        margin-bottom: 12pt;
    }}
    ul, ol {{
        font-size: 14pt;
        line-height: 1.6;
        margin-bottom: 15pt;
        padding-left: 25pt;
    }}
    li {{
        margin-bottom: 8pt;
    }}
    strong {{
        color: #0f172a;
    }}
    table {{
        width: 100%;
        border-collapse: collapse;
        margin-top: 15pt;
        font-size: 11pt;
    }}
    table th, table td {{
        border: 1px solid #cbd5e1;
        padding: 8pt 12pt;
        text-align: left;
    }}
    table th {{
        background-color: #3b82f6;
        color: white;
        font-weight: bold;
    }}
    table tr:nth-child(even) {{
        background-color: #f8fafc;
    }}
    code {{
        background-color: #e2e8f0;
        padding: 2px 6px;
        border-radius: 4px;
        font-family: Consolas, monospace;
        font-size: 12pt;
        color: #0f172a;
    }}
    pre {{
        background-color: #1e293b;
        color: #f8fafc;
        padding: 12pt 15pt;
        border-radius: 6px;
        font-size: 11pt;
        overflow: auto;
        margin-top: 10pt;
    }}
    pre code {{
        background-color: transparent;
        color: inherit;
        font-size: 10.5pt;
        padding: 0;
    }}
</style>
</head>
<body>
    {slides_html}
</body>
</html>
"""
    
    with open(html_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
        
    print("[INFO] Đang tạo file PDF slide thuyết trình bằng MS Edge...")
    edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    cmd = [
        edge_path,
        "--headless",
        "--disable-gpu",
        f"--print-to-pdf={pdf_path}",
        html_path
    ]
    subprocess.run(cmd, check=True)
    print("[SUCCESS] Đã tạo xong file PDF slide thuyết trình:", pdf_path)
    
    # Clean up temporary HTML
    if os.path.exists(html_path):
        os.remove(html_path)

if __name__ == "__main__":
    convert_report_to_pdf()
    convert_presentation_to_pdf()
