"""
Report Generator Module
Generates PDF security analysis reports using ReportLab.
"""

import io
from datetime import datetime

try:
    from reportlab.lib.pagesizes import A4, letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, PageBreak, KeepTogether
    )
    from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


# --- Color Palette ---
NAVY = colors.HexColor('#1a2332')
BLUE = colors.HexColor('#0d6efd')
TEAL = colors.HexColor('#00d4aa')
WHITE = colors.HexColor('#ffffff')
LIGHT_GRAY = colors.HexColor('#e9ecef')
MID_GRAY = colors.HexColor('#6c757d')
DANGER = colors.HexColor('#dc3545')
WARNING = colors.HexColor('#ffc107')
SUCCESS = colors.HexColor('#28a745')
DARK_BG = colors.HexColor('#0d1117')


def generate_pdf_report(
    preprocessing_stats: dict = None,
    feature_info: dict = None,
    ml_results: dict = None,
    threat_summary: dict = None,
    log_entries: list = None,
    alert_history: list = None
) -> bytes:
    """
    Generate a comprehensive PDF security report.

    Returns:
        pdf_bytes (bytes)
    """
    if not REPORTLAB_AVAILABLE:
        raise ImportError('reportlab is not installed.')

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        leftMargin=1.8 * cm,
        rightMargin=1.8 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title='IoT Traffic Security Analysis Report'
    )

    styles = _build_styles()
    story = []

    # ---- Cover / Header ----
    story += _build_header(styles)
    story.append(PageBreak())

    # ---- Executive Summary ----
    story += _build_executive_summary(styles, threat_summary, ml_results)
    story.append(Spacer(1, 0.3 * inch))

    # ---- Section 1: Data Preprocessing ----
    if preprocessing_stats:
        story += _build_preprocessing_section(styles, preprocessing_stats)

    # ---- Section 2: Feature Engineering ----
    if feature_info:
        story += _build_feature_section(styles, feature_info)

    # ---- Section 3: ML Model Comparison ----
    if ml_results:
        story += _build_ml_section(styles, ml_results)

    # ---- Section 4: Threat Intelligence ----
    if threat_summary:
        story += _build_threat_section(styles, threat_summary)

    # ---- Section 5: Attack Log Summary ----
    if log_entries:
        story += _build_log_section(styles, log_entries)

    # ---- Section 6: Alerts ----
    if alert_history:
        story += _build_alerts_section(styles, alert_history)

    # ---- Recommendations ----
    story += _build_recommendations(styles, threat_summary)

    # ---- Footer ----
    story += _build_footer(styles)

    doc.build(story)
    pdf_bytes = buf.getvalue()
    buf.close()
    return pdf_bytes


def _build_styles():
    styles = getSampleStyleSheet()
    custom = {}

    custom['title'] = ParagraphStyle(
        'ReportTitle', parent=styles['Title'],
        fontSize=28, textColor=WHITE, backColor=NAVY,
        spaceAfter=6, spaceBefore=6, alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    custom['subtitle'] = ParagraphStyle(
        'Subtitle', parent=styles['Normal'],
        fontSize=14, textColor=TEAL,
        spaceAfter=4, alignment=TA_CENTER, fontName='Helvetica'
    )
    custom['h1'] = ParagraphStyle(
        'H1', parent=styles['Heading1'],
        fontSize=16, textColor=NAVY, borderPad=4,
        spaceAfter=8, spaceBefore=16, fontName='Helvetica-Bold',
        borderWidth=0, borderColor=TEAL, leftIndent=0
    )
    custom['h2'] = ParagraphStyle(
        'H2', parent=styles['Heading2'],
        fontSize=13, textColor=BLUE,
        spaceAfter=6, spaceBefore=10, fontName='Helvetica-Bold'
    )
    custom['body'] = ParagraphStyle(
        'Body', parent=styles['Normal'],
        fontSize=9, textColor=colors.HexColor('#2d3748'),
        spaceAfter=4, leading=14
    )
    custom['body_small'] = ParagraphStyle(
        'BodySmall', parent=styles['Normal'],
        fontSize=8, textColor=colors.HexColor('#4a5568'),
        spaceAfter=2, leading=12
    )
    custom['label'] = ParagraphStyle(
        'Label', parent=styles['Normal'],
        fontSize=9, textColor=MID_GRAY,
        spaceAfter=2, fontName='Helvetica-Bold'
    )
    return custom


def _build_header(styles):
    elements = []
    now = datetime.now().strftime('%B %d, %Y %H:%M UTC')

    # Title block
    elements.append(Spacer(1, 0.5 * inch))
    elements.append(Paragraph('AI-Powered IoT Traffic', styles['title']))
    elements.append(Paragraph('Security Analysis Report', styles['title']))
    elements.append(Spacer(1, 0.15 * inch))
    elements.append(Paragraph('MITRE ATT&CK Mapped • ML Threat Detection • SHAP/LIME Explainability', styles['subtitle']))
    elements.append(Spacer(1, 0.2 * inch))
    elements.append(HRFlowable(width='100%', thickness=2, color=TEAL))
    elements.append(Spacer(1, 0.1 * inch))
    elements.append(Paragraph(f'Report Generated: {now}', styles['label']))
    elements.append(Paragraph('Classification: Confidential — For Internal Use Only', styles['label']))
    elements.append(Spacer(1, 0.5 * inch))
    return elements


def _build_executive_summary(styles, threat_summary, ml_results):
    elements = [Paragraph('Executive Summary', styles['h1'])]
    elements.append(HRFlowable(width='100%', thickness=1, color=TEAL))
    elements.append(Spacer(1, 0.1 * inch))

    if threat_summary:
        total = threat_summary.get('total_flows', 0)
        attacks = threat_summary.get('attack_count', 0)
        benign = threat_summary.get('benign_count', 0)
        atk_pct = threat_summary.get('attack_percentage', 0)
        mitre_cov = threat_summary.get('mitre_coverage', 0)

        summary_text = (
            f'This report presents the results of automated AI-driven analysis of {total} IoT '
            f'network traffic flows. The analysis pipeline applied data preprocessing, feature '
            f'engineering, MITRE ATT&CK threat mapping, and multiple machine learning classifiers '
            f'to detect malicious traffic patterns.'
        )
        elements.append(Paragraph(summary_text, styles['body']))
        elements.append(Spacer(1, 0.1 * inch))

        # Key metrics table
        data = [
            ['Metric', 'Value', 'Status'],
            ['Total Flows Analyzed', str(total), 'Complete'],
            ['Attack Flows Detected', str(attacks), '⚠ Threat' if attacks > 0 else '✓ Clear'],
            ['Benign Flows', str(benign), '✓ Normal'],
            ['Attack Percentage', f'{atk_pct}%', 'High Risk' if atk_pct > 30 else ('Medium' if atk_pct > 10 else 'Low')],
            ['MITRE Techniques Identified', str(mitre_cov), f'{mitre_cov} Techniques'],
        ]
        if ml_results:
            best = ml_results.get('best_model_name', 'N/A')
            best_acc = ml_results.get('results', {}).get(best, {}).get('metrics', {}).get('accuracy', 0)
            data.append(['Best Model', best, f'{round(best_acc * 100, 1)}% Accuracy'])

        table = Table(data, colWidths=[2.5 * inch, 1.5 * inch, 2 * inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), NAVY),
            ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BACKGROUND', (0, 1), (-1, -1), LIGHT_GRAY),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT_GRAY, WHITE]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#dee2e6')),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(table)

    elements.append(Spacer(1, 0.2 * inch))
    return elements


def _build_preprocessing_section(styles, stats):
    elements = [Paragraph('1. Data Preprocessing', styles['h1'])]
    elements.append(HRFlowable(width='100%', thickness=1, color=TEAL))
    elements.append(Spacer(1, 0.1 * inch))

    orig = stats.get('original_shape', [0, 0])
    clean = stats.get('cleaned_shape', [0, 0])

    elements.append(Paragraph(
        f"Original dataset: {orig[0]} rows × {orig[1]} columns. "
        f"After cleaning: {clean[0]} rows × {clean[1]} columns.",
        styles['body']
    ))
    elements.append(Spacer(1, 0.1 * inch))

    step_data = [['Step', 'Description', 'Count']]
    for step in stats.get('steps', []):
        step_data.append([step.get('name', ''), step.get('detail', ''), str(step.get('count', ''))])

    if len(step_data) > 1:
        t = Table(step_data, colWidths=[1.8 * inch, 3.5 * inch, 0.8 * inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), NAVY),
            ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT_GRAY, WHITE]),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#dee2e6')),
            ('PADDING', (0, 0), (-1, -1), 5),
            ('WORDWRAP', (1, 1), (1, -1), True),
        ]))
        elements.append(t)

    elements.append(Spacer(1, 0.2 * inch))
    return elements


def _build_feature_section(styles, feature_info):
    elements = [Paragraph('2. Feature Engineering', styles['h1'])]
    elements.append(HRFlowable(width='100%', thickness=1, color=TEAL))
    elements.append(Spacer(1, 0.1 * inch))

    total_feats = feature_info.get('total_features', 0)
    scaling = feature_info.get('scaling_method', 'StandardScaler')
    derived = feature_info.get('derived_features', [])

    elements.append(Paragraph(
        f"Total features after engineering: {total_feats}. Scaling method: {scaling}. "
        f"Derived {len(derived)} new features.",
        styles['body']
    ))
    elements.append(Spacer(1, 0.1 * inch))

    if derived:
        feat_data = [['Feature', 'Description', 'Formula']]
        for f in derived:
            feat_data.append([f.get('name', ''), f.get('description', ''), f.get('formula', '')])
        t = Table(feat_data, colWidths=[1.5 * inch, 2.5 * inch, 2 * inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), BLUE),
            ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT_GRAY, WHITE]),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#dee2e6')),
            ('PADDING', (0, 0), (-1, -1), 5),
        ]))
        elements.append(t)

    elements.append(Spacer(1, 0.2 * inch))
    return elements


def _build_ml_section(styles, ml_results):
    elements = [Paragraph('3. Machine Learning Model Comparison', styles['h1'])]
    elements.append(HRFlowable(width='100%', thickness=1, color=TEAL))
    elements.append(Spacer(1, 0.1 * inch))

    best = ml_results.get('best_model_name', '')
    results = ml_results.get('results', {})

    elements.append(Paragraph(
        f"Four models were trained and evaluated. Best performing model: {best}.",
        styles['body']
    ))
    elements.append(Spacer(1, 0.1 * inch))

    data = [['Model', 'Accuracy', 'Precision', 'Recall', 'F1 Score', 'ROC-AUC']]
    for model_name, res in results.items():
        m = res.get('metrics', {})
        marker = ' ★' if model_name == best else ''
        data.append([
            model_name + marker,
            f"{m.get('accuracy', 0):.4f}",
            f"{m.get('precision', 0):.4f}",
            f"{m.get('recall', 0):.4f}",
            f"{m.get('f1', 0):.4f}",
            f"{m.get('roc_auc', 0):.4f}",
        ])

    t = Table(data, colWidths=[2.2 * inch, 0.85 * inch, 0.85 * inch, 0.75 * inch, 0.75 * inch, 0.8 * inch])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), NAVY),
        ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT_GRAY, WHITE]),
        ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#dee2e6')),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 0.2 * inch))
    return elements


def _build_threat_section(styles, threat_summary):
    elements = [Paragraph('4. Threat Intelligence (MITRE ATT&CK)', styles['h1'])]
    elements.append(HRFlowable(width='100%', thickness=1, color=TEAL))
    elements.append(Spacer(1, 0.1 * inch))

    label_counts = threat_summary.get('label_counts', {})
    table_data = threat_summary.get('technique_table', [])

    elements.append(Paragraph(
        f"Detected {len(table_data)} distinct MITRE ATT&CK techniques across analyzed traffic.",
        styles['body']
    ))
    elements.append(Spacer(1, 0.1 * inch))

    if table_data:
        data = [['Attack Label', 'Technique ID', 'Technique', 'Tactic', 'Severity', 'Count']]
        for row in table_data:
            data.append([
                row.get('label', 'N/A'),
                row.get('technique_id', 'N/A'),
                row.get('technique', 'N/A'),
                row.get('tactic', 'N/A'),
                row.get('severity', 'N/A'),
                str(row.get('count', 0))
            ])
        t = Table(data, colWidths=[1.2 * inch, 0.9 * inch, 1.6 * inch, 1.2 * inch, 0.8 * inch, 0.5 * inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), NAVY),
            ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7.5),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT_GRAY, WHITE]),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#dee2e6')),
            ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
            ('PADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(t)

    elements.append(Spacer(1, 0.2 * inch))
    return elements


def _build_log_section(styles, log_entries):
    elements = [Paragraph('5. Attack Log Summary', styles['h1'])]
    elements.append(HRFlowable(width='100%', thickness=1, color=TEAL))
    elements.append(Spacer(1, 0.1 * inch))

    attack_logs = [e for e in log_entries if not e.get('is_benign', True)]
    elements.append(Paragraph(
        f"Showing {min(20, len(attack_logs))} of {len(attack_logs)} attack log entries.",
        styles['body']
    ))
    elements.append(Spacer(1, 0.1 * inch))

    if attack_logs:
        data = [['Flow ID', 'Timestamp', 'Prediction', 'Confidence', 'Severity', 'Technique']]
        for e in attack_logs[:20]:
            data.append([
                e.get('flow_id', ''),
                e.get('timestamp', '')[:16],
                e.get('prediction', ''),
                f"{e.get('confidence_pct', 0):.1f}%",
                e.get('severity', ''),
                e.get('technique_id', 'N/A')
            ])
        t = Table(data, colWidths=[0.9 * inch, 1.2 * inch, 1.2 * inch, 0.8 * inch, 0.8 * inch, 0.9 * inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), NAVY),
            ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 7),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT_GRAY, WHITE]),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#dee2e6')),
            ('ALIGN', (3, 0), (-1, -1), 'CENTER'),
            ('PADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(t)

    elements.append(Spacer(1, 0.2 * inch))
    return elements


def _build_alerts_section(styles, alert_history):
    elements = [Paragraph('6. Alert History', styles['h1'])]
    elements.append(HRFlowable(width='100%', thickness=1, color=TEAL))
    elements.append(Spacer(1, 0.1 * inch))

    if alert_history:
        data = [['ID', 'Timestamp', 'Title', 'Severity', 'Type']]
        for a in alert_history[:15]:
            data.append([
                str(a.get('id', '')),
                a.get('timestamp', '')[:16],
                a.get('title', '')[:40],
                a.get('severity', ''),
                a.get('type', '')
            ])
        t = Table(data, colWidths=[0.4 * inch, 1.2 * inch, 2.8 * inch, 0.8 * inch, 1 * inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), NAVY),
            ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [LIGHT_GRAY, WHITE]),
            ('GRID', (0, 0), (-1, -1), 0.4, colors.HexColor('#dee2e6')),
            ('PADDING', (0, 0), (-1, -1), 4),
        ]))
        elements.append(t)

    elements.append(Spacer(1, 0.2 * inch))
    return elements


def _build_recommendations(styles, threat_summary):
    elements = [Paragraph('7. Security Recommendations', styles['h1'])]
    elements.append(HRFlowable(width='100%', thickness=1, color=TEAL))
    elements.append(Spacer(1, 0.1 * inch))

    recommendations = [
        ('Network Segmentation', 'Isolate IoT devices on dedicated VLANs to limit lateral movement if a device is compromised.'),
        ('Firmware Updates', 'Regularly update all IoT device firmware to patch known vulnerabilities exploited by detected attack types.'),
        ('Credential Hardening', 'Change all default credentials on IoT devices. Implement certificate-based authentication where possible.'),
        ('Continuous Monitoring', 'Deploy this ML pipeline in continuous mode to detect emerging threats in real time.'),
        ('Incident Response', 'Establish an IoT-specific incident response playbook based on identified MITRE ATT&CK techniques.'),
        ('Traffic Filtering', 'Implement rate limiting and deep packet inspection at IoT gateways to block DDoS and scanning traffic.'),
    ]

    if threat_summary:
        label_counts = threat_summary.get('label_counts', {})
        if any('ddos' in k.lower() for k in label_counts):
            recommendations.append(('DDoS Mitigation', 'Enable upstream DDoS scrubbing services and configure flow-based rate limits on network devices.'))
        if any('bot' in k.lower() for k in label_counts):
            recommendations.append(('Botnet Containment', 'Immediately quarantine devices showing botnet C2 behavior. Perform forensic analysis before re-joining the network.'))

    for title, desc in recommendations:
        elements.append(Paragraph(f'<b>{title}:</b> {desc}', styles['body']))
        elements.append(Spacer(1, 0.05 * inch))

    elements.append(Spacer(1, 0.2 * inch))
    return elements


def _build_footer(styles):
    elements = [
        HRFlowable(width='100%', thickness=1, color=MID_GRAY),
        Spacer(1, 0.1 * inch),
        Paragraph(
            f'Generated by AI-Powered IoT Traffic Analysis Platform | {datetime.now().strftime("%Y-%m-%d")} | CONFIDENTIAL',
            ParagraphStyle('footer', fontSize=8, textColor=MID_GRAY, alignment=TA_CENTER)
        )
    ]
    return elements
