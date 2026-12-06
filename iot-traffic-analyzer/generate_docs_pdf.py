# -*- coding: utf-8 -*-
"""
Generate a comprehensive documentation PDF for the
AI-Powered IoT Traffic Analysis Platform.
Covers architecture, workflow, each step, data flow, and module details.
"""

import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm, inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether, ListFlowable, ListItem
)
from reportlab.platypus.flowables import HRFlowable

# ── Colour palette ────────────────────────────────────────────────────────────
NAVY       = colors.HexColor('#1a2332')
NAVY_MID   = colors.HexColor('#1e2d42')
BLUE       = colors.HexColor('#0d6efd')
TEAL       = colors.HexColor('#00d4aa')
ORANGE     = colors.HexColor('#fd7e14')
RED        = colors.HexColor('#dc3545')
GREEN      = colors.HexColor('#28a745')
YELLOW     = colors.HexColor('#ffc107')
PURPLE     = colors.HexColor('#6f42c1')
WHITE      = colors.white
LIGHT_GRAY = colors.HexColor('#f8f9fa')
MID_GRAY   = colors.HexColor('#6c757d')
DARK_TEXT  = colors.HexColor('#212529')
BORDER_COL = colors.HexColor('#dee2e6')

PAGE_W, PAGE_H = A4

# ── Style builder ─────────────────────────────────────────────────────────────

def build_styles():
    base = getSampleStyleSheet()
    s = {}

    s['cover_title'] = ParagraphStyle('cover_title',
        fontSize=30, textColor=WHITE, fontName='Helvetica-Bold',
        alignment=TA_CENTER, leading=36, spaceAfter=8)

    s['cover_sub'] = ParagraphStyle('cover_sub',
        fontSize=14, textColor=TEAL, fontName='Helvetica',
        alignment=TA_CENTER, leading=18, spaceAfter=6)

    s['cover_meta'] = ParagraphStyle('cover_meta',
        fontSize=10, textColor=colors.HexColor('#8b949e'),
        fontName='Helvetica', alignment=TA_CENTER, leading=14)

    s['h1'] = ParagraphStyle('h1',
        fontSize=18, textColor=NAVY, fontName='Helvetica-Bold',
        spaceBefore=18, spaceAfter=8, leading=22,
        borderPad=0)

    s['h2'] = ParagraphStyle('h2',
        fontSize=13, textColor=BLUE, fontName='Helvetica-Bold',
        spaceBefore=12, spaceAfter=6, leading=16)

    s['h3'] = ParagraphStyle('h3',
        fontSize=11, textColor=NAVY, fontName='Helvetica-Bold',
        spaceBefore=8, spaceAfter=4, leading=14)

    s['body'] = ParagraphStyle('body',
        fontSize=9.5, textColor=DARK_TEXT, fontName='Helvetica',
        leading=14, spaceAfter=4, alignment=TA_JUSTIFY)

    s['body_bold'] = ParagraphStyle('body_bold',
        fontSize=9.5, textColor=DARK_TEXT, fontName='Helvetica-Bold',
        leading=14, spaceAfter=4)

    s['bullet'] = ParagraphStyle('bullet',
        fontSize=9.5, textColor=DARK_TEXT, fontName='Helvetica',
        leading=14, spaceAfter=3, leftIndent=16,
        bulletIndent=6, bulletFontName='Helvetica')

    s['code'] = ParagraphStyle('code',
        fontSize=8.5, textColor=colors.HexColor('#0d6efd'),
        fontName='Courier', leading=13, spaceAfter=2,
        backColor=colors.HexColor('#f1f3f5'),
        leftIndent=8, rightIndent=8, borderPad=4)

    s['caption'] = ParagraphStyle('caption',
        fontSize=8, textColor=MID_GRAY, fontName='Helvetica',
        alignment=TA_CENTER, spaceAfter=6)

    s['step_label'] = ParagraphStyle('step_label',
        fontSize=10, textColor=WHITE, fontName='Helvetica-Bold',
        alignment=TA_CENTER, leading=13)

    s['toc_entry'] = ParagraphStyle('toc_entry',
        fontSize=10, textColor=DARK_TEXT, fontName='Helvetica',
        leading=18, leftIndent=0)

    s['toc_sub'] = ParagraphStyle('toc_sub',
        fontSize=9, textColor=MID_GRAY, fontName='Helvetica',
        leading=16, leftIndent=16)

    s['table_header'] = ParagraphStyle('table_header',
        fontSize=9, textColor=WHITE, fontName='Helvetica-Bold',
        alignment=TA_CENTER, leading=12)

    s['table_body'] = ParagraphStyle('table_body',
        fontSize=8.5, textColor=DARK_TEXT, fontName='Helvetica',
        leading=12, alignment=TA_LEFT)

    s['flow_box'] = ParagraphStyle('flow_box',
        fontSize=9, textColor=DARK_TEXT, fontName='Helvetica',
        alignment=TA_CENTER, leading=13,
        backColor=LIGHT_GRAY, borderPad=6)

    s['highlight'] = ParagraphStyle('highlight',
        fontSize=9.5, textColor=DARK_TEXT, fontName='Helvetica',
        leading=14, backColor=colors.HexColor('#e8f4f8'),
        leftIndent=12, rightIndent=12, borderPad=8,
        spaceAfter=6)

    return s

# ── Helper: coloured section divider ─────────────────────────────────────────

def section_divider(color=TEAL, width='100%', thickness=2):
    return HRFlowable(width=width, thickness=thickness,
                      color=color, spaceAfter=6, spaceBefore=2)

def step_badge_table(number, title, color, description, s):
    """Creates a coloured step header banner."""
    badge_data = [[
        Paragraph(str(number), ParagraphStyle('sn',
            fontSize=22, textColor=WHITE, fontName='Helvetica-Bold',
            alignment=TA_CENTER, leading=26)),
        [Paragraph(title, ParagraphStyle('st',
             fontSize=14, textColor=WHITE, fontName='Helvetica-Bold',
             leading=17)),
         Paragraph(description, ParagraphStyle('sd',
             fontSize=9, textColor=colors.HexColor('#cce5ff'),
             fontName='Helvetica', leading=12))]
    ]]
    t = Table(badge_data, colWidths=[1.2*cm, 14.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND',   (0,0), (-1,-1), color),
        ('VALIGN',       (0,0), (-1,-1), 'MIDDLE'),
        ('PADDING',      (0,0), (-1,-1), 10),
        ('ROUNDEDCORNERS', [6]),
    ]))
    return t

def info_table(rows, s, col_widths=None):
    """Key-value info table."""
    if col_widths is None:
        col_widths = [5*cm, 11*cm]
    data = []
    for key, val in rows:
        data.append([
            Paragraph(key, ParagraphStyle('k', fontSize=8.5,
                fontName='Helvetica-Bold', textColor=MID_GRAY, leading=12)),
            Paragraph(val, ParagraphStyle('v', fontSize=8.5,
                fontName='Helvetica', textColor=DARK_TEXT, leading=12))
        ])
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',           (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',        (0,0), (-1,-1), 6),
        ('VALIGN',         (0,0), (-1,-1), 'TOP'),
    ]))
    return t

def flow_arrow_table(steps, s):
    """Horizontal flow diagram with arrows."""
    cells = []
    for i, (label, color) in enumerate(steps):
        cells.append(Paragraph(label, ParagraphStyle('fl',
            fontSize=8, textColor=WHITE, fontName='Helvetica-Bold',
            alignment=TA_CENTER, leading=11,
            backColor=color, borderPad=5)))
        if i < len(steps) - 1:
            cells.append(Paragraph('  →  ', ParagraphStyle('ar',
                fontSize=12, textColor=NAVY, fontName='Helvetica-Bold',
                alignment=TA_CENTER)))

    col_w = []
    for i in range(len(steps)):
        col_w.append(2.5*cm)
        if i < len(steps) - 1:
            col_w.append(0.6*cm)

    t = Table([cells], colWidths=col_w)
    t.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('PADDING', (0,0), (-1,-1), 2),
    ]))
    return t

# ── Page templates ────────────────────────────────────────────────────────────

def on_page(canvas, doc):
    """Footer on every page except cover."""
    if doc.page == 1:
        return
    canvas.saveState()
    canvas.setFont('Helvetica', 8)
    canvas.setFillColor(MID_GRAY)
    canvas.drawString(2*cm, 1.2*cm,
        'AI-Powered IoT Traffic Analysis Platform — Documentation')
    canvas.drawRightString(PAGE_W - 2*cm, 1.2*cm, f'Page {doc.page}')
    canvas.setStrokeColor(BORDER_COL)
    canvas.setLineWidth(0.5)
    canvas.line(2*cm, 1.5*cm, PAGE_W - 2*cm, 1.5*cm)
    canvas.restoreState()

# ── Document builder ──────────────────────────────────────────────────────────

def build_pdf(output_path: str):
    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm, bottomMargin=2.2*cm,
        title='AI-Powered IoT Traffic Analysis Platform — Documentation',
        author='Kiro AI',
    )

    s = build_styles()
    story = []
    now = datetime.now().strftime('%B %d, %Y')

    # ══════════════════════════════════════════════════════════════════════════
    # COVER PAGE
    # ══════════════════════════════════════════════════════════════════════════
    cover_data = [[
        Paragraph('AI-Powered IoT Traffic', s['cover_title']),
    ]]
    cover_t = Table([[
        Paragraph('AI-Powered IoT Traffic\nAnalysis Platform', s['cover_title']),
    ]], colWidths=[16*cm])
    cover_t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), NAVY),
        ('PADDING',    (0,0), (-1,-1), 30),
        ('ROUNDEDCORNERS', [8]),
    ]))

    story.append(Spacer(1, 2*cm))
    story.append(cover_t)
    story.append(Spacer(1, 0.5*cm))

    story.append(Paragraph(
        'Complete Process Documentation & Workflow Guide',
        s['cover_sub']))
    story.append(Paragraph(
        'With Explainable AI & MITRE ATT&CK Threat Intelligence',
        ParagraphStyle('cs2', fontSize=11, textColor=MID_GRAY,
            fontName='Helvetica', alignment=TA_CENTER)))
    story.append(Spacer(1, 1*cm))
    story.append(section_divider(TEAL))
    story.append(Spacer(1, 0.4*cm))

    meta_data = [
        ['Platform',    'AI-Powered IoT Traffic Analysis Platform'],
        ['Version',     '2.0 — Flask + Jinja2 + Matplotlib'],
        ['Tech Stack',  'Python · Flask · Scikit-learn · XGBoost · SHAP · LIME · ReportLab'],
        ['Generated',   now],
        ['Purpose',     'Research, Academic & Security Operations'],
        ['Compliance',  'MITRE ATT&CK Framework v14'],
    ]
    t = Table(meta_data, colWidths=[4*cm, 12*cm])
    t.setStyle(TableStyle([
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',    (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING', (0,0), (-1,-1), 7),
        ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,-1), 9),
        ('TEXTCOLOR', (0,0), (0,-1), MID_GRAY),
    ]))
    story.append(t)
    story.append(Spacer(1, 1*cm))

    # Step badges on cover
    badge_row = [
        ('1\nUpload',       GREEN),
        ('2\nPreprocess',   RED),
        ('3\nFeatures',     BLUE),
        ('4\nMITRE',        NAVY),
        ('5\nML Train',     TEAL),
        ('6\nExplain',      ORANGE),
        ('7\nLogs',         RED),
        ('8\nAlerts',       BLUE),
        ('9\nDashboard',    GREEN),
        ('10\nReport',      BLUE),
    ]
    badge_cells = []
    for label, color in badge_row:
        badge_cells.append(
            Paragraph(label, ParagraphStyle('bc',
                fontSize=8, textColor=WHITE, fontName='Helvetica-Bold',
                alignment=TA_CENTER, leading=10,
                backColor=color, borderPad=6))
        )
    bt = Table([badge_cells], colWidths=[1.6*cm]*10)
    bt.setStyle(TableStyle([
        ('PADDING', (0,0), (-1,-1), 4),
        ('VALIGN',  (0,0), (-1,-1), 'MIDDLE'),
    ]))
    story.append(bt)
    story.append(Spacer(1, 0.8*cm))
    story.append(Paragraph(
        'Classification: Internal Use Only  •  For Research & Academic Purposes',
        s['cover_meta']))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # TABLE OF CONTENTS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph('Table of Contents', s['h1']))
    story.append(section_divider())

    toc_items = [
        ('1.', 'Platform Overview',                    '3'),
        ('2.', 'System Architecture',                  '4'),
        ('3.', 'Technology Stack',                     '5'),
        ('4.', 'Data Flow Diagram',                    '6'),
        ('5.', '10-Step Pipeline — Detailed Workflow', '7'),
        ('',   'Step 1: Upload Dataset',               '7'),
        ('',   'Step 2: Data Preprocessing',           '8'),
        ('',   'Step 3: Feature Engineering',          '9'),
        ('',   'Step 4: Threat Intelligence (MITRE ATT&CK)', '10'),
        ('',   'Step 5: AI Threat Detection (ML Training)',  '11'),
        ('',   'Step 6: Explainability (SHAP & LIME)', '13'),
        ('',   'Step 7: Log Analysis',                 '14'),
        ('',   'Step 8: Alerts & Notifications',       '15'),
        ('',   'Step 9: Admin Dashboard',              '16'),
        ('',   'Step 10: PDF Report Generation',       '17'),
        ('6.', 'MITRE ATT&CK Mappings',                '18'),
        ('7.', 'ML Model Comparison',                  '19'),
        ('8.', 'Data Storage Architecture',            '20'),
        ('9.', 'Configuration & Setup',                '21'),
        ('10.','Security Recommendations',             '22'),
    ]

    toc_data = []
    for num, title, page in toc_items:
        if num:
            style = s['toc_entry']
            text = f'<b>{num}</b>  {title}'
        else:
            style = s['toc_sub']
            text = f'     •  {title}'
        dots = '.' * max(1, 60 - len(title) - len(num))
        toc_data.append([
            Paragraph(text, style),
            Paragraph(f'<font color="#6c757d">{dots}</font>', ParagraphStyle('td',
                fontSize=9, textColor=BORDER_COL, fontName='Helvetica',
                leading=16)),
            Paragraph(f'<b>{page}</b>', ParagraphStyle('tp',
                fontSize=9, fontName='Helvetica-Bold',
                textColor=BLUE, leading=16, alignment=TA_RIGHT))
        ])

    toc_t = Table(toc_data, colWidths=[10.5*cm, 3*cm, 1.5*cm])
    toc_t.setStyle(TableStyle([
        ('PADDING', (0,0), (-1,-1), 3),
        ('VALIGN',  (0,0), (-1,-1), 'BOTTOM'),
    ]))
    story.append(toc_t)
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 1 — PLATFORM OVERVIEW
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph('1. Platform Overview', s['h1']))
    story.append(section_divider())

    story.append(Paragraph(
        'The AI-Powered IoT Traffic Analysis Platform is a full-stack security analysis '
        'system that uses machine learning to detect threats in IoT network traffic, maps '
        'them to the MITRE ATT\u0026CK framework, provides explainable AI insights using '
        'SHAP and LIME, and generates comprehensive PDF security reports.',
        s['body']))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Core Capabilities', s['h2']))
    caps = [
        ('Threat Detection',       'Four ML classifiers trained simultaneously: Random Forest, XGBoost, Neural Net (LSTM-like), Neural Net (Transformer-like). Best model selected automatically by F1 score.'),
        ('MITRE ATT\u0026CK',      'Automatic mapping of 12+ attack types to MITRE ATT\u0026CK techniques (T1498, T1046, T1110, T1190, etc.) with tactic, severity, description, and mitigation.'),
        ('Explainable AI',         'SHAP (SHapley Additive exPlanations) for global feature importance. LIME (Local Interpretable Model-agnostic Explanations) for per-prediction reasoning.'),
        ('Zero JavaScript',        'All charts generated server-side with matplotlib as PNG images. All interactions via HTML form POSTs. Pure Flask + Jinja2 frontend.'),
        ('PDF Reports',            'Professional PDF generated with ReportLab containing executive summary, ML comparison tables, MITRE mapping, attack logs, and security recommendations.'),
        ('Multi-file Support',     'Combines multiple attack-specific CSVs into one dataset, deriving labels automatically from filenames (e.g. DDoS-HTTP_Flood.pcap.csv → label DDoS HTTP Flood).'),
    ]

    cap_data = [[
        Paragraph(k, ParagraphStyle('ck', fontSize=9, fontName='Helvetica-Bold',
            textColor=BLUE, leading=12)),
        Paragraph(v, ParagraphStyle('cv', fontSize=9, fontName='Helvetica',
            textColor=DARK_TEXT, leading=12))
    ] for k, v in caps]

    cap_t = Table(cap_data, colWidths=[4.5*cm, 11.5*cm])
    cap_t.setStyle(TableStyle([
        ('ROWBACKGROUNDS', (0,0), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',    (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING', (0,0), (-1,-1), 8),
        ('VALIGN',  (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(cap_t)
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 2 — SYSTEM ARCHITECTURE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph('2. System Architecture', s['h1']))
    story.append(section_divider())

    story.append(Paragraph(
        'The platform follows a three-layer architecture: a data layer (CSV files and '
        'Parquet/Pickle temp storage), a processing layer (Python modules), and a '
        'presentation layer (Flask routes + Jinja2 templates + matplotlib charts).',
        s['body']))
    story.append(Spacer(1, 0.3*cm))

    arch_data = [
        ['Layer', 'Components', 'Technology'],
        ['Presentation', 'HTML templates, inline CSS, matplotlib PNGs', 'Flask, Jinja2, ReportLab'],
        ['Application',  'Route handlers, pipeline orchestration',       'Python 3.13, Flask 3.0'],
        ['Processing',   'Preprocessing, ML, SHAP/LIME, alerts',         'Scikit-learn, XGBoost, SHAP, LIME'],
        ['Storage',      'Parquet data files, Pickle model files',       'Pandas, PyArrow, Pickle'],
        ['Config',       'SMTP, upload paths, secret key',               'config.py'],
    ]

    arch_t = Table(arch_data, colWidths=[3.5*cm, 8*cm, 4.5*cm])
    arch_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), NAVY),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 8),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(arch_t)
    story.append(Spacer(1, 0.5*cm))

    story.append(Paragraph('Project File Structure', s['h2']))
    structure = [
        'iot-traffic-analyzer/',
        '    app.py                    # Flask routes — all 10 pipeline steps',
        '    config.py                 # SMTP, upload paths, secret key',
        '    requirements.txt',
        '    modules/',
        '        preprocessing.py      # Step 2: cleaning & encoding',
        '        feature_engineering.py# Step 3: scaling & derived features',
        '        threat_intelligence.py# Step 4: MITRE ATT&CK mapping',
        '        mitre_data.py         # ATT&CK technique database',
        '        ml_engine.py          # Step 5: train 4 classifiers',
        '        explainability.py     # Step 6: SHAP + LIME',
        '        log_analysis.py       # Step 7: structured threat logs',
        '        alerts.py             # Step 8: email + dashboard alerts',
        '        report_generator.py   # Step 10: ReportLab PDF',
        '        chart_generator.py    # matplotlib charts (no JS)',
        '    templates/                # 11 Jinja2 HTML templates',
        '    static/uploads/           # uploaded CSV files',
        '    temp_data/                # parquet + pkl + npy pipeline data',
        '    sample_data/              # sample_iot_traffic.csv',
    ]
    for line in structure:
        story.append(Paragraph(line, s['code']))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 3 — TECH STACK
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph('3. Technology Stack', s['h1']))
    story.append(section_divider())

    tech_data = [
        ['Library / Tool',  'Version',  'Purpose'],
        ['Flask',           '3.0.3',    'Web framework — routes, sessions, file serving'],
        ['Jinja2',          '3.1.4',    'HTML templating — renders all pages server-side'],
        ['Pandas',          '2.x',      'DataFrame operations, CSV loading, Parquet I/O'],
        ['NumPy',           '2.x',      'Array operations, feature matrix preparation'],
        ['Scikit-learn',    '1.8',      'RandomForest, MLP, LabelEncoder, StandardScaler, metrics'],
        ['XGBoost',         '3.x',      'Gradient boosted trees classifier'],
        ['SHAP',            '0.52',     'SHapley Additive exPlanations — global feature importance'],
        ['LIME',            '0.2.0.1',  'Local Interpretable Model-agnostic Explanations'],
        ['Matplotlib',      '3.10',     'Server-side chart generation (replaces Chart.js)'],
        ['ReportLab',       '4.5',      'PDF generation for security reports'],
        ['PyArrow',         '23.x',     'Parquet file format for efficient data storage'],
        ['Werkzeug',        '3.0.3',    'Secure filename handling, file upload utilities'],
    ]
    tech_t = Table(tech_data, colWidths=[4.5*cm, 2.5*cm, 9*cm])
    tech_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), NAVY),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 7),
    ]))
    story.append(tech_t)
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 4 — DATA FLOW
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph('4. Data Flow Diagram', s['h1']))
    story.append(section_divider())

    story.append(Paragraph(
        'Data moves through the pipeline as files in temp_data/ — never stored in '
        'session cookies (which have a 4 KB browser limit). The session stores only '
        'the list of completed steps.',
        s['body']))
    story.append(Spacer(1, 0.4*cm))

    flow_data = [
        ['Stage',               'Input',              'Process',                        'Output',               'File'],
        ['1. Upload',           'Browser / E:\\CSV',  'pd.read_csv + concat',           'Raw DataFrame',        'raw.parquet'],
        ['2. Preprocess',       'raw.parquet',        'Clean, encode, clip',            'Cleaned DataFrame',    'preprocessed.parquet'],
        ['3. Feature Eng.',     'preprocessed',       'Derive + StandardScaler',        'Feature Matrix',       'features.parquet'],
        ['4. Threat Intel',     'preprocessed',       'MITRE lookup per label',         'Threat Summary',       'threat_summary.pkl'],
        ['5. ML Training',      'features.parquet',   'Train 4 models, evaluate',       'Models + Metrics',     'models.pkl, ml_results.pkl'],
        ['6. Explainability',   'models.pkl, X_test', 'SHAP TreeExplainer + LIME',      'Charts (base64 PNG)',  'explainability.pkl'],
        ['7. Log Analysis',     'preprocessed + preds','Build log entries',             'Log List',             'logs.pkl'],
        ['8. Alerts',           'threat_summary',     'SMTP / dashboard notify',        'Alert History',        'in-memory'],
        ['9. Dashboard',        'All .pkl files',     'matplotlib 6 charts',            'PNG images in HTML',   '(rendered live)'],
        ['10. Report',          'All .pkl files',     'ReportLab PDF build',            'PDF Binary',           'report.pdf'],
    ]

    flow_t = Table(flow_data, colWidths=[2.8*cm, 2.8*cm, 3.5*cm, 3.2*cm, 3.5*cm])
    flow_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), NAVY),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 6),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(flow_t)
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 5 — 10-STEP PIPELINE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph('5. 10-Step Pipeline — Detailed Workflow', s['h1']))
    story.append(section_divider())

    # ── STEP 1
    story.append(step_badge_table(1, 'Upload Dataset',
        GREEN, 'Load IoT network traffic CSV files into the analysis pipeline', s))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('What Happens', s['h3']))
    story.append(Paragraph(
        'The user uploads one or more CSV files through the browser. For attack-specific '
        'datasets that have no Label column (e.g. CIC-IoT2023 files), the application '
        'combines multiple files and derives labels from filenames automatically.',
        s['body']))

    story.append(Paragraph('Label Derivation from Filename', s['h3']))
    label_examples = [
        ['Filename',                        'Derived Label'],
        ['DDoS-HTTP_Flood-.pcap.csv',       'DDoS HTTP Flood'],
        ['SqlInjection.pcap.csv',           'SqlInjection'],
        ['BruteForce-Web.pcap.csv',         'BruteForce Web'],
        ['Benign_Traffic.csv',              'Benign Traffic'],
    ]
    le_t = Table(label_examples, colWidths=[8*cm, 8*cm])
    le_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 9),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 7),
    ]))
    story.append(le_t)
    story.append(Spacer(1, 0.3*cm))
    story.append(info_table([
        ('Route',         'POST /upload  or  POST /combine-uploads'),
        ('Input',         'One or more CSV files via multipart form'),
        ('Output',        'temp_data/raw.parquet'),
        ('Session stores','upload_filename, raw_shape (rows × cols)'),
        ('Max file size', '512 MB per file'),
    ], s))
    story.append(Spacer(1, 0.5*cm))

    # ── STEP 2
    story.append(step_badge_table(2, 'Data Preprocessing',
        RED, 'Clean, normalise and encode raw IoT traffic data', s))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('What Happens', s['h3']))
    story.append(Paragraph(
        'Raw network packet capture data is typically messy: duplicate rows from '
        'retransmissions, infinite values from zero-duration flows, mixed data types, '
        'and string columns that ML cannot process. This step resolves all of these.',
        s['body']))

    steps_data = [
        ['#', 'Step',                  'Action',                                         'Why'],
        ['1', 'Strip whitespace',      'df.columns.str.strip()',                         'Column names often have trailing spaces'],
        ['2', 'Remove duplicates',     'drop_duplicates()',                              'Packet retransmissions create exact duplicates'],
        ['3', 'Handle infinities',     'replace inf/-inf with NaN',                      'Flow Bytes/s = inf when duration = 0'],
        ['4', 'Type conversion',       'pd.to_numeric(errors="ignore")',                 'Some columns are stored as strings'],
        ['5', 'Fill missing (numeric)','fillna(median)',                                  'Preserves distribution without bias'],
        ['6', 'Fill missing (cat.)',   'fillna(mode)',                                   'Most frequent value is safest default'],
        ['7', 'Drop ID columns',       'Drop Flow ID, Source IP, Destination IP',        'No ML value; increases noise'],
        ['8', 'Detect label column',   'Check 10 names; fallback to last column',        'Datasets use inconsistent naming'],
        ['9', 'Encode Label',          'LabelEncoder → Label_Encoded (0,1,2...)',         'ML models require integers'],
        ['10','Clip outliers',         '1st to 99th percentile',                         'Extreme outliers distort model training'],
    ]
    s2_t = Table(steps_data, colWidths=[0.5*cm, 3*cm, 5*cm, 7.5*cm])
    s2_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), RED),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 7.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 5),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(s2_t)
    story.append(Spacer(1, 0.3*cm))
    story.append(info_table([
        ('Route',    'POST /preprocess'),
        ('Input',    'temp_data/raw.parquet'),
        ('Output',   'temp_data/preprocessed.parquet  +  temp_data/preprocessing_stats.pkl'),
    ], s))
    story.append(PageBreak())

    # ── STEP 3
    story.append(step_badge_table(3, 'Feature Engineering',
        BLUE, 'Scale features and derive new traffic-specific attributes', s))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('What Happens', s['h3']))
    story.append(Paragraph(
        'Raw flow statistics have wildly different scales (e.g. Flow Duration in '
        'microseconds vs. packet counts in single digits). StandardScaler brings '
        'everything to mean=0, std=1. Five new features are derived that capture '
        'attack-specific traffic patterns invisible in raw columns.',
        s['body']))

    story.append(Paragraph('Derived Features', s['h3']))
    feat_data = [
        ['Feature',          'Formula',                                   'Attack Pattern Detected'],
        ['traffic_entropy',  '-sum(p * log2(p)) for fwd/bwd lengths',   'DDoS: low entropy (uniform flood packets)'],
        ['packet_ratio',     'Total Fwd Packets / Total Bwd Packets',   'Port scan: many fwd, zero bwd'],
        ['flow_rate',        'Flow Bytes/s  (or total_bytes/duration)',  'DDoS: extremely high rate'],
        ['iat_ratio',        'Fwd IAT Total / Bwd IAT Total',           'C2 comms: unusual timing patterns'],
        ['bytes_per_packet', 'total_bytes / total_packets',             'Protocol anomalies'],
    ]
    feat_t = Table(feat_data, colWidths=[3.5*cm, 5.5*cm, 7*cm])
    feat_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 7),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(feat_t)
    story.append(Spacer(1, 0.3*cm))
    story.append(info_table([
        ('Route',         'POST /engineer-features'),
        ('Scaling',       'StandardScaler: z = (x - mean) / std  applied to all numeric columns'),
        ('Input',         'temp_data/preprocessed.parquet'),
        ('Output',        'temp_data/features.parquet  +  temp_data/feature_info.pkl'),
    ], s))
    story.append(Spacer(1, 0.5*cm))

    # ── STEP 4
    story.append(step_badge_table(4, 'Threat Intelligence — MITRE ATT&CK',
        colors.HexColor('#1a3a6a'),
        'Map detected attack types to the MITRE ATT&CK knowledge base', s))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('What Happens', s['h3']))
    story.append(Paragraph(
        'Each label value is normalised and looked up in the MITRE ATT&CK dictionary. '
        'Every flow is enriched with a Technique ID, Tactic, Severity, Description, '
        'and Mitigation. This runs twice: once on ground-truth labels (Step 4), and '
        'again after ML training using actual model predictions (Step 5).',
        s['body']))
    story.append(Spacer(1, 0.3*cm))
    story.append(info_table([
        ('Route (GET)',   '/threat-intel — view page with chart'),
        ('Route (POST)',  '/threat-intel — run mapping'),
        ('Input',         'temp_data/preprocessed.parquet (Label column)'),
        ('Output',        'temp_data/threat_summary.pkl  +  temp_data/threat.pkl'),
    ], s))
    story.append(PageBreak())

    # ── STEP 5
    story.append(step_badge_table(5, 'AI Threat Detection — ML Training',
        TEAL, 'Train four classifiers, compare performance, select the best model', s))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('What Happens', s['h3']))
    story.append(Paragraph(
        'All four models are trained on an 80/20 stratified train/test split. '
        'After training, each model is evaluated on the held-out 20% test set. '
        'The best model by F1 score is then used to predict on the entire dataset '
        'to generate full_predictions and full_probabilities.',
        s['body']))

    story.append(Paragraph('The Four Models', s['h3']))
    model_data = [
        ['Model',                        'Architecture',                    'Strength'],
        ['Random Forest',                '100 trees, max_depth=15, n_jobs=-1', 'Robust, handles imbalanced data, fast'],
        ['XGBoost',                      '100 estimators, lr=0.1, max_depth=6', 'Best on structured tabular data, gradient boosting'],
        ['Neural Net (LSTM-like)',        'MLP: 128→64→32, ReLU, Adam, early_stopping', 'Learns non-linear patterns, deep feature interaction'],
        ['Neural Net (Transformer-like)', 'MLP: 256→128→64→32, Tanh, alpha=0.001', 'Wider network, different activation, regularised'],
    ]
    model_t = Table(model_data, colWidths=[4.5*cm, 5.5*cm, 6*cm])
    model_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), TEAL),
        ('TEXTCOLOR',     (0,0), (-1,0), NAVY),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 7),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(model_t)
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Evaluation Metrics', s['h3']))
    metric_data = [
        ['Metric',    'Formula',                               'What It Measures'],
        ['Accuracy',  '(TP + TN) / Total',                    'Overall correct predictions'],
        ['Precision', 'TP / (TP + FP)',                       'Of predicted attacks, how many are real'],
        ['Recall',    'TP / (TP + FN)',                       'Of real attacks, how many were caught'],
        ['F1 Score',  '2 * (P * R) / (P + R)',               'Harmonic mean — balances precision & recall'],
        ['ROC-AUC',   'Area under ROC curve (OvR weighted)', 'Discriminative power across all thresholds'],
    ]
    metric_t = Table(metric_data, colWidths=[2.5*cm, 5.5*cm, 8*cm])
    metric_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), NAVY),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 7),
    ]))
    story.append(metric_t)
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Special Guards', s['h3']))
    story.append(Paragraph(
        'If the target column has more than 50 unique values (continuous number '
        'used as label), the engine automatically bins it into 5 quantile classes. '
        'If stratified split fails (class has < 2 members), stratify is disabled. '
        'This ensures training always completes regardless of dataset quality.',
        s['body']))

    story.append(Spacer(1, 0.3*cm))
    story.append(info_table([
        ('Route',    'POST /train-models'),
        ('Input',    'temp_data/features.parquet'),
        ('Output',   'temp_data/models.pkl  +  temp_data/ml_results.pkl  +  X_test.npy  +  y_test.npy'),
        ('Also runs','Threat intelligence re-mapped using model predictions'),
    ], s))
    story.append(PageBreak())

    # ── STEP 6
    story.append(step_badge_table(6, 'Model Explainability — SHAP & LIME',
        ORANGE, 'Understand why the model made each prediction', s))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('SHAP — Global Explanations', s['h3']))
    story.append(Paragraph(
        'SHAP (SHapley Additive exPlanations) computes the contribution of each '
        'feature to every prediction using game theory. For tree models (RF, XGBoost), '
        'TreeExplainer is used (fast, exact). For neural networks, KernelExplainer '
        'is used as fallback (slower, approximate). The output is a ranked list of '
        'features by mean absolute SHAP value, visualised as a horizontal bar chart.',
        s['body']))

    story.append(Paragraph('LIME — Local Explanations', s['h3']))
    story.append(Paragraph(
        'LIME (Local Interpretable Model-agnostic Explanations) explains individual '
        'predictions by perturbing the input and fitting a simple linear model locally. '
        'For each sample, it answers: "Which features pushed this flow toward DDoS '
        'classification?" Green bars indicate features supporting the prediction; '
        'red bars indicate features opposing it.',
        s['body']))

    story.append(Spacer(1, 0.3*cm))
    story.append(info_table([
        ('Route',           'POST /explain'),
        ('Input',           'temp_data/models.pkl  +  temp_data/X_test.npy  +  ml_results.pkl'),
        ('SHAP explainer',  'TreeExplainer (RF/XGB)  |  KernelExplainer (Neural Nets)'),
        ('LIME samples',    '5 individual predictions explained'),
        ('Output',          'temp_data/explainability.pkl  (includes base64 PNG plots)'),
    ], s))
    story.append(Spacer(1, 0.5*cm))

    # ── STEP 7
    story.append(step_badge_table(7, 'Log Analysis & Threat Explanation',
        RED, 'Generate structured security logs for every analysed flow', s))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('What Happens', s['h3']))
    story.append(Paragraph(
        'Each flow prediction is converted into a human-readable log entry that a '
        'security analyst can review. The log includes: timestamp, flow ID, source/dest '
        'IP, protocol, ML prediction, confidence score, MITRE technique ID, severity '
        'level, and a natural-language threat interpretation.',
        s['body']))

    story.append(Paragraph('Sample Log Entry', s['h3']))
    log_fields = [
        ['Field',              'Example Value',              'Source'],
        ['flow_id',            'FLOW-00142',                 'Auto-generated sequential ID'],
        ['timestamp',          '2026-10-05 14:23:11',        'Derived from analysis time'],
        ['src_ip',             '192.168.1.15',               'From preprocessed DataFrame'],
        ['dst_port',           '80',                         'From preprocessed DataFrame'],
        ['protocol',           'TCP',                        'Decoded from Protocol column'],
        ['prediction',         'DDoS HTTP Flood',            'ML model output'],
        ['confidence',         '97.3%',                      'max(predict_proba) * 100'],
        ['technique_id',       'T1498',                      'MITRE ATT&CK lookup'],
        ['severity',           'Critical',                   'MITRE ATT&CK severity'],
        ['interpretation',     '"High-volume DDoS detected..."', 'Template + prediction'],
    ]
    log_t = Table(log_fields, colWidths=[3.5*cm, 5.5*cm, 7*cm])
    log_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), RED),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 6),
    ]))
    story.append(log_t)
    story.append(Spacer(1, 0.3*cm))
    story.append(info_table([
        ('Route',        'GET /logs  (generates on every visit, paginates 50/page)'),
        ('Input',        'preprocessed.parquet  +  ml_results.pkl  +  threat.pkl'),
        ('Output',       'temp_data/logs.pkl  (entries list + summary dict)'),
        ('Pagination',   '50 entries per page, full navigation'),
    ], s))
    story.append(PageBreak())

    # ── STEP 8
    story.append(step_badge_table(8, 'Alerts & Notifications',
        BLUE, 'Send threat detection alerts via email and dashboard', s))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Alert Channels', s['h3']))
    alert_data = [
        ['Channel',          'Status',         'Configuration'],
        ['Dashboard Alert',  'Always active',  'In-memory store; shown as notification badge'],
        ['Email (SMTP)',      'Configurable',   'Set EMAIL_USER + EMAIL_PASS in config.py (Gmail App Password)'],
        ['SMS',              'Placeholder',    'Not implemented; structure ready for Twilio integration'],
    ]
    alert_t = Table(alert_data, colWidths=[3.5*cm, 3*cm, 9.5*cm])
    alert_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 7),
    ]))
    story.append(alert_t)
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Email Alert Content', s['h3']))
    story.append(Paragraph(
        'When an email recipient is configured and threats are detected, the system '
        'sends an HTML-formatted email containing: total flows analysed, malicious '
        'flow count and percentage, attack type breakdown, severity distribution, '
        'and MITRE techniques identified.',
        s['body']))
    story.append(Spacer(1, 0.3*cm))
    story.append(info_table([
        ('Route',        'POST /send-alert  (form: email + type)'),
        ('Alert types',  '"threat" — full analysis alert  |  "test" — connectivity test'),
        ('SMTP config',  'config.py: EMAIL_HOST, EMAIL_PORT, EMAIL_USER, EMAIL_PASS'),
        ('Output',       'In-memory _alert_history list (resets on server restart)'),
    ], s))
    story.append(Spacer(1, 0.5*cm))

    # ── STEP 9
    story.append(step_badge_table(9, 'Admin Dashboard',
        GREEN, 'Visual analytics and real-time monitoring overview', s))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Dashboard Charts', s['h3']))
    chart_data = [
        ['Chart',                   'Type',       'Data Source',                    'Module'],
        ['Model Performance Radar', 'Polar/Radar','ml_results accuracy/F1/ROC',     'chart_generator.radar_chart'],
        ['Attack Distribution',     'Doughnut',   'pred_distribution counts',       'chart_generator.pred_distribution_chart'],
        ['Attack Traffic Trend',    'Line',       'Simulated 12-point time series', 'chart_generator.attack_trend_chart'],
        ['Protocol Distribution',   'Pie',        'Estimated TCP/UDP/ICMP split',   'chart_generator.protocol_chart'],
        ['MITRE Tactic Coverage',   'Horiz. Bar', 'tactic_counts from threat_summary', 'chart_generator.mitre_coverage_chart'],
        ['Severity Distribution',   'Bar',        'severity_counts from threat_summary', 'chart_generator.severity_chart'],
    ]
    chart_t = Table(chart_data, colWidths=[4*cm, 2.5*cm, 4.5*cm, 5*cm])
    chart_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), GREEN),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 6),
    ]))
    story.append(chart_t)
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        'All charts are generated server-side by Python matplotlib and embedded '
        'as base64-encoded PNG images directly in the Jinja2 template. No '
        'JavaScript charting library is used.',
        s['body']))
    story.append(Spacer(1, 0.3*cm))
    story.append(info_table([
        ('Route',   'GET /dashboard'),
        ('Input',   'ml_results.pkl  +  threat_summary.pkl  (loaded from files, not session)'),
        ('Output',  'Rendered HTML with 6 embedded PNG charts'),
    ], s))
    story.append(PageBreak())

    # ── STEP 10
    story.append(step_badge_table(10, 'PDF Report Generation',
        BLUE, 'Generate a comprehensive downloadable security report', s))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Report Sections', s['h3']))
    report_data = [
        ['Section',                    'Content'],
        ['Cover Page',                 'Title, subtitle, generated date, classification label'],
        ['Executive Summary',          'Key metrics table: flows, attacks, benign %, MITRE count, best model'],
        ['1. Data Preprocessing',      'Steps applied, rows cleaned, label classes detected'],
        ['2. Feature Engineering',     'Derived features list with formulas, scaling method used'],
        ['3. ML Model Comparison',     'Accuracy, Precision, Recall, F1, ROC-AUC for all 4 models'],
        ['4. MITRE ATT&CK Mapping',    'Full technique table: Label → ID → Technique → Tactic → Severity → Count'],
        ['5. Attack Log Summary',      'Top 100 attack log entries with flow ID, timestamp, prediction, confidence'],
        ['6. Alert History',           'All alerts sent during the session'],
        ['7. Recommendations',         'Context-aware security advice based on detected attack types'],
    ]
    rep_t = Table(report_data, colWidths=[5.5*cm, 10.5*cm])
    rep_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), BLUE),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 7),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(rep_t)
    story.append(Spacer(1, 0.3*cm))
    story.append(info_table([
        ('Generate route',  'POST /generate-report'),
        ('Download route',  'GET /download-report'),
        ('Library',         'ReportLab 4.5 — SimpleDocTemplate with A4 page size'),
        ('Output',          'temp_data/report.pdf  (served via Flask send_file)'),
        ('Filename',        'iot_security_report_YYYYMMDD_HHMMSS.pdf'),
    ], s))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 6 — MITRE ATT&CK MAPPINGS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph('6. MITRE ATT\u0026CK Mappings', s['h1']))
    story.append(section_divider())

    story.append(Paragraph(
        'The platform maps 12 attack categories to MITRE ATT\u0026CK techniques. '
        'Mappings are defined in modules/mitre_data.py and cover 6 of the 14 '
        'MITRE tactics.',
        s['body']))
    story.append(Spacer(1, 0.3*cm))

    mitre_data_rows = [
        ['Attack Label',   'Technique ID',  'Technique Name',                    'Tactic',             'Severity'],
        ['DDoS',           'T1498',         'Network Denial of Service',          'Impact',             'Critical'],
        ['PortScan',       'T1046',         'Network Service Discovery',          'Discovery',          'Medium'],
        ['Bot / Botnet',   'T1583',         'Acquire Infrastructure',             'Resource Dev.',      'High'],
        ['BruteForce',     'T1110',         'Brute Force',                        'Credential Access',  'High'],
        ['Infiltration',   'T1071',         'Application Layer Protocol',         'Command & Control',  'Critical'],
        ['Web Attack',     'T1190',         'Exploit Public-Facing Application',  'Initial Access',     'High'],
        ['DoS',            'T1499',         'Endpoint Denial of Service',         'Impact',             'High'],
        ['Heartbleed',     'T1212',         'Exploit. for Credential Access',     'Credential Access',  'Critical'],
        ['FTP-Patator',    'T1110.001',     'Brute Force: Password Guessing',     'Credential Access',  'High'],
        ['SSH-Patator',    'T1110.001',     'Brute Force: Password Guessing',     'Credential Access',  'High'],
        ['Unknown',        'T1040',         'Network Sniffing',                   'Discovery',          'Medium'],
        ['BENIGN',         'N/A',           'Normal Traffic',                     'N/A',                'Info'],
    ]
    sev_colors = {
        'Critical': colors.HexColor('#f8d7da'),
        'High':     colors.HexColor('#fff3cd'),
        'Medium':   colors.HexColor('#d1ecf1'),
        'Info':     colors.HexColor('#d4edda'),
    }
    mitre_t = Table(mitre_data_rows, colWidths=[3*cm, 2.5*cm, 4.5*cm, 3.5*cm, 2.5*cm])
    style_cmds = [
        ('BACKGROUND',    (0,0), (-1,0), NAVY),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8.5),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 6),
        ('VALIGN',        (0,0), (-1,-1), 'MIDDLE'),
    ]
    for i, row in enumerate(mitre_data_rows[1:], 1):
        sev = row[4]
        col = sev_colors.get(sev, LIGHT_GRAY)
        style_cmds.append(('BACKGROUND', (4, i), (4, i), col))
        if i % 2 == 0:
            style_cmds.append(('BACKGROUND', (0,i), (3,i), LIGHT_GRAY))
    mitre_t.setStyle(TableStyle(style_cmds))
    story.append(mitre_t)
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 7 — ML MODEL COMPARISON
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph('7. ML Model Comparison', s['h1']))
    story.append(section_divider())

    story.append(Paragraph('Model Configurations', s['h2']))
    ml_conf = [
        ['Model',                        'Parameters',                              'Selection Criterion'],
        ['Random Forest',                'n_estimators=100, max_depth=15\nn_jobs=-1 (parallel)', 'Best for balanced datasets'],
        ['XGBoost',                      'n_estimators=100, max_depth=6\nlearning_rate=0.1, eval_metric="mlogloss"', 'Best for imbalanced classes'],
        ['Neural Net (LSTM-like)',        'hidden_layers=(128,64,32)\nactivation=relu, early_stopping=True', 'Deep non-linear patterns'],
        ['Neural Net (Transformer-like)', 'hidden_layers=(256,128,64,32)\nactivation=tanh, alpha=0.001', 'Wide regularised network'],
    ]
    ml_t = Table(ml_conf, colWidths=[4.5*cm, 6.5*cm, 5*cm])
    ml_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), TEAL),
        ('TEXTCOLOR',     (0,0), (-1,0), NAVY),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 7),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(ml_t)
    story.append(Spacer(1, 0.4*cm))

    story.append(Paragraph('Model Selection Logic', s['h2']))
    story.append(Paragraph(
        'The best model is selected by highest weighted F1 score on the test set. '
        'F1 is preferred over accuracy because IoT datasets are typically imbalanced '
        '(far more benign than attack traffic). F1 balances Precision and Recall, '
        'penalising both false positives (alert fatigue) and false negatives (missed attacks).',
        s['body']))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Robustness Guards', s['h2']))
    guards = [
        ('Continuous target',    'If n_classes > 50 (numeric column used as label), auto-bins into 5 quantile classes'),
        ('Rare classes',         'If stratified split fails (class < 2 members), stratify=None is used as fallback'),
        ('Deprecated params',    'XGBoost use_label_encoder removed (deprecated since XGBoost 1.6)'),
        ('Numeric detection',    'Uses pd.api.types.is_numeric_dtype() instead of hardcoded dtype list'),
    ]
    for key, val in guards:
        story.append(Paragraph(
            f'<b>{key}:</b> {val}', s['body']))
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 8 — DATA STORAGE
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph('8. Data Storage Architecture', s['h1']))
    story.append(section_divider())

    story.append(Paragraph(
        'All pipeline data is stored as files in temp_data/. Flask session cookies '
        'are limited to 4 KB by browsers. With 28,000+ rows of data, ML results, '
        'SHAP plots (base64 PNG = several MB), storing anything significant in '
        'session cookies causes silent data loss. The session stores only the '
        'completed_steps list.',
        s['body']))
    story.append(Spacer(1, 0.3*cm))

    storage_data = [
        ['File',                     'Format',   'Size (typical)',  'Content'],
        ['raw.parquet',              'Parquet',  '5–50 MB',        'Original uploaded DataFrame'],
        ['preprocessed.parquet',     'Parquet',  '5–50 MB',        'Cleaned DataFrame with Label_Encoded'],
        ['features.parquet',         'Parquet',  '5–55 MB',        'Scaled feature matrix'],
        ['preprocessing_stats.pkl',  'Pickle',   '< 100 KB',       'Step stats, label classes, column info'],
        ['feature_info.pkl',         'Pickle',   '< 100 KB',       'Derived feature metadata, correlation data'],
        ['models.pkl',               'Pickle',   '50–500 MB',      'All 4 trained model objects'],
        ['ml_results.pkl',           'Pickle',   '1–10 MB',        'Metrics, predictions, label names'],
        ['X_test.npy',               'NumPy',    '1–20 MB',        'Test feature matrix for explainability'],
        ['y_test.npy',               'NumPy',    '< 1 MB',         'Test labels'],
        ['threat_summary.pkl',       'Pickle',   '< 500 KB',       'MITRE mapping summary, technique table'],
        ['threat.pkl',               'Pickle',   '1–5 MB',         'Per-flow MITRE enriched records (first 500)'],
        ['explainability.pkl',       'Pickle',   '2–10 MB',        'SHAP/LIME results + base64 PNG charts'],
        ['logs.pkl',                 'Pickle',   '5–50 MB',        'Full log entry list + summary'],
        ['report.pdf',               'PDF',      '100–500 KB',     'Generated security report'],
    ]
    stor_t = Table(storage_data, colWidths=[4.5*cm, 2*cm, 2.5*cm, 7*cm])
    stor_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), NAVY),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 6),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(stor_t)
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 9 — CONFIGURATION & SETUP
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph('9. Configuration & Setup', s['h1']))
    story.append(section_divider())

    story.append(Paragraph('Installation', s['h2']))
    install_steps = [
        'cd iot-traffic-analyzer',
        'python -m venv venv',
        'venv\\Scripts\\activate         # Windows',
        '# source venv/bin/activate    # Linux/Mac',
        'pip install -r requirements.txt',
        'python app.py',
        '# Open http://127.0.0.1:5000',
    ]
    for step in install_steps:
        story.append(Paragraph(step, s['code']))
    story.append(Spacer(1, 0.4*cm))

    story.append(Paragraph('config.py Settings', s['h2']))
    config_data = [
        ['Setting',              'Default',                    'Description'],
        ['SECRET_KEY',           '"iot-traffic-..."',          'Flask session signing key — change for production'],
        ['UPLOAD_FOLDER',        '"static/uploads"',           'Where browser-uploaded CSVs are saved'],
        ['MAX_CONTENT_LENGTH',   '512 MB',                     'Maximum file upload size'],
        ['TEMP_FOLDER',          '"temp_data"',                'Pipeline intermediate files directory'],
        ['EXTERNAL_CSV_FOLDER',  'r"E:\\CSV"',                 'Direct-load folder (no upload needed)'],
        ['EMAIL_HOST',           '"smtp.gmail.com"',           'SMTP server for alerts'],
        ['EMAIL_PORT',           '587',                        'SMTP port (TLS)'],
        ['EMAIL_USER',           '""',                         'Gmail address for sending alerts'],
        ['EMAIL_PASS',           '""',                         'Gmail App Password (not account password)'],
        ['DEBUG',                'True',                       'Set to False for production'],
    ]
    conf_t = Table(config_data, colWidths=[4*cm, 3.5*cm, 8.5*cm])
    conf_t.setStyle(TableStyle([
        ('BACKGROUND',    (0,0), (-1,0), NAVY),
        ('TEXTCOLOR',     (0,0), (-1,0), WHITE),
        ('FONTNAME',      (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',      (0,0), (-1,-1), 8.5),
        ('ROWBACKGROUNDS',(0,1), (-1,-1), [LIGHT_GRAY, WHITE]),
        ('GRID',          (0,0), (-1,-1), 0.4, BORDER_COL),
        ('PADDING',       (0,0), (-1,-1), 6),
        ('VALIGN',        (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(conf_t)
    story.append(PageBreak())

    # ══════════════════════════════════════════════════════════════════════════
    # SECTION 10 — SECURITY RECOMMENDATIONS
    # ══════════════════════════════════════════════════════════════════════════
    story.append(Paragraph('10. Security Recommendations', s['h1']))
    story.append(section_divider())

    story.append(Paragraph(
        'Based on the attack types the platform detects, the following hardening '
        'measures are recommended for IoT deployments:',
        s['body']))
    story.append(Spacer(1, 0.3*cm))

    recs = [
        ('Network Segmentation',
         'Isolate IoT devices on dedicated VLANs. Limit lateral movement if a device is compromised. '
         'Use micro-segmentation between device types (cameras, sensors, actuators).'),
        ('Firmware Updates',
         'Regularly update all IoT device firmware to patch known vulnerabilities exploited '
         'by detected attack types. Automate patching where possible.'),
        ('Credential Hardening',
         'Change all default credentials immediately on IoT devices. Implement certificate-based '
         'authentication. Use strong, unique passwords and rotate them periodically.'),
        ('DDoS Mitigation',
         'Enable upstream DDoS scrubbing services. Configure flow-based rate limiting on '
         'network devices. Deploy BGP blackholing for volumetric attacks.'),
        ('Botnet Containment',
         'Quarantine devices showing C2 communication patterns. Monitor outbound traffic to '
         'known botnet C2 IP ranges. Implement DNS sinkholes for known malware domains.'),
        ('Web Application Protection',
         'Deploy a Web Application Firewall (WAF) for IoT web interfaces. Apply input '
         'validation and sanitisation. Regularly test for SQL injection and XSS.'),
        ('Continuous Monitoring',
         'Deploy this ML pipeline in continuous mode. Retrain models periodically as '
         'attack patterns evolve. Set up automated alerting for severity-critical detections.'),
        ('Incident Response',
         'Establish an IoT-specific incident response playbook mapped to MITRE ATT&CK '
         'techniques detected. Define escalation paths for Critical and High severity alerts.'),
    ]

    for title, body in recs:
        rec_data = [[
            Paragraph(title, ParagraphStyle('rt',
                fontSize=10, fontName='Helvetica-Bold', textColor=WHITE, leading=13)),
            Paragraph(body, ParagraphStyle('rb',
                fontSize=9, fontName='Helvetica', textColor=WHITE, leading=13))
        ]]
        rt = Table(rec_data, colWidths=[4*cm, 12*cm])
        rt.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (0,0), BLUE),
            ('BACKGROUND', (1,0), (1,0), NAVY_MID),
            ('PADDING',    (0,0), (-1,-1), 9),
            ('VALIGN',     (0,0), (-1,-1), 'TOP'),
            ('GRID',       (0,0), (-1,-1), 0.5, WHITE),
        ]))
        story.append(rt)
        story.append(Spacer(1, 4))

    story.append(Spacer(1, 0.5*cm))
    story.append(section_divider(MID_GRAY, thickness=1))
    story.append(Paragraph(
        f'Document generated: {now}  •  AI-Powered IoT Traffic Analysis Platform  •  '
        'For Research & Academic Use',
        ParagraphStyle('footer_doc', fontSize=8, textColor=MID_GRAY,
            fontName='Helvetica', alignment=TA_CENTER)))

    # ── Build ─────────────────────────────────────────────────────────────────
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    print(f'PDF generated: {output_path}')


if __name__ == '__main__':
    output = r'd:\Desktop\Draft_02\iot-traffic-analyzer\IoT_Platform_Documentation.pdf'
    build_pdf(output)
