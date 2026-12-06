"""
Alerts Module
Email alerts via smtplib and in-memory dashboard notifications.
"""

import smtplib
import json
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime


# In-memory alert store (for demo purposes; replace with DB in production)
_alert_history = []


def send_email_alert(recipient: str, subject: str, body: str,
                     smtp_host: str = 'smtp.gmail.com', smtp_port: int = 587,
                     smtp_user: str = '', smtp_pass: str = '') -> dict:
    """
    Send an email alert via SMTP.

    Returns:
        result (dict): {'success': bool, 'message': str}
    """
    if not recipient:
        return {'success': False, 'message': 'No recipient email provided.'}
    if not smtp_user or not smtp_pass:
        return {
            'success': False,
            'message': 'SMTP credentials not configured. Alert logged to dashboard only.'
        }

    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = smtp_user
        msg['To'] = recipient

        html_body = _build_html_email(subject, body)
        msg.attach(MIMEText(body, 'plain'))
        msg.attach(MIMEText(html_body, 'html'))

        with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
            server.ehlo()
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.sendmail(smtp_user, recipient, msg.as_string())

        return {'success': True, 'message': f'Email sent to {recipient}'}

    except smtplib.SMTPAuthenticationError:
        return {'success': False, 'message': 'SMTP authentication failed. Check credentials.'}
    except smtplib.SMTPConnectError:
        return {'success': False, 'message': 'Could not connect to SMTP server.'}
    except Exception as e:
        return {'success': False, 'message': f'Email error: {str(e)}'}


def create_dashboard_alert(alert_type: str, title: str, message: str,
                            severity: str = 'High', data: dict = None) -> dict:
    """
    Create a dashboard notification alert.

    Returns:
        alert (dict)
    """
    alert = {
        'id': len(_alert_history) + 1,
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'type': alert_type,
        'title': title,
        'message': message,
        'severity': severity,
        'color': _severity_color(severity),
        'read': False,
        'data': data or {}
    }
    _alert_history.append(alert)
    return alert


def get_alert_history() -> list:
    """Return all stored alerts."""
    return list(reversed(_alert_history))


def get_unread_count() -> int:
    """Return count of unread alerts."""
    return sum(1 for a in _alert_history if not a['read'])


def mark_all_read():
    """Mark all alerts as read."""
    for a in _alert_history:
        a['read'] = True


def clear_alerts():
    """Clear all alerts."""
    _alert_history.clear()


def process_threat_alerts(summary: dict, recipient: str = '',
                          smtp_config: dict = None) -> dict:
    """
    Process threat detection results and send appropriate alerts.

    Args:
        summary: Threat detection summary from threat_intelligence module
        recipient: Email address for alerts
        smtp_config: SMTP configuration dict

    Returns:
        result (dict): Alert processing results
    """
    results = []
    attack_count = summary.get('attack_count', 0)
    total = summary.get('total_flows', 0)
    severity_counts = summary.get('severity_counts', {})
    label_counts = summary.get('label_counts', {})

    # Create dashboard alert
    if attack_count > 0:
        severity = 'Critical' if severity_counts.get('Critical', 0) > 0 else (
            'High' if severity_counts.get('High', 0) > 0 else 'Medium'
        )
        attack_summary = ', '.join([f'{k}: {v}' for k, v in label_counts.items() if 'benign' not in k.lower()])
        dashboard_alert = create_dashboard_alert(
            alert_type='threat_detection',
            title=f'⚠️ {attack_count} Attack Flows Detected',
            message=f'Analysis complete: {attack_count}/{total} flows flagged. {attack_summary}',
            severity=severity,
            data=summary
        )
        results.append({'type': 'dashboard', 'status': 'created', 'alert': dashboard_alert})

        # Send email alert
        if recipient:
            subject = f'[IoT Security Alert] {attack_count} Malicious Flows Detected'
            body = _build_alert_body(summary)
            smtp = smtp_config or {}
            email_result = send_email_alert(
                recipient=recipient,
                subject=subject,
                body=body,
                smtp_host=smtp.get('host', 'smtp.gmail.com'),
                smtp_port=smtp.get('port', 587),
                smtp_user=smtp.get('user', ''),
                smtp_pass=smtp.get('pass', '')
            )
            results.append({'type': 'email', **email_result})
    else:
        dashboard_alert = create_dashboard_alert(
            alert_type='analysis_complete',
            title='✅ Analysis Complete — No Threats',
            message=f'All {total} flows analyzed. No malicious traffic detected.',
            severity='Info',
            data=summary
        )
        results.append({'type': 'dashboard', 'status': 'created', 'alert': dashboard_alert})

    return {'alerts_sent': len(results), 'results': results}


def _severity_color(severity: str) -> str:
    return {
        'Critical': '#dc3545',
        'High': '#fd7e14',
        'Medium': '#ffc107',
        'Low': '#0dcaf0',
        'Info': '#28a745'
    }.get(severity, '#6c757d')


def _build_alert_body(summary: dict) -> str:
    lines = [
        'IoT Traffic Analysis — Security Alert',
        '=' * 50,
        f"Total Flows Analyzed : {summary.get('total_flows', 0)}",
        f"Malicious Flows      : {summary.get('attack_count', 0)} ({summary.get('attack_percentage', 0)}%)",
        f"Benign Flows         : {summary.get('benign_count', 0)} ({summary.get('benign_percentage', 0)}%)",
        '',
        'Attack Breakdown:',
    ]
    for label, count in summary.get('label_counts', {}).items():
        if 'benign' not in label.lower():
            lines.append(f'  - {label}: {count}')
    lines += [
        '',
        'Severity Distribution:',
    ]
    for sev, cnt in summary.get('severity_counts', {}).items():
        if cnt > 0:
            lines.append(f'  - {sev}: {cnt}')
    lines += [
        '',
        'MITRE ATT&CK Coverage:',
        f"  Techniques Identified: {summary.get('mitre_coverage', 0)}",
        '',
        'This alert was generated by the AI-Powered IoT Traffic Analysis Platform.',
    ]
    # encoding: utf-8
    return '\n'.join(lines)


def _build_html_email(subject: str, body: str) -> str:
    return f"""
    <html><body style="font-family:Arial,sans-serif;background:#0d1117;color:#e6edf3;padding:20px;">
    <div style="max-width:600px;margin:auto;background:#1a2332;border-radius:8px;padding:24px;">
    <h2 style="color:#00d4aa;margin-top:0;">{subject}</h2>
    <pre style="background:#0d1117;padding:16px;border-radius:6px;color:#e6edf3;white-space:pre-wrap;">{body}</pre>
    <p style="color:#8b949e;font-size:12px;">AI-Powered IoT Traffic Analysis Platform</p>
    </div></body></html>
    """
