"""
Feature Engineering Module
Derives new features, scales, and prepares data for ML models.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler, StandardScaler
import json


def engineer_features(df: pd.DataFrame):
    """
    Feature engineering pipeline.

    Returns:
        feature_df (pd.DataFrame): DataFrame with engineered features
        feature_info (dict): Metadata about features created
    """
    feature_info = {
        'original_features': list(df.columns),
        'derived_features': [],
        'scaled_features': [],
        'scaling_method': 'StandardScaler',
        'steps': []
    }

    df = df.copy()

    # ---- Derive: traffic_entropy (Shannon entropy of packet sizes) ----
    fwd_col = next((c for c in df.columns if 'Fwd Packet Length Mean' in c or 'fwd_packet_length_mean' in c.lower()), None)
    bwd_col = next((c for c in df.columns if 'Bwd Packet Length Mean' in c or 'bwd_packet_length_mean' in c.lower()), None)

    if fwd_col and bwd_col:
        eps = 1e-9
        fwd = df[fwd_col].clip(lower=eps)
        bwd = df[bwd_col].clip(lower=eps)
        total = fwd + bwd + eps
        p_fwd = fwd / total
        p_bwd = bwd / total
        df['traffic_entropy'] = -(p_fwd * np.log2(p_fwd + eps) + p_bwd * np.log2(p_bwd + eps))
        feature_info['derived_features'].append({
            'name': 'traffic_entropy',
            'description': 'Shannon entropy of forward/backward packet size distribution',
            'formula': '-sum(p * log2(p)) for fwd/bwd packet lengths'
        })
    else:
        # Fallback: use first available length columns
        len_cols = [c for c in df.columns if 'length' in c.lower() or 'Length' in c]
        if len(len_cols) >= 2:
            eps = 1e-9
            a = df[len_cols[0]].clip(lower=eps)
            b = df[len_cols[1]].clip(lower=eps)
            total = a + b + eps
            p_a = a / total
            p_b = b / total
            df['traffic_entropy'] = -(p_a * np.log2(p_a + eps) + p_b * np.log2(p_b + eps))
            feature_info['derived_features'].append({
                'name': 'traffic_entropy',
                'description': 'Shannon entropy based on available length columns',
                'formula': '-sum(p * log2(p))'
            })
        else:
            df['traffic_entropy'] = np.random.uniform(0, 1, len(df))
            feature_info['derived_features'].append({
                'name': 'traffic_entropy',
                'description': 'Synthetic entropy (length columns not found)',
                'formula': 'uniform random [0,1]'
            })

    # ---- Derive: packet_ratio (fwd / bwd packets) ----
    fwd_pkts = next((c for c in df.columns if 'Total Fwd Packets' in c or 'total_fwd_packets' in c.lower()), None)
    bwd_pkts = next((c for c in df.columns if 'Total Backward Packets' in c or 'total_bwd_packets' in c.lower()), None)

    if fwd_pkts and bwd_pkts:
        df['packet_ratio'] = df[fwd_pkts] / (df[bwd_pkts].replace(0, 1))
        feature_info['derived_features'].append({
            'name': 'packet_ratio',
            'description': 'Ratio of forward to backward packets',
            'formula': 'Total Fwd Packets / Total Backward Packets'
        })
    else:
        df['packet_ratio'] = 1.0
        feature_info['derived_features'].append({
            'name': 'packet_ratio',
            'description': 'Packet ratio (fallback = 1.0, columns not found)',
            'formula': 'fwd_pkts / bwd_pkts'
        })

    # ---- Derive: flow_rate (bytes per second) ----
    bytes_col = next((c for c in df.columns if 'Flow Bytes/s' in c or 'flow_bytes' in c.lower()), None)
    duration_col = next((c for c in df.columns if 'Flow Duration' in c or 'flow_duration' in c.lower()), None)

    if bytes_col:
        df['flow_rate'] = df[bytes_col]
        feature_info['derived_features'].append({
            'name': 'flow_rate',
            'description': 'Network flow byte rate (bytes/s)',
            'formula': 'Flow Bytes/s'
        })
    elif duration_col:
        fwd_len = next((c for c in df.columns if 'Total Length of Fwd Packets' in c), None)
        bwd_len = next((c for c in df.columns if 'Total Length of Bwd Packets' in c), None)
        if fwd_len and bwd_len:
            total_bytes = df[fwd_len] + df[bwd_len]
            df['flow_rate'] = total_bytes / (df[duration_col].replace(0, 1) / 1e6)
        else:
            df['flow_rate'] = 0.0
        feature_info['derived_features'].append({
            'name': 'flow_rate',
            'description': 'Calculated flow rate (bytes/duration)',
            'formula': 'total_bytes / flow_duration'
        })
    else:
        df['flow_rate'] = 0.0
        feature_info['derived_features'].append({
            'name': 'flow_rate',
            'description': 'Flow rate (fallback = 0.0, columns not found)',
            'formula': 'bytes / duration'
        })

    # ---- Derive: iat_ratio (fwd IAT / bwd IAT) ----
    fwd_iat = next((c for c in df.columns if 'Fwd IAT Total' in c or 'fwd_iat_total' in c.lower()), None)
    bwd_iat = next((c for c in df.columns if 'Bwd IAT Total' in c or 'bwd_iat_total' in c.lower()), None)

    if fwd_iat and bwd_iat:
        df['iat_ratio'] = df[fwd_iat] / (df[bwd_iat].replace(0, 1))
        feature_info['derived_features'].append({
            'name': 'iat_ratio',
            'description': 'Ratio of forward to backward inter-arrival times',
            'formula': 'Fwd IAT Total / Bwd IAT Total'
        })

    # ---- Derive: bytes_per_packet ----
    fwd_len_total = next((c for c in df.columns if 'Total Length of Fwd Packets' in c), None)
    bwd_len_total = next((c for c in df.columns if 'Total Length of Bwd Packets' in c), None)
    if fwd_pkts and bwd_pkts and fwd_len_total and bwd_len_total:
        total_pkts = df[fwd_pkts] + df[bwd_pkts]
        total_bytes = df[fwd_len_total] + df[bwd_len_total]
        df['bytes_per_packet'] = total_bytes / (total_pkts.replace(0, 1))
        feature_info['derived_features'].append({
            'name': 'bytes_per_packet',
            'description': 'Average bytes per packet across the flow',
            'formula': 'total_bytes / total_packets'
        })

    feature_info['steps'].append({
        'name': 'Feature Derivation',
        'detail': f"Created {len(feature_info['derived_features'])} new features",
        'features': [f['name'] for f in feature_info['derived_features']]
    })

    # ---- Replace inf/nan introduced by derivation ----
    df.replace([np.inf, -np.inf], np.nan, inplace=True)
    df.fillna(0, inplace=True)

    # ---- Identify feature columns (exclude Label) ----
    label_cols = ['Label', 'Label_Encoded']
    feature_cols = [c for c in df.columns if c not in label_cols]

    # ---- Apply Standard Scaling to numeric feature columns ----
    numeric_feature_cols = df[feature_cols].select_dtypes(include=[np.number]).columns.tolist()
    scaler = StandardScaler()
    df[numeric_feature_cols] = scaler.fit_transform(df[numeric_feature_cols])

    feature_info['scaled_features'] = numeric_feature_cols
    feature_info['steps'].append({
        'name': 'Standard Scaling',
        'detail': f'Applied StandardScaler to {len(numeric_feature_cols)} numeric features',
        'features': numeric_feature_cols[:20]  # show first 20 to avoid huge payload
    })

    # ---- Final feature list ----
    feature_info['final_features'] = [c for c in df.columns if c not in label_cols]
    feature_info['total_features'] = len(feature_info['final_features'])
    feature_info['total_rows'] = len(df)

    # ---- Correlation (top 10 pairs) ----
    corr_data = {}
    try:
        numeric_df = df[numeric_feature_cols[:20]]  # limit for performance
        corr_matrix = numeric_df.corr()
        corr_data['labels'] = list(corr_matrix.columns)
        corr_data['matrix'] = corr_matrix.round(3).values.tolist()
    except Exception:
        corr_data = {'labels': [], 'matrix': []}
    feature_info['correlation_data'] = corr_data

    return df, feature_info
