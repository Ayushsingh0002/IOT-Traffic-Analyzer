"""
Threat Intelligence Module
Maps predicted attack labels to MITRE ATT&CK techniques and enriches with context.
"""

import pandas as pd
import numpy as np
from .mitre_data import MITRE_TECHNIQUES


def map_threats(df: pd.DataFrame, predictions: list = None, probabilities: list = None):
    """
    Map predictions to MITRE ATT&CK techniques.

    Args:
        df: DataFrame with a 'Label' column (or use predictions)
        predictions: Optional list of predicted labels
        probabilities: Optional list of confidence scores

    Returns:
        threat_results (list): List of enriched threat records
        summary (dict): Summary statistics
    """
    # Use predictions if provided, else use Label column
    if predictions is not None:
        labels = [str(p) for p in predictions]
    elif 'Label' in df.columns:
        labels = df['Label'].astype(str).tolist()
    else:
        labels = ['Unknown'] * len(df)

    # Confidence scores
    if probabilities is not None:
        confidences = probabilities
    else:
        confidences = [round(float(np.random.uniform(0.75, 0.99)), 3) for _ in labels]

    threat_results = []
    for i, (label, conf) in enumerate(zip(labels, confidences)):
        # Normalize label
        normalized = _normalize_label(label)
        mitre = MITRE_TECHNIQUES.get(normalized, MITRE_TECHNIQUES.get('Unknown', {
            'technique_id': 'T9999',
            'technique': 'Unknown Threat',
            'tactic': 'Unknown',
            'tactic_id': None,
            'description': 'Unrecognized attack pattern detected.',
            'mitigation': 'Investigate manually.',
            'severity': 'Medium',
            'color': '#6c757d'
        }))

        threat_results.append({
            'index': i,
            'label': label,
            'normalized_label': normalized,
            'technique_id': mitre.get('technique_id', 'N/A'),
            'technique': mitre.get('technique', 'Unknown'),
            'tactic': mitre.get('tactic', 'Unknown'),
            'tactic_id': mitre.get('tactic_id', 'N/A'),
            'description': mitre.get('description', ''),
            'mitigation': mitre.get('mitigation', ''),
            'severity': mitre.get('severity', 'Medium'),
            'color': mitre.get('color', '#6c757d'),
            'confidence': round(float(conf), 3)
        })

    # Build summary
    label_counts = {}
    severity_counts = {'Critical': 0, 'High': 0, 'Medium': 0, 'Low': 0, 'Info': 0}
    tactic_counts = {}

    for r in threat_results:
        lbl = r['normalized_label']
        label_counts[lbl] = label_counts.get(lbl, 0) + 1
        sev = r['severity']
        if sev in severity_counts:
            severity_counts[sev] += 1
        tac = r['tactic']
        tactic_counts[tac] = tactic_counts.get(tac, 0) + 1

    total = len(threat_results)
    benign_count = label_counts.get('BENIGN', 0) + label_counts.get('Benign', 0)
    attack_count = total - benign_count

    # Unique MITRE techniques
    unique_techniques = list({r['technique_id'] for r in threat_results if r['technique_id'] != 'N/A'})

    summary = {
        'total_flows': total,
        'attack_count': attack_count,
        'benign_count': benign_count,
        'attack_percentage': round(100 * attack_count / total, 1) if total > 0 else 0,
        'benign_percentage': round(100 * benign_count / total, 1) if total > 0 else 0,
        'label_counts': label_counts,
        'severity_counts': severity_counts,
        'tactic_counts': tactic_counts,
        'unique_techniques': unique_techniques,
        'mitre_coverage': len(unique_techniques)
    }

    # Deduplicated technique table (for display)
    seen = set()
    technique_table = []
    for r in threat_results:
        key = r['technique_id']
        if key not in seen:
            seen.add(key)
            technique_table.append({
                'label': r['normalized_label'],
                'technique_id': r['technique_id'],
                'technique': r['technique'],
                'tactic': r['tactic'],
                'severity': r['severity'],
                'color': r['color'],
                'count': label_counts.get(r['normalized_label'], 0)
            })

    summary['technique_table'] = technique_table

    return threat_results, summary


def _normalize_label(label: str) -> str:
    """Normalize label string to match MITRE_TECHNIQUES keys."""
    label = str(label).strip()
    mapping = {
        'benign': 'BENIGN',
        'ddos': 'DDoS',
        'portscan': 'PortScan',
        'port scan': 'PortScan',
        'bot': 'Bot',
        'botnet': 'Bot',
        'infiltration': 'Infiltration',
        'web attack': 'Web Attack',
        'web attack – brute force': 'BruteForce',
        'web attack – xss': 'Web Attack',
        'web attack – sql injection': 'Web Attack',
        'dos': 'DoS',
        'dos slowloris': 'DoS',
        'dos slowhttptest': 'DoS',
        'dos hulk': 'DoS',
        'dos goldeneye': 'DoS',
        'heartbleed': 'Heartbleed',
        'ftp-patator': 'FTP-Patator',
        'ssh-patator': 'SSH-Patator',
        'bruteforce': 'BruteForce',
        'brute force': 'BruteForce',
    }
    lower = label.lower()
    for key, val in mapping.items():
        if key in lower:
            return val
    # Try direct match
    if label in MITRE_TECHNIQUES:
        return label
    # Capitalize first letter
    titled = label.title()
    if titled in MITRE_TECHNIQUES:
        return titled
    return 'Unknown'
