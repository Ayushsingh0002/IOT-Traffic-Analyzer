"""
Explainability Module
SHAP and LIME explanations for trained models.
"""

import numpy as np
import pandas as pd
import base64
import io
import warnings
warnings.filterwarnings('ignore')

try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False

try:
    import lime
    import lime.lime_tabular
    LIME_AVAILABLE = True
except ImportError:
    LIME_AVAILABLE = False

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import matplotlib.colors as mcolors
    MPL_AVAILABLE = True
except ImportError:
    MPL_AVAILABLE = False


def _fig_to_base64(fig) -> str:
    """Convert matplotlib figure to base64 PNG string."""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight', dpi=100, facecolor='#1a2332')
    buf.seek(0)
    img_bytes = buf.read()
    buf.close()
    plt.close(fig)
    return base64.b64encode(img_bytes).decode('utf-8')


def run_shap(model, X_test: np.ndarray, feature_cols: list, label_names: list, model_name: str):
    """
    Compute SHAP values for a trained model.

    Returns:
        shap_result (dict): SHAP values and base64 plot
    """
    if not SHAP_AVAILABLE:
        return {'error': 'SHAP not available', 'feature_importance': []}

    shap_result = {}
    sample_size = min(100, X_test.shape[0])
    X_sample = X_test[:sample_size]

    try:
        # Try TreeExplainer for tree-based models
        if 'Forest' in model_name or 'XGBoost' in model_name or 'forest' in model_name.lower():
            explainer = shap.TreeExplainer(model)
            shap_values = explainer.shap_values(X_sample)
        else:
            # KernelExplainer for neural nets (slower, use smaller sample)
            background = shap.kmeans(X_sample, min(10, sample_size))
            explainer = shap.KernelExplainer(model.predict_proba, background)
            X_lime_sample = X_sample[:20]
            shap_values = explainer.shap_values(X_lime_sample)
            X_sample = X_lime_sample

        # Handle multiclass shap_values (list of arrays)
        if isinstance(shap_values, list):
            # Sum absolute values across classes
            shap_abs = np.mean([np.abs(sv) for sv in shap_values], axis=0)
        else:
            shap_abs = np.abs(shap_values)

        # Mean absolute SHAP value per feature
        mean_shap = np.mean(shap_abs, axis=0)
        feature_importance = [
            {'feature': f, 'importance': round(float(v), 6)}
            for f, v in zip(feature_cols, mean_shap)
        ]
        feature_importance.sort(key=lambda x: x['importance'], reverse=True)
        shap_result['feature_importance'] = feature_importance[:20]

        # Generate bar chart
        if MPL_AVAILABLE:
            top_n = 15
            top_feats = feature_importance[:top_n]
            names = [f['feature'] for f in top_feats]
            vals = [f['importance'] for f in top_feats]

            fig, ax = plt.subplots(figsize=(10, 6))
            fig.patch.set_facecolor('#1a2332')
            ax.set_facecolor('#1e2d42')

            colors = ['#00d4aa' if v >= max(vals) * 0.5 else '#0d6efd' for v in vals]
            bars = ax.barh(names[::-1], vals[::-1], color=colors[::-1], edgecolor='none')
            ax.set_xlabel('Mean |SHAP value|', color='white', fontsize=11)
            ax.set_title(f'SHAP Feature Importance — {model_name}', color='white', fontsize=13, fontweight='bold')
            ax.tick_params(colors='white', labelsize=9)
            ax.spines['bottom'].set_color('#334155')
            ax.spines['left'].set_color('#334155')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)

            shap_result['plot_base64'] = _fig_to_base64(fig)

        shap_result['status'] = 'success'

    except Exception as e:
        shap_result['error'] = str(e)
        shap_result['status'] = 'error'
        shap_result['feature_importance'] = _fallback_feature_importance(model, feature_cols)

    return shap_result


def run_lime(model, X_test: np.ndarray, feature_cols: list, label_names: list, model_name: str):
    """
    Run LIME explanations for a few sample predictions.

    Returns:
        lime_result (dict): LIME explanations and plots
    """
    if not LIME_AVAILABLE:
        return {'error': 'LIME not available', 'explanations': []}

    lime_result = {'explanations': [], 'status': 'success'}
    num_samples = min(5, X_test.shape[0])

    try:
        explainer = lime.lime_tabular.LimeTabularExplainer(
            training_data=X_test,
            feature_names=feature_cols,
            class_names=label_names if label_names else ['Class_0'],
            mode='classification',
            random_state=42
        )

        for i in range(num_samples):
            try:
                instance = X_test[i]
                if hasattr(model, 'predict_proba'):
                    predict_fn = model.predict_proba
                else:
                    def predict_fn(x):
                        preds = model.predict(x)
                        n_cls = len(label_names) if label_names else 2
                        result = np.zeros((len(preds), n_cls))
                        for j, p in enumerate(preds):
                            result[j, int(p)] = 1.0
                        return result

                exp = explainer.explain_instance(
                    instance, predict_fn,
                    num_features=10,
                    num_samples=300
                )
                predicted_class = model.predict(instance.reshape(1, -1))[0]
                class_name = label_names[int(predicted_class)] if label_names and int(predicted_class) < len(label_names) else str(predicted_class)

                lime_features = exp.as_list()
                lime_result['explanations'].append({
                    'sample_index': i,
                    'predicted_class': class_name,
                    'features': [
                        {'condition': cond, 'weight': round(float(weight), 6)}
                        for cond, weight in lime_features
                    ]
                })

            except Exception as e:
                lime_result['explanations'].append({
                    'sample_index': i,
                    'error': str(e)
                })

        # Generate LIME chart for first explanation
        if lime_result['explanations'] and MPL_AVAILABLE:
            first_exp = lime_result['explanations'][0]
            if 'features' in first_exp and first_exp['features']:
                feats = first_exp['features']
                conditions = [f['condition'][:30] for f in feats]
                weights = [f['weight'] for f in feats]

                fig, ax = plt.subplots(figsize=(10, 6))
                fig.patch.set_facecolor('#1a2332')
                ax.set_facecolor('#1e2d42')

                colors = ['#00d4aa' if w > 0 else '#dc3545' for w in weights]
                ax.barh(conditions[::-1], weights[::-1], color=colors[::-1], edgecolor='none')
                ax.axvline(x=0, color='white', linewidth=0.8, linestyle='--', alpha=0.5)
                ax.set_xlabel('Feature Weight', color='white', fontsize=11)
                ax.set_title(f'LIME Explanation — Sample 1 ({first_exp.get("predicted_class", "?")})',
                             color='white', fontsize=13, fontweight='bold')
                ax.tick_params(colors='white', labelsize=8)
                ax.spines['bottom'].set_color('#334155')
                ax.spines['left'].set_color('#334155')
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)

                lime_result['plot_base64'] = _fig_to_base64(fig)

    except Exception as e:
        lime_result['error'] = str(e)
        lime_result['status'] = 'error'

    return lime_result


def _fallback_feature_importance(model, feature_cols: list) -> list:
    """Use built-in feature_importances_ if SHAP fails."""
    if hasattr(model, 'feature_importances_'):
        fi = model.feature_importances_
        result = [
            {'feature': f, 'importance': round(float(v), 6)}
            for f, v in zip(feature_cols, fi)
        ]
        result.sort(key=lambda x: x['importance'], reverse=True)
        return result[:20]
    return [{'feature': f, 'importance': 0.0} for f in feature_cols[:20]]


def run_explainability(model, X_test: np.ndarray, feature_cols: list,
                       label_names: list, model_name: str):
    """
    Run both SHAP and LIME explanations.

    Returns:
        dict with shap and lime results
    """
    shap_result = run_shap(model, X_test, feature_cols, label_names, model_name)
    lime_result = run_lime(model, X_test, feature_cols, label_names, model_name)

    # Generate combined feature importance chart if SHAP failed
    if shap_result.get('status') != 'success' and MPL_AVAILABLE:
        fi = _fallback_feature_importance(model, feature_cols)
        if fi:
            top_n = 15
            top_feats = fi[:top_n]
            names = [f['feature'] for f in top_feats]
            vals = [f['importance'] for f in top_feats]

            fig, ax = plt.subplots(figsize=(10, 6))
            fig.patch.set_facecolor('#1a2332')
            ax.set_facecolor('#1e2d42')
            colors = ['#00d4aa' if v >= max(vals) * 0.5 else '#0d6efd' for v in vals]
            ax.barh(names[::-1], vals[::-1], color=colors[::-1], edgecolor='none')
            ax.set_xlabel('Feature Importance', color='white', fontsize=11)
            ax.set_title(f'Feature Importance — {model_name}', color='white', fontsize=13, fontweight='bold')
            ax.tick_params(colors='white', labelsize=9)
            ax.spines['bottom'].set_color('#334155')
            ax.spines['left'].set_color('#334155')
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            shap_result['plot_base64'] = _fig_to_base64(fig)
            shap_result['feature_importance'] = fi

    return {
        'shap': shap_result,
        'lime': lime_result,
        'model_name': model_name
    }
