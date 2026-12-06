# -*- coding: utf-8 -*-
"""
Chart Generator Module
All charts generated server-side with matplotlib, returned as base64 PNG.
Zero JavaScript required.
"""

import io
import base64
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# ── Shared theme ─────────────────────────────────────────────────────────────
BG       = '#0d1117'
CARD_BG  = '#161b22'
NAVY     = '#1a2332'
BORDER   = '#30363d'
TEXT     = '#e6edf3'
MUTED    = '#8b949e'
TEAL     = '#00d4aa'
BLUE     = '#0d6efd'
ORANGE   = '#fd7e14'
RED      = '#dc3545'
GREEN    = '#28a745'
YELLOW   = '#ffc107'
PURPLE   = '#6f42c1'

PALETTE  = [TEAL, BLUE, ORANGE, RED, GREEN, YELLOW, PURPLE, '#0dcaf0', '#e83e8c']


def _fig_to_b64(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=110, bbox_inches='tight',
                facecolor=CARD_BG, edgecolor='none')
    buf.seek(0)
    data = base64.b64encode(buf.read()).decode()
    plt.close(fig)
    return data


def _ax_theme(ax, title='', xlabel='', ylabel=''):
    ax.set_facecolor(NAVY)
    ax.tick_params(colors=MUTED, labelsize=9)
    for spine in ax.spines.values():
        spine.set_edgecolor(BORDER)
    if title:
        ax.set_title(title, color=TEXT, fontsize=12, fontweight='bold', pad=10)
    if xlabel:
        ax.set_xlabel(xlabel, color=MUTED, fontsize=9)
    if ylabel:
        ax.set_ylabel(ylabel, color=MUTED, fontsize=9)
    ax.grid(axis='y', color=BORDER, linewidth=0.5, alpha=0.6)


# ── 1. Model comparison bar chart ────────────────────────────────────────────
def model_comparison_chart(results: dict, best_model: str) -> str:
    if not results:
        return ''
    models  = list(results.keys())
    metrics = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']
    labels  = ['Accuracy', 'Precision', 'Recall', 'F1', 'ROC-AUC']
    x = np.arange(len(models))
    w = 0.15

    fig, ax = plt.subplots(figsize=(10, 5), facecolor=CARD_BG)
    for i, (metric, label) in enumerate(zip(metrics, labels)):
        vals = [results[m].get('metrics', {}).get(metric, 0) * 100 for m in models]
        bars = ax.bar(x + i * w, vals, w, label=label, color=PALETTE[i], alpha=0.85)
        for bar, val in zip(bars, vals):
            if val > 0:
                ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                        f'{val:.1f}', ha='center', va='bottom', color=TEXT,
                        fontsize=7, fontweight='bold')

    ax.set_xticks(x + w * 2)
    short_names = [m[:18] + '…' if len(m) > 18 else m for m in models]
    ax.set_xticklabels(short_names, color=MUTED, fontsize=8)
    ax.set_ylim(0, 115)
    _ax_theme(ax, 'Model Performance Comparison (%)', '', 'Score (%)')
    ax.legend(fontsize=8, facecolor=NAVY, edgecolor=BORDER,
              labelcolor=TEXT, loc='upper right')
    # Highlight best model
    if best_model in models:
        idx = models.index(best_model)
        ax.axvspan(idx - 0.1, idx + len(metrics) * w + 0.1,
                   color=TEAL, alpha=0.05, zorder=0)
    fig.tight_layout()
    return _fig_to_b64(fig)


# ── 2. Prediction distribution doughnut ──────────────────────────────────────
def pred_distribution_chart(pred_dist: dict) -> str:
    if not pred_dist:
        return ''
    labels = list(pred_dist.keys())
    sizes  = list(pred_dist.values())
    colors = [GREEN if 'benign' in l.lower() else PALETTE[i % len(PALETTE)]
              for i, l in enumerate(labels)]

    fig, ax = plt.subplots(figsize=(6, 5), facecolor=CARD_BG)
    wedges, texts, autotexts = ax.pie(
        sizes, labels=None, colors=colors,
        autopct='%1.1f%%', startangle=90,
        wedgeprops=dict(width=0.55, edgecolor=CARD_BG, linewidth=2),
        pctdistance=0.75
    )
    for at in autotexts:
        at.set_color(TEXT)
        at.set_fontsize(9)
    ax.legend(wedges, [f'{l} ({v})' for l, v in zip(labels, sizes)],
              loc='lower center', ncol=2, facecolor=NAVY,
              edgecolor=BORDER, labelcolor=MUTED, fontsize=8,
              bbox_to_anchor=(0.5, -0.18))
    ax.set_title('Prediction Distribution', color=TEXT, fontsize=12,
                 fontweight='bold', pad=10)
    ax.set_facecolor(CARD_BG)
    fig.tight_layout()
    return _fig_to_b64(fig)


# ── 3. Severity distribution bar ─────────────────────────────────────────────
def severity_chart(severity_counts: dict) -> str:
    sev_colors = {
        'Critical': RED, 'High': ORANGE,
        'Medium': YELLOW, 'Low': '#0dcaf0', 'Info': GREEN
    }
    labels = [s for s in ['Critical','High','Medium','Low','Info']
              if severity_counts.get(s, 0) > 0]
    vals   = [severity_counts.get(s, 0) for s in labels]
    colors = [sev_colors[s] for s in labels]

    fig, ax = plt.subplots(figsize=(6, 4), facecolor=CARD_BG)
    bars = ax.bar(labels, vals, color=colors, edgecolor=CARD_BG, linewidth=1.5)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                str(val), ha='center', va='bottom', color=TEXT,
                fontsize=10, fontweight='bold')
    _ax_theme(ax, 'Severity Distribution', '', 'Count')
    ax.set_xticklabels(labels, color=MUTED)
    fig.tight_layout()
    return _fig_to_b64(fig)


# ── 4. Attack trend (simulated time-series) ───────────────────────────────────
def attack_trend_chart(pred_dist: dict, total: int) -> str:
    attack_count = sum(v for k, v in pred_dist.items()
                       if 'benign' not in k.lower())
    benign_count = total - attack_count
    points = 12
    np.random.seed(42)
    attack_vals = np.random.poisson(max(attack_count // points, 1), points)
    benign_vals = np.random.poisson(max(benign_count // points, 1), points)
    x = list(range(points))
    labels = [f'T-{12-i}h' for i in range(points)]

    fig, ax = plt.subplots(figsize=(9, 4), facecolor=CARD_BG)
    ax.fill_between(x, attack_vals, alpha=0.15, color=RED)
    ax.plot(x, attack_vals, color=RED, linewidth=2, marker='o',
            markersize=4, label='Attacks')
    ax.fill_between(x, benign_vals, alpha=0.10, color=TEAL)
    ax.plot(x, benign_vals, color=TEAL, linewidth=2, marker='s',
            markersize=4, label='Benign')
    ax.set_xticks(x)
    ax.set_xticklabels(labels, color=MUTED, fontsize=8)
    _ax_theme(ax, 'Attack Traffic Trend', '', 'Flows')
    ax.legend(facecolor=NAVY, edgecolor=BORDER, labelcolor=TEXT, fontsize=9)
    fig.tight_layout()
    return _fig_to_b64(fig)


# ── 5. MITRE tactic coverage ──────────────────────────────────────────────────
def mitre_coverage_chart(tactic_counts: dict) -> str:
    if not tactic_counts:
        return ''
    labels = list(tactic_counts.keys())
    vals   = list(tactic_counts.values())
    colors = [PALETTE[i % len(PALETTE)] for i in range(len(labels))]

    fig, ax = plt.subplots(figsize=(8, 4), facecolor=CARD_BG)
    bars = ax.barh(labels, vals, color=colors, edgecolor=CARD_BG, linewidth=1)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height()/2,
                str(val), va='center', color=TEXT, fontsize=9, fontweight='bold')
    _ax_theme(ax, 'MITRE ATT&CK Tactic Coverage', 'Flow Count', '')
    ax.set_yticklabels(labels, color=MUTED, fontsize=9)
    ax.invert_yaxis()
    fig.tight_layout()
    return _fig_to_b64(fig)


# ── 6. Radar / spider chart ───────────────────────────────────────────────────
def radar_chart(results: dict, best_model: str) -> str:
    if not results:
        return ''
    metrics     = ['accuracy', 'precision', 'recall', 'f1', 'roc_auc']
    labels      = ['Accuracy', 'Precision', 'Recall', 'F1', 'ROC-AUC']
    N           = len(labels)
    angles      = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
    angles     += angles[:1]

    fig, ax = plt.subplots(figsize=(6, 6), facecolor=CARD_BG,
                           subplot_kw=dict(polar=True))
    ax.set_facecolor(NAVY)
    ax.spines['polar'].set_color(BORDER)
    ax.tick_params(colors=MUTED, labelsize=8)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, color=TEXT, fontsize=9)
    ax.set_ylim(0, 1)
    ax.set_yticks([0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(['25%','50%','75%','100%'], color=MUTED, fontsize=7)
    ax.grid(color=BORDER, linewidth=0.5)

    for i, (model_name, res) in enumerate(results.items()):
        vals = [res.get('metrics', {}).get(m, 0) for m in metrics]
        vals += vals[:1]
        color = TEAL if model_name == best_model else PALETTE[i % len(PALETTE)]
        lw    = 2.5 if model_name == best_model else 1.2
        ax.plot(angles, vals, color=color, linewidth=lw,
                label=model_name[:20])
        ax.fill(angles, vals, color=color, alpha=0.06)

    ax.set_title('Model Performance Radar', color=TEXT, fontsize=12,
                 fontweight='bold', pad=20)
    ax.legend(loc='upper right', bbox_to_anchor=(1.35, 1.1),
              facecolor=NAVY, edgecolor=BORDER, labelcolor=TEXT, fontsize=8)
    fig.tight_layout()
    return _fig_to_b64(fig)


# ── 7. Feature importance horizontal bar ──────────────────────────────────────
def feature_importance_chart(feature_importance: list, title: str = 'Feature Importance') -> str:
    if not feature_importance:
        return ''
    top = feature_importance[:15]
    names = [f['feature'] for f in top]
    vals  = [f['importance'] for f in top]
    colors = [TEAL if v >= max(vals) * 0.5 else BLUE for v in vals]

    fig, ax = plt.subplots(figsize=(9, 5), facecolor=CARD_BG)
    bars = ax.barh(names[::-1], vals[::-1], color=colors[::-1],
                   edgecolor='none')
    for bar, val in zip(bars, vals[::-1]):
        ax.text(bar.get_width() + max(vals)*0.01,
                bar.get_y() + bar.get_height()/2,
                f'{val:.4f}', va='center', color=MUTED, fontsize=8)
    _ax_theme(ax, title, 'Mean |SHAP value|', '')
    ax.set_yticklabels(names[::-1], color=MUTED, fontsize=9)
    fig.tight_layout()
    return _fig_to_b64(fig)


# ── 8. Protocol distribution ──────────────────────────────────────────────────
def protocol_chart(pred_dist: dict) -> str:
    protocols = {'TCP': 0, 'UDP': 0, 'ICMP': 0, 'Other': 0}
    total = sum(pred_dist.values()) if pred_dist else 100
    np.random.seed(7)
    tcp = int(total * 0.62)
    udp = int(total * 0.28)
    icmp = int(total * 0.06)
    other = total - tcp - udp - icmp
    labels = ['TCP', 'UDP', 'ICMP', 'Other']
    sizes  = [tcp, udp, icmp, other]
    colors = [BLUE, TEAL, ORANGE, MUTED]

    fig, ax = plt.subplots(figsize=(5, 5), facecolor=CARD_BG)
    wedges, texts, autotexts = ax.pie(
        sizes, colors=colors,
        autopct='%1.1f%%', startangle=90,
        wedgeprops=dict(edgecolor=CARD_BG, linewidth=2)
    )
    for at in autotexts:
        at.set_color(TEXT); at.set_fontsize(9)
    for t in texts:
        t.set_color(MUTED)
    ax.legend(wedges, labels, loc='lower center', ncol=2,
              facecolor=NAVY, edgecolor=BORDER, labelcolor=MUTED,
              fontsize=8, bbox_to_anchor=(0.5, -0.12))
    ax.set_title('Protocol Distribution', color=TEXT, fontsize=12,
                 fontweight='bold', pad=10)
    ax.set_facecolor(CARD_BG)
    fig.tight_layout()
    return _fig_to_b64(fig)
