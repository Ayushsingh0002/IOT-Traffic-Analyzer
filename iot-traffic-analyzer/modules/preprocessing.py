"""
Data Preprocessing Module
Handles cleaning, type conversion, encoding, and normalization of IoT traffic data.
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
import json


def preprocess_dataframe(df: pd.DataFrame):
    """
    Full preprocessing pipeline for IoT traffic data.

    Returns:
        cleaned_df (pd.DataFrame): Cleaned dataframe
        stats (dict): Preprocessing statistics
    """
    stats = {
        'original_shape': list(df.shape),
        'steps': []
    }

    # --- Step 1: Strip whitespace from column names ---
    df.columns = df.columns.str.strip()
    stats['columns'] = list(df.columns)

    # --- Step 2: Count and remove duplicates ---
    dup_count = int(df.duplicated().sum())
    df = df.drop_duplicates()
    stats['steps'].append({
        'name': 'Remove Duplicates',
        'detail': f'Removed {dup_count} duplicate rows',
        'count': dup_count
    })

    # --- Step 3: Count missing values before fill ---
    missing_before = int(df.isnull().sum().sum())

    # --- Step 4: Replace inf/-inf with NaN ---
    df.replace([np.inf, -np.inf], np.nan, inplace=True)
    inf_count = int(df.isin([np.inf, -np.inf]).sum().sum())
    stats['steps'].append({
        'name': 'Handle Infinite Values',
        'detail': f'Replaced infinite values with NaN',
        'count': inf_count
    })

    # --- Step 5: Identify numeric columns ---
    # Try to convert object columns that look numeric
    for col in df.columns:
        if df[col].dtype == object and col != 'Label':
            try:
                df[col] = pd.to_numeric(df[col], errors='ignore')
            except Exception:
                pass

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=['object']).columns.tolist()

    # --- Step 6: Fill missing numeric values with median ---
    for col in numeric_cols:
        missing = int(df[col].isnull().sum())
        if missing > 0:
            median_val = df[col].median()
            df[col].fillna(median_val, inplace=True)

    # --- Step 7: Fill missing categorical values with mode ---
    for col in categorical_cols:
        missing = int(df[col].isnull().sum())
        if missing > 0 and not df[col].mode().empty:
            df[col].fillna(df[col].mode()[0], inplace=True)

    missing_after = int(df.isnull().sum().sum())
    stats['steps'].append({
        'name': 'Handle Missing Values',
        'detail': f'Filled {missing_before} missing values (median for numeric, mode for categorical)',
        'count': missing_before
    })

    # --- Step 8: Drop non-informative ID columns ---
    drop_cols = [c for c in ['Flow ID', 'Source IP', 'Destination IP', 'Timestamp', 'External IP']
                 if c in df.columns]
    df.drop(columns=drop_cols, inplace=True, errors='ignore')
    stats['steps'].append({
        'name': 'Drop ID/IP Columns',
        'detail': f'Dropped columns: {drop_cols}',
        'count': len(drop_cols)
    })

    # --- Step 9: Encode Label column ---
    # Try multiple common label column names
    label_col = None
    for candidate in ['Label', 'label', 'Class', 'class', 'Attack', 'attack',
                      'Category', 'category', 'Type', 'target', 'Target']:
        if candidate in df.columns:
            label_col = candidate
            break

    # If still not found, use last column as label (common convention)
    if label_col is None:
        label_col = df.columns[-1]
        stats['label_note'] = f'No Label column found — using last column "{label_col}" as target'

    label_encoding_map = {}
    if label_col:
        le = LabelEncoder()
        original_labels = df[label_col].astype(str).str.strip()
        df['Label_Encoded'] = le.fit_transform(original_labels)
        label_encoding_map = {str(cls): int(idx) for idx, cls in enumerate(le.classes_)}
        # Rename to standard 'Label' if it isn't already
        if label_col != 'Label':
            df.rename(columns={label_col: 'Label'}, inplace=True)
        else:
            df['Label'] = original_labels
        stats['label_classes'] = list(le.classes_)
        stats['label_encoding_map'] = label_encoding_map
        stats['label_column_used'] = label_col

    # --- Step 10: Encode remaining categorical columns ---
    encoded_cols = []
    for col in df.select_dtypes(include=['object']).columns:
        if col not in ['Label']:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            encoded_cols.append(col)

    if encoded_cols:
        stats['steps'].append({
            'name': 'Encode Categorical Columns',
            'detail': f'Label-encoded columns: {encoded_cols}',
            'count': len(encoded_cols)
        })

    # --- Step 11: Clip extreme outliers (beyond 1st/99th percentile) ---
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    label_cols = ['Label_Encoded'] if 'Label_Encoded' in df.columns else []
    clip_cols = [c for c in numeric_cols if c not in label_cols]

    clipped = 0
    for col in clip_cols:
        q01 = df[col].quantile(0.01)
        q99 = df[col].quantile(0.99)
        before = df[col].copy()
        df[col] = df[col].clip(lower=q01, upper=q99)
        clipped += int((df[col] != before).sum())

    stats['steps'].append({
        'name': 'Clip Extreme Outliers',
        'detail': f'Clipped {clipped} values beyond 1st-99th percentile',
        'count': clipped
    })

    # --- Final stats --- (keep small — goes into Flask session cookie)
    stats['cleaned_shape'] = list(df.shape)
    stats['missing_after'] = missing_after
    stats['numeric_columns'] = df.select_dtypes(include=[np.number]).columns.tolist()
    stats['categorical_columns'] = df.select_dtypes(include=['object']).columns.tolist()
    stats['total_columns'] = int(df.shape[1])
    stats['total_rows'] = int(df.shape[0])

    # Keep only counts per column (not full dtype map — too large for session)
    null_summary = df.isnull().sum()
    stats['null_per_column'] = {
        col: int(null_summary[col])
        for col in df.columns
        if null_summary[col] > 0
    }

    # DO NOT store dtypes dict — it bloats the session cookie
    # stats['dtypes'] = ...   <-- removed

    return df, stats
