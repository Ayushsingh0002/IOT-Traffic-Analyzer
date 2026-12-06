"""
Log Analysis Module
Parses ML predictions into structured log entries with threat context.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from .mitre_data import MITRE_TECHNIQUES


def generate_log_entries(df: pd.DataFrame, predictions: list, probabilities: list,
                         threat_results: list = None) -> list:
    """
    Generate structured log entries from predictions.

    Args:
        df: Original or processed DataFrame
        predictions: List of predicted label strings
        probabilities: List of confidence scores
        threat_results: Optional enriched threat info from threat_intelligence module

    Returns:
        log_entries (list): List of log dicts
    """
    log_entries = []
    base_time = datetime.now() - timedelta(hours=len(predictions) / 60)

    threat_map = {}
    if threat_results:
        for t in threat_results:
            threat_map[t['index']] = t

    for i, (pred, prob) in enumerate(zip(predictions, probabilities)):
        timestamp = base_time + timedelta(seconds=i * 2 + random.randint(0, 5))

        # Get flow metadata from df if available
        row = {}
        if i < len(df):
            row = df.iloc[i].to_dict() if hasattr(df, 'iloc') else {}

        src_ip = _get_val(row, ['Source IP', 'src_ip'], _random_ip())
        dst_ip = _get_val(row, ['Destination IP', 'dst_ip'], _random_ip())
        src_port = int(_get_val(row, ['Source Port', 'src_port'], random.randint(1024, 65535)))
        dst_port = int(_get_val(row, ['Destination Port', 'dst_port'], random.choice([80, 443, 22, 21, 8080, 3389])))
        protocol = int(_get_val(row, ['Protocol'], random.choice([6, 17])))
        protocol_name = 'TCP' if protocol == 6 else ('UDP' if protocol == 17 else str(protocol))

        # MITRE context
        threat = threat_map.get(i, {})
        technique_id = threat.get('technique_id', 'N/A')
        technique = threat.get('technique', 'Unknown')
        tactic = threat.get('tactic', 'Unknown')
        severity = threat.get('severity', _label_to_severity(pred))
        color = threat.get('color', _severity_to_color(severity))
        description = threat.get('description', '')
        mitigation = threat.get('mitigation', '')

        is_benign = 'benign' in str(pred).lower()

        log_entry = {
            'id': i + 1,
            'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
            'flow_id': f'FLOW-{i+1:05d}',
            'src_ip': src_ip,
            'dst_ip': dst_ip,
            'src_port': src_port,
            'dst_port': dst_port,
            'protocol': protocol_name,
            'prediction': pred,
            'confidence': round(float(prob), 3),
            'confidence_pct': round(float(prob) * 100, 1),
            'technique_id': technique_id,
            'technique': technique,
            'tactic': tactic,
            'severity': severity,
            'color': color,
            'is_benign': is_benign,
            'threat_interpretation': _generate_interpretation(pred, technique, tactic, prob),
            'attack_explanation': description,
            'mitigation': mitigation,
            'row_index': i
        }
        log_entries.append(log_entry)

    return log_entries


def get_log_summary(log_entries: list) -> dict:
    """Generate summary statistics from log entries."""
    total = len(log_entries)
    attacks = [e for e in log_entries if not e['is_benign']]
    benign = [e for e in log_entries if e['is_benign']]

    severity_counts = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0, 'Info': 0}
    for e in log_entries:
        s = e['severity']
        if s in severity_counts:
            severity_counts[s] += 1

    attack_types = {}
    for e in attacks:
        t = e['prediction']
        attack_types[t] = attack_types.get(t, 0) + 1

    avg_conf_attacks = round(float(np.mean([e['confidence'] for e in attacks])), 3) if attacks else 0
    avg_conf_benign = round(float(np.mean([e['confidence'] for e in benign])), 3) if benign else 0

    return {
        'total': total,
        'attack_count': len(attacks),
        'benign_count': len(benign),
        'attack_pct': round(100 * len(attacks) / total, 1) if total > 0 else 0,
        'severity_counts': severity_counts,
        'attack_types': attack_types,
        'avg_confidence_attacks': avg_conf_attacks,
        'avg_confidence_benign': avg_conf_benign
    }


def _get_val(row: dict, keys: list, default):
    for k in keys:
        if k in row:
            val = row[k]
            try:
                return val if not (isinstance(val, float) and np.isnan(val)) else default
            except Exception:
                return val
    return default


def _random_ip():
    prefixes = ['192.168', '10.0', '172.16', '203.0', '198.51']
    prefix = random.choice(prefixes)
    return f'{prefix}.{random.randint(1, 254)}.{random.randint(1, 254)}'


def _label_to_severity(label: str) -> str:
    lower = label.lower()
    if any(k in lower for k in ['ddos', 'infiltration', 'heartbleed']):
        return 'Critical'
    if any(k in lower for k in ['bot', 'brute', 'web attack', 'dos', 'patator']):
        return 'High'
    if any(k in lower for k in ['portscan', 'scan', 'port']):
        return 'Medium'
    if 'benign' in lower:
        return 'Info'
    return 'Medium'


def _severity_to_color(severity: str) -> str:
    return {
        'Critical': '#dc3545',
        'High': '#fd7e14',
        'Medium': '#ffc107',
        'Low': '#0dcaf0',
        'Info': '#28a745'
    }.get(severity, '#6c757d')


def _generate_interpretation(pred: str, technique: str, tactic: str, confidence: float) -> str:
    lower = pred.lower()
    conf_pct = round(confidence * 100, 1)

    if 'benign' in lower:
        return f'Normal network traffic detected. No threat indicators present. Confidence: {conf_pct}%'
    if 'ddos' in lower:
        return (f'High-volume DDoS traffic detected ({conf_pct}% confidence). '
                f'Multiple packets targeting a single destination to exhaust resources. '
                f'MITRE: {technique} [{tactic}].')
    if 'portscan' in lower or 'port scan' in lower:
        return (f'Port scanning activity detected ({conf_pct}% confidence). '
                f'Systematic probing of network ports to identify open services. '
                f'MITRE: {technique} [{tactic}].')
    if 'bot' in lower:
        return (f'Botnet C2 communication detected ({conf_pct}% confidence). '
                f'Device appears to be part of a botnet. '
                f'MITRE: {technique} [{tactic}].')
    if 'brute' in lower or 'patator' in lower:
        return (f'Brute force credential attack detected ({conf_pct}% confidence). '
                f'Repeated login attempts to gain unauthorized access. '
                f'MITRE: {technique} [{tactic}].')
    if 'web' in lower:
        return (f'Web application attack detected ({conf_pct}% confidence). '
                f'Exploitation attempt on public-facing application. '
                f'MITRE: {technique} [{tactic}].')
    if 'infiltration' in lower:
        return (f'Network infiltration detected ({conf_pct}% confidence). '
                f'Suspected C2 communication over application layer protocol. '
                f'MITRE: {technique} [{tactic}].')
    if 'dos' in lower:
        return (f'DoS attack detected ({conf_pct}% confidence). '
                f'Resource exhaustion attack targeting endpoint availability. '
                f'MITRE: {technique} [{tactic}].')

    return (f'Suspicious traffic classified as {pred} ({conf_pct}% confidence). '
            f'MITRE Technique: {technique} under {tactic} tactic.')
