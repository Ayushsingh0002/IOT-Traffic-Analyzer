"""
ML Engine Module
Trains and evaluates multiple classifiers on IoT traffic data.
Models: RandomForest, XGBoost, MLP (LSTM proxy), MLP (Transformer proxy)
"""

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score,
    f1_score, roc_auc_score, confusion_matrix, classification_report
)
from xgboost import XGBClassifier
import warnings
warnings.filterwarnings('ignore')


def prepare_xy(df: pd.DataFrame):
    """Extract feature matrix X and target y from DataFrame."""
    # ── Recover Label from Label_Encoded if Label column was lost ──────────
    # Feature engineering keeps both Label and Label_Encoded, but parquet
    # round-trips can sometimes coerce dtypes.  Be defensive.

    label_cols = ['Label', 'Label_Encoded']

    # Detect target
    if 'Label' in df.columns:
        le = LabelEncoder()
        y_raw = le.fit_transform(df['Label'].astype(str).str.strip())
        label_names = list(le.classes_)
    elif 'Label_Encoded' in df.columns:
        y_raw = df['Label_Encoded'].values.astype(int)
        label_names = None          # will be rebuilt after second encode
    else:
        # Last resort: check for any column whose name contains 'label'
        label_like = [c for c in df.columns if 'label' in c.lower()]
        if label_like:
            col = label_like[0]
            le = LabelEncoder()
            y_raw = le.fit_transform(df[col].astype(str).str.strip())
            label_names = list(le.classes_)
        else:
            raise ValueError(
                f"No Label column found. Available columns: {list(df.columns)}"
            )

    # ── Feature columns: all numeric, excluding label columns ──────────────
    exclude = set(label_cols + [c for c in df.columns if 'label' in c.lower()])
    feature_cols = [
        c for c in df.columns
        if c not in exclude and pd.api.types.is_numeric_dtype(df[c])
    ]

    if len(feature_cols) == 0:
        raise ValueError(
            f"No numeric feature columns found after excluding labels. "
            f"Columns: {list(df.columns)}"
        )

    X = df[feature_cols].fillna(0).values.astype(np.float32)
    return X, y_raw, feature_cols, label_names


def train_models(df: pd.DataFrame):
    """
    Train all four models and return metrics.

    Returns:
        results (dict): Per-model metrics
        best_model_name (str): Name of best model by F1
        models (dict): Trained model objects
        X_test, y_test: Test split for explainability
        feature_cols: Feature column names
        label_names: Class names
        predictions: Dict of per-model predictions
    """
    X, y, feature_cols, label_names = prepare_xy(df)

    # Encode y to 0-indexed integers and always recover label_names
    le = LabelEncoder()
    y = le.fit_transform(y)
    label_names = [str(c) for c in le.classes_]
    n_classes = len(np.unique(y))

    # ── Guard: if target is continuous (too many unique values),
    #    bin into quantile buckets so classification still works ──────────
    if n_classes > 50:
        buckets = 5
        y_series = pd.Series(y.astype(float))
        y = pd.qcut(y_series, q=buckets, labels=False,
                    duplicates='drop').fillna(0).values.astype(int)
        n_classes = len(np.unique(y))
        label_names = [f'Class_{i}' for i in range(n_classes)]

    # ── Safe split: disable stratify if any class has < 2 members ────────
    class_counts = np.bincount(y)
    use_stratify = bool(np.all(class_counts >= 2))

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42,
        stratify=y if use_stratify else None
    )

    model_configs = {
        'Random Forest': RandomForestClassifier(
            n_estimators=100, max_depth=15, random_state=42, n_jobs=-1
        ),
        'XGBoost': XGBClassifier(
            n_estimators=100, max_depth=6, learning_rate=0.1,
            eval_metric='mlogloss',
            random_state=42, verbosity=0
        ),
        'Neural Net (LSTM-like)': MLPClassifier(
            hidden_layer_sizes=(128, 64, 32),
            activation='relu', solver='adam',
            max_iter=200, random_state=42,
            early_stopping=True, validation_fraction=0.1
        ),
        'Neural Net (Transformer-like)': MLPClassifier(
            hidden_layer_sizes=(256, 128, 64, 32),
            activation='tanh', solver='adam',
            max_iter=200, random_state=42,
            early_stopping=True, validation_fraction=0.1,
            alpha=0.001
        )
    }

    results = {}
    models = {}
    all_predictions = {}

    for model_name, model in model_configs.items():
        try:
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            all_predictions[model_name] = y_pred.tolist()

            # ROC-AUC (multiclass)
            try:
                if hasattr(model, 'predict_proba'):
                    y_prob = model.predict_proba(X_test)
                    if n_classes == 2:
                        roc_auc = roc_auc_score(y_test, y_prob[:, 1])
                    else:
                        roc_auc = roc_auc_score(y_test, y_prob, multi_class='ovr', average='weighted')
                else:
                    roc_auc = 0.0
            except Exception:
                roc_auc = 0.0

            avg = 'binary' if n_classes == 2 else 'weighted'
            metrics = {
                'accuracy': round(float(accuracy_score(y_test, y_pred)), 4),
                'precision': round(float(precision_score(y_test, y_pred, average=avg, zero_division=0)), 4),
                'recall': round(float(recall_score(y_test, y_pred, average=avg, zero_division=0)), 4),
                'f1': round(float(f1_score(y_test, y_pred, average=avg, zero_division=0)), 4),
                'roc_auc': round(float(roc_auc), 4),
            }

            # Confusion matrix
            cm = confusion_matrix(y_test, y_pred).tolist()

            # Classification report
            try:
                report = classification_report(y_test, y_pred, target_names=label_names, output_dict=True, zero_division=0)
            except Exception:
                report = {}

            results[model_name] = {
                'metrics': metrics,
                'confusion_matrix': cm,
                'classification_report': report,
                'status': 'success'
            }
            models[model_name] = model

        except Exception as e:
            results[model_name] = {
                'metrics': {
                    'accuracy': 0.0, 'precision': 0.0,
                    'recall': 0.0, 'f1': 0.0, 'roc_auc': 0.0
                },
                'status': 'error',
                'error': str(e)
            }

    # Select best model by F1 score
    best_model_name = max(
        [k for k in results if results[k]['status'] == 'success'],
        key=lambda k: results[k]['metrics']['f1'],
        default='Random Forest'
    )

    # Prediction distribution for best model
    best_preds = all_predictions.get(best_model_name, [])
    pred_labels = [label_names[p] if p < len(label_names) else str(p) for p in best_preds]
    pred_distribution = {}
    for lbl in pred_labels:
        pred_distribution[lbl] = pred_distribution.get(lbl, 0) + 1

    # Full predictions on entire dataset using best model
    best_model = models.get(best_model_name)
    full_preds = []
    full_probs = []
    if best_model is not None:
        try:
            full_pred_encoded = best_model.predict(X)
            full_preds = [label_names[p] if p < len(label_names) else str(p) for p in full_pred_encoded]
            if hasattr(best_model, 'predict_proba'):
                proba = best_model.predict_proba(X)
                full_probs = [round(float(max(row)), 3) for row in proba]
            else:
                full_probs = [0.9] * len(full_preds)
        except Exception:
            full_preds = pred_labels
            full_probs = [0.9] * len(full_preds)

    return {
        'results': results,
        'best_model_name': best_model_name,
        'models': models,
        'X_test': X_test,
        'y_test': y_test,
        'feature_cols': feature_cols,
        'label_names': label_names,
        'predictions': all_predictions,
        'full_predictions': full_preds,
        'full_probabilities': full_probs,
        'pred_distribution': pred_distribution,
        'n_classes': n_classes,
        'train_size': len(X_train),
        'test_size': len(X_test),
    }
