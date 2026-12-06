# -*- coding: utf-8 -*-
"""
AI-Powered IoT Traffic Analysis Platform
Flask + Jinja2 only — zero JavaScript, zero external CSS file.
All charts generated server-side with matplotlib.
All interactions via plain HTML form POSTs.
"""

import os
import pickle
import numpy as np
import pandas as pd
from datetime import datetime
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, send_file
)
from werkzeug.utils import secure_filename
import config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY
app.config['UPLOAD_FOLDER'] = config.UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = config.MAX_CONTENT_LENGTH  # 512MB

os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)
os.makedirs(config.TEMP_FOLDER, exist_ok=True)


# ── Helpers ──────────────────────────────────────────────────────────────────

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in config.ALLOWED_EXTENSIONS


def save_df(df, key):
    path = os.path.join(config.TEMP_FOLDER, f'{key}.parquet')
    df.to_parquet(path, index=False)
    return path


def load_df(key):
    path = os.path.join(config.TEMP_FOLDER, f'{key}.parquet')
    if not os.path.exists(path):
        raise FileNotFoundError(f'Data not found: {key}')
    return pd.read_parquet(path)


def save_obj(obj, key):
    path = os.path.join(config.TEMP_FOLDER, f'{key}.pkl')
    with open(path, 'wb') as f:
        pickle.dump(obj, f)
    return path


def load_obj(key):
    path = os.path.join(config.TEMP_FOLDER, f'{key}.pkl')
    if not os.path.exists(path):
        raise FileNotFoundError(f'Object not found: {key}')
    with open(path, 'rb') as f:
        return pickle.load(f)


def save_np(arr, key):
    path = os.path.join(config.TEMP_FOLDER, f'{key}.npy')
    np.save(path, arr)
    return path


def load_np(key):
    return np.load(
        os.path.join(config.TEMP_FOLDER, f'{key}.npy'),
        allow_pickle=True
    )


def mark_done(step):
    steps = session.get('completed_steps', [])
    if step not in steps:
        steps.append(step)
    session['completed_steps'] = steps


def is_done(step):
    return step in session.get('completed_steps', [])


# ── Context processor ─────────────────────────────────────────────────────────

@app.context_processor
def globals():
    from modules.alerts import get_unread_count
    return {
        'completed_steps': session.get('completed_steps', []),
        'unread_alerts': get_unread_count(),
        'now': datetime.now(),
    }


# ── Step 1 — Upload ───────────────────────────────────────────────────────────

@app.route('/')
def index():
    # List available CSVs from external folder
    external_files = []
    try:
        if os.path.exists(config.EXTERNAL_CSV_FOLDER):
            external_files = [
                f for f in os.listdir(config.EXTERNAL_CSV_FOLDER)
                if f.lower().endswith('.csv')
            ]
    except Exception:
        pass

    # List already-uploaded CSVs that look like IoT/attack datasets
    # (have >= 10 columns — filter out tiny files like brands.csv)
    uploaded_files = []
    try:
        for f in os.listdir(config.UPLOAD_FOLDER):
            if f.lower().endswith('.csv'):
                fpath = os.path.join(config.UPLOAD_FOLDER, f)
                try:
                    header = pd.read_csv(fpath, nrows=0)
                    if len(header.columns) >= 10:
                        size_kb = os.path.getsize(fpath) / 1024
                        uploaded_files.append({
                            'name': f,
                            'size': f'{size_kb:.0f} KB',
                            'cols': len(header.columns)
                        })
                except Exception:
                    pass
    except Exception:
        pass

    return render_template('index.html',
                           external_files=external_files,
                           uploaded_files=uploaded_files)


@app.route('/load-external', methods=['POST'])
def load_external():
    """Load a CSV directly from the external folder without uploading."""
    filename = request.form.get('filename', '').strip()
    if not filename or not filename.lower().endswith('.csv'):
        flash('Invalid file selected.', 'danger')
        return redirect(url_for('index'))

    filename = os.path.basename(filename)
    filepath = os.path.join(config.EXTERNAL_CSV_FOLDER, filename)

    if not os.path.exists(filepath):
        flash(f'File not found: {filepath}', 'danger')
        return redirect(url_for('index'))

    try:
        df = pd.read_csv(filepath, low_memory=False)
        save_df(df, 'raw')
        session['upload_filename'] = filename
        session['raw_shape'] = list(df.shape)
        mark_done(1)
        flash(f'Loaded "{filename}" — {df.shape[0]:,} rows, {df.shape[1]} columns.', 'success')
        return redirect(url_for('preprocessing_view'))
    except Exception as e:
        flash(f'Error reading CSV: {e}', 'danger')
        return redirect(url_for('index'))


@app.route('/combine-uploads', methods=['POST'])
def combine_uploads():
    """
    Combine all valid uploaded CSVs into one dataset.
    Label column is derived from each filename:
      DDoS-HTTP_Flood-.pcap.csv  →  DDoS
      SqlInjection.pcap.csv      →  SqlInjection
      BENIGN.csv                 →  BENIGN
    """
    import re

    def label_from_filename(fname):
        # Strip extensions and noise
        name = fname.replace('.pcap', '').replace('.csv', '')
        name = re.sub(r'[-_\.]+', ' ', name).strip()
        # Clean common suffixes
        for noise in [' pcap', ' csv', ' 1', ' 2', ' 3']:
            name = name.replace(noise, '')
        return name.strip() or 'Unknown'

    selected = request.form.getlist('selected_files')
    if not selected:
        flash('Select at least one file to combine.', 'warning')
        return redirect(url_for('index'))

    dfs = []
    for fname in selected:
        fname = os.path.basename(fname)  # prevent path traversal
        fpath = os.path.join(config.UPLOAD_FOLDER, fname)
        if not os.path.exists(fpath):
            continue
        try:
            df = pd.read_csv(fpath, low_memory=False)
            df['Label'] = label_from_filename(fname)
            dfs.append(df)
        except Exception as e:
            flash(f'Skipped {fname}: {e}', 'warning')

    if not dfs:
        flash('No valid files loaded.', 'danger')
        return redirect(url_for('index'))

    combined = pd.concat(dfs, ignore_index=True)
    save_df(combined, 'raw')
    session['upload_filename'] = f'{len(dfs)} files combined'
    session['raw_shape'] = list(combined.shape)
    mark_done(1)
    flash(
        f'Combined {len(dfs)} files → {combined.shape[0]:,} rows, {combined.shape[1]} columns. '
        f'Labels: {combined["Label"].unique().tolist()}',
        'success'
    )
    return redirect(url_for('preprocessing_view'))


@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        flash('No file selected.', 'danger')
        return redirect(url_for('index'))
    f = request.files['file']
    if not f.filename:
        flash('No file selected.', 'danger')
        return redirect(url_for('index'))
    if not allowed_file(f.filename):
        flash('Only CSV files allowed.', 'danger')
        return redirect(url_for('index'))

    filename = secure_filename(f.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    f.save(filepath)

    try:
        df = pd.read_csv(filepath, low_memory=False)
        save_df(df, 'raw')
        session['upload_filename'] = filename
        session['raw_shape'] = list(df.shape)
        mark_done(1)
        flash(f'Uploaded "{filename}" — {df.shape[0]} rows, {df.shape[1]} columns.', 'success')
        return redirect(url_for('preprocessing_view'))
    except Exception as e:
        flash(f'Error reading CSV: {e}', 'danger')
        return redirect(url_for('index'))


# ── Step 2 — Preprocessing ───────────────────────────────────────────────────

@app.route('/preprocessing')
def preprocessing_view():
    if not is_done(1):
        flash('Upload a CSV first.', 'warning')
        return redirect(url_for('index'))
    # Load stats from file — too large for session cookie
    stats = None
    if is_done(2):
        try:
            stats = load_obj('preprocessing_stats')
        except Exception:
            stats = session.get('preprocessing_summary')
    return render_template('preprocessing.html',
                           filename=session.get('upload_filename', ''),
                           raw_shape=session.get('raw_shape', [0, 0]),
                           stats=stats)


@app.route('/preprocess', methods=['POST'])
def preprocess():
    if not is_done(1):
        flash('Upload a CSV first.', 'warning')
        return redirect(url_for('index'))
    from modules.preprocessing import preprocess_dataframe
    try:
        df = load_df('raw')
        cleaned, stats = preprocess_dataframe(df)
        save_df(cleaned, 'preprocessed')
        # Save stats to file — too large for cookie
        save_obj(stats, 'preprocessing_stats')
        # Store only a tiny summary in session
        session['preprocessing_done'] = True
        session['preprocessing_summary'] = {
            'original_shape': stats.get('original_shape', [0,0]),
            'cleaned_shape':  stats.get('cleaned_shape',  [0,0]),
            'total_rows':     stats.get('total_rows', 0),
            'total_columns':  stats.get('total_columns', 0),
            'missing_after':  stats.get('missing_after', 0),
            'label_classes':  stats.get('label_classes', []),
            'label_column_used': stats.get('label_column_used', 'Label'),
            'steps':          stats.get('steps', []),
            'numeric_columns': stats.get('numeric_columns', []),
        }
        mark_done(2)
        flash(f'Preprocessing done — {stats["total_rows"]} rows cleaned.', 'success')
    except Exception as e:
        import traceback
        flash(f'Preprocessing error: {e}', 'danger')
        print(traceback.format_exc())
    return redirect(url_for('preprocessing_view'))


# ── Step 3 — Feature Engineering ─────────────────────────────────────────────

@app.route('/features')
def features_view():
    if not is_done(2):
        flash('Complete preprocessing first.', 'warning')
        return redirect(url_for('preprocessing_view'))
    feature_info = None
    if is_done(3):
        try:
            feature_info = load_obj('feature_info')
        except Exception:
            pass
    return render_template('features.html', feature_info=feature_info)


@app.route('/engineer-features', methods=['POST'])
def engineer_features():
    if not is_done(2):
        flash('Complete preprocessing first.', 'warning')
        return redirect(url_for('preprocessing_view'))
    from modules.feature_engineering import engineer_features as eng
    try:
        df = load_df('preprocessed')
        feature_df, info = eng(df)
        save_df(feature_df, 'features')
        # Save to file — not session (too large)
        save_obj(info, 'feature_info')
        session['feature_info_summary'] = {
            'total_features': info.get('total_features', 0),
            'total_rows':     info.get('total_rows', 0),
            'derived_features': info.get('derived_features', []),
            'scaling_method': info.get('scaling_method', 'StandardScaler'),
        }
        mark_done(3)
        flash(f'Feature engineering done — {info["total_features"]} features ready.', 'success')
    except Exception as e:
        import traceback
        flash(f'Feature engineering error: {e}', 'danger')
        print(traceback.format_exc())
    return redirect(url_for('features_view'))


# ── Step 4 — Threat Intelligence ──────────────────────────────────────────────

@app.route('/threat-intel')
def threat_intel_view():
    if not is_done(3):
        flash('Complete feature engineering first.', 'warning')
        return redirect(url_for('features_view'))
    from modules.chart_generator import mitre_coverage_chart
    threat_summary = {}
    try:
        threat_summary = load_obj('threat_summary')
    except Exception:
        pass
    mitre_chart = ''
    if threat_summary.get('tactic_counts'):
        mitre_chart = mitre_coverage_chart(threat_summary['tactic_counts'])
    return render_template('threat_intel.html',
                           threat_summary=threat_summary,
                           mitre_chart=mitre_chart)


@app.route('/threat-intel', methods=['POST'])
def threat_intel():
    if not is_done(3):
        flash('Complete feature engineering first.', 'warning')
        return redirect(url_for('features_view'))
    from modules.threat_intelligence import map_threats
    try:
        df = load_df('preprocessed')
        results, summary = map_threats(df)
        save_obj({'results': results[:500], 'summary': summary}, 'threat')
        save_obj(summary, 'threat_summary')
        mark_done(4)
        flash(f'MITRE mapping done — {summary["mitre_coverage"]} techniques identified.', 'success')
    except Exception as e:
        flash(f'Threat intel error: {e}', 'danger')
    return redirect(url_for('threat_intel_view'))


# ── Step 5 — ML Training ──────────────────────────────────────────────────────

@app.route('/ml-results')
def ml_results_view():
    if not is_done(3):
        flash('Complete feature engineering first.', 'warning')
        return redirect(url_for('features_view'))
    from modules.chart_generator import model_comparison_chart, pred_distribution_chart
    ml_results  = {}
    model_chart = ''
    pred_chart  = ''
    if is_done(5):
        try:
            ml_results = load_obj('ml_results')
            model_chart = model_comparison_chart(
                ml_results.get('results', {}),
                ml_results.get('best_model_name', '')
            )
            pred_chart = pred_distribution_chart(
                ml_results.get('pred_distribution', {})
            )
        except Exception:
            pass
    return render_template('ml_results.html',
                           ml_results=ml_results,
                           model_chart=model_chart,
                           pred_chart=pred_chart)


@app.route('/train-models', methods=['POST'])
def train_models():
    if not is_done(3):
        flash('Complete feature engineering first.', 'warning')
        return redirect(url_for('features_view'))
    from modules.ml_engine import train_models as do_train
    from modules.threat_intelligence import map_threats
    try:
        df = load_df('features')
        result = do_train(df)

        save_obj(result['models'], 'models')
        save_np(result['X_test'], 'X_test')
        save_np(result['y_test'], 'y_test')

        ml_results = {
            'results':           result['results'],
            'best_model_name':   result['best_model_name'],
            'feature_cols':      result['feature_cols'],
            'label_names':       result['label_names'],
            'pred_distribution': result['pred_distribution'],
            'full_predictions':  result['full_predictions'],
            'full_probabilities':result['full_probabilities'],
            'train_size':        result['train_size'],
            'test_size':         result['test_size'],
            'n_classes':         result['n_classes'],
        }
        # Save to file — NOT session (too large)
        save_obj(ml_results, 'ml_results')
        # Tiny summary only in session
        session['ml_summary'] = {
            'best_model_name':   result['best_model_name'],
            'pred_distribution': result['pred_distribution'],
            'train_size':        result['train_size'],
            'test_size':         result['test_size'],
        }

        pre_df = load_df('preprocessed')
        _, threat_summary = map_threats(
            pre_df,
            predictions=result['full_predictions'],
            probabilities=result['full_probabilities']
        )
        # Save threat summary to file too
        save_obj({'results': [], 'summary': threat_summary}, 'threat')
        save_obj(threat_summary, 'threat_summary')
        session['threat_summary_mini'] = {
            'total_flows':      threat_summary.get('total_flows', 0),
            'attack_count':     threat_summary.get('attack_count', 0),
            'benign_count':     threat_summary.get('benign_count', 0),
            'attack_percentage':threat_summary.get('attack_percentage', 0),
            'benign_percentage':threat_summary.get('benign_percentage', 0),
            'mitre_coverage':   threat_summary.get('mitre_coverage', 0),
        }

        mark_done(5)
        flash(f'Training complete! Best model: {result["best_model_name"]}', 'success')
    except Exception as e:
        import traceback
        flash(f'Training error: {e}', 'danger')
        print(traceback.format_exc())
    return redirect(url_for('ml_results_view'))


# ── Step 6 — Explainability ───────────────────────────────────────────────────

@app.route('/explainability')
def explainability_view():
    if not is_done(5):
        flash('Train models first.', 'warning')
        return redirect(url_for('ml_results_view'))
    from modules.chart_generator import feature_importance_chart
    exp = {}
    if is_done(6):
        try:
            exp = load_obj('explainability')
        except Exception:
            pass
    fi_chart = ''
    if exp.get('shap_feature_importance'):
        fi_chart = feature_importance_chart(
            exp['shap_feature_importance'],
            f'SHAP Feature Importance — {exp.get("model_name","")}'
        )
    return render_template('explainability.html', explainability=exp, fi_chart=fi_chart)


@app.route('/explain', methods=['POST'])
def explain():
    if not is_done(5):
        flash('Train models first.', 'warning')
        return redirect(url_for('ml_results_view'))
    from modules.explainability import run_explainability
    try:
        ml        = load_obj('ml_results')
        mdls      = load_obj('models')
        Xt        = load_np('X_test')
        best_name = ml.get('best_model_name', 'Random Forest')
        best_model = mdls.get(best_name)
        if best_model is None:
            flash('Best model not found.', 'danger')
            return redirect(url_for('explainability_view'))

        result = run_explainability(
            best_model, Xt,
            ml.get('feature_cols', []),
            ml.get('label_names', []),
            best_name
        )
        exp = {
            'shap_feature_importance': result['shap'].get('feature_importance', []),
            'shap_status':  result['shap'].get('status', 'error'),
            'shap_error':   result['shap'].get('error', ''),
            'shap_plot':    result['shap'].get('plot_base64', ''),
            'lime_explanations': result['lime'].get('explanations', []),
            'lime_status':  result['lime'].get('status', 'error'),
            'lime_plot':    result['lime'].get('plot_base64', ''),
            'model_name':   best_name,
        }
        save_obj(exp, 'explainability')
        mark_done(6)
        flash('Explainability analysis complete!', 'success')
    except Exception as e:
        import traceback
        flash(f'Explainability error: {e}', 'danger')
        print(traceback.format_exc())
    return redirect(url_for('explainability_view'))


# ── Step 7 — Log Analysis ─────────────────────────────────────────────────────

@app.route('/logs')
def logs_view():
    if not is_done(5):
        flash('Train models first.', 'warning')
        return redirect(url_for('ml_results_view'))
    from modules.log_analysis import generate_log_entries, get_log_summary
    try:
        pre_df = load_df('preprocessed')
        ml     = load_obj('ml_results')
        threat = load_obj('threat')

        entries = generate_log_entries(
            pre_df,
            ml.get('full_predictions', []),
            ml.get('full_probabilities', []),
            threat.get('results', [])
        )
        summary = get_log_summary(entries)
        save_obj({'entries': entries, 'summary': summary}, 'logs')
        session['log_summary'] = summary
        mark_done(7)

        page     = request.args.get('page', 1, type=int)
        per_page = 50
        start    = (page - 1) * per_page
        paginated = entries[start:start + per_page]
        total_pages = max(1, (len(entries) + per_page - 1) // per_page)

        return render_template('logs.html',
                               log_entries=paginated,
                               log_summary=summary,
                               page=page,
                               total_pages=total_pages,
                               total_entries=len(entries))
    except Exception as e:
        flash(f'Log error: {e}', 'danger')
        return render_template('logs.html',
                               log_entries=[], log_summary={},
                               page=1, total_pages=1, total_entries=0)


# ── Step 8 — Alerts ───────────────────────────────────────────────────────────

@app.route('/alerts')
def alerts_view():
    from modules.alerts import get_alert_history, get_unread_count
    return render_template('alerts.html',
                           alerts=get_alert_history(),
                           unread_count=get_unread_count())


@app.route('/send-alert', methods=['POST'])
def send_alert():
    from modules.alerts import (process_threat_alerts,
                                 create_dashboard_alert, send_email_alert)
    recipient  = request.form.get('email', '').strip()
    alert_type = request.form.get('type', 'threat')

    try:
        if alert_type == 'test':
            result = send_email_alert(
                recipient=recipient,
                subject='[Test] IoT Traffic Analyzer Alert',
                body='Test alert from AI-Powered IoT Traffic Analysis Platform.',
                smtp_host=config.EMAIL_HOST,
                smtp_port=config.EMAIL_PORT,
                smtp_user=config.EMAIL_USER,
                smtp_pass=config.EMAIL_PASS,
            )
            create_dashboard_alert(
                'test', 'Test Alert Sent',
                result['message'], 'Info'
            )
            flash(result['message'], 'success' if result['success'] else 'warning')
        else:
            threat_summary = {}
            try:
                threat_summary = load_obj('threat_summary')
            except Exception:
                pass
            result = process_threat_alerts(
                summary=threat_summary,
                recipient=recipient,
                smtp_config={
                    'host': config.EMAIL_HOST,
                    'port': config.EMAIL_PORT,
                    'user': config.EMAIL_USER,
                    'pass': config.EMAIL_PASS,
                }
            )
            mark_done(8)
            flash(f'{result["alerts_sent"]} alert(s) processed.', 'success')
    except Exception as e:
        flash(f'Alert error: {e}', 'danger')
    return redirect(url_for('alerts_view'))


# ── Step 9 — Dashboard ────────────────────────────────────────────────────────

@app.route('/dashboard')
def dashboard():
    from modules.alerts import get_alert_history
    from modules.chart_generator import (
        attack_trend_chart, pred_distribution_chart,
        protocol_chart, mitre_coverage_chart,
        radar_chart, severity_chart
    )
    # Load everything from files — nothing from session
    ml     = {}
    threat = {}
    try:
        ml = load_obj('ml_results')
    except Exception:
        pass
    try:
        threat = load_obj('threat_summary')
    except Exception:
        pass

    pred_d = ml.get('pred_distribution', {})
    total  = threat.get('total_flows', sum(pred_d.values()) if pred_d else 0)

    charts = {}
    if ml.get('results'):
        charts['model']    = radar_chart(ml['results'], ml.get('best_model_name', ''))
        charts['pred']     = pred_distribution_chart(pred_d)
        charts['trend']    = attack_trend_chart(pred_d, total)
        charts['protocol'] = protocol_chart(pred_d)
    if threat.get('tactic_counts'):
        charts['mitre']    = mitre_coverage_chart(threat['tactic_counts'])
    if threat.get('severity_counts'):
        charts['severity'] = severity_chart(threat['severity_counts'])

    mark_done(9)
    return render_template('dashboard.html',
                           ml_results=ml,
                           threat_summary=threat,
                           alerts=get_alert_history()[:5],
                           charts=charts)


# ── Step 10 — Report ──────────────────────────────────────────────────────────

@app.route('/report')
def report_view():
    ml     = {}
    threat = {}
    try:
        ml = load_obj('ml_results')
    except Exception:
        pass
    try:
        threat = load_obj('threat_summary')
    except Exception:
        pass
    return render_template('report.html', ml_results=ml, threat_summary=threat)


@app.route('/generate-report', methods=['POST'])
def generate_report():
    from modules.report_generator import generate_pdf_report
    from modules.alerts import get_alert_history
    try:
        ml     = {}
        threat = {}
        pre_stats  = {}
        feat_info  = {}
        try:
            ml         = load_obj('ml_results')
            threat     = load_obj('threat_summary')
            pre_stats  = load_obj('preprocessing_stats')
            feat_info  = load_obj('feature_info')
        except Exception:
            pass

        log_entries = []
        try:
            log_entries = load_obj('logs').get('entries', [])[:100]
        except Exception:
            pass

        pdf_bytes = generate_pdf_report(
            preprocessing_stats=pre_stats,
            feature_info=feat_info,
            ml_results=ml,
            threat_summary=threat,
            log_entries=log_entries,
            alert_history=get_alert_history()[:20],
        )
        report_path = os.path.join(config.TEMP_FOLDER, 'report.pdf')
        with open(report_path, 'wb') as f:
            f.write(pdf_bytes)
        session['report_path'] = report_path
        mark_done(10)
        flash('PDF report generated successfully!', 'success')
    except Exception as e:
        import traceback
        flash(f'Report error: {e}', 'danger')
        print(traceback.format_exc())
    return redirect(url_for('report_view'))


@app.route('/download-report')
def download_report():
    path = session.get('report_path',
                       os.path.join(config.TEMP_FOLDER, 'report.pdf'))
    if not os.path.exists(path):
        flash('Generate a report first.', 'warning')
        return redirect(url_for('report_view'))
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    return send_file(path, mimetype='application/pdf',
                     as_attachment=True,
                     download_name=f'iot_security_report_{ts}.pdf')


@app.route('/download-sample')
def download_sample():
    p = os.path.join('sample_data', 'sample_iot_traffic.csv')
    if not os.path.exists(p):
        flash('Sample data not found.', 'danger')
        return redirect(url_for('index'))
    return send_file(p, mimetype='text/csv',
                     as_attachment=True,
                     download_name='sample_iot_traffic.csv')


@app.route('/debug-columns')
def debug_columns():
    """Quick debug — shows columns in each saved dataframe."""
    out = {}
    for key in ['raw', 'preprocessed', 'features']:
        try:
            df = load_df(key)
            out[key] = {
                'columns': list(df.columns),
                'shape': list(df.shape),
                'has_label': 'Label' in df.columns,
                'has_label_encoded': 'Label_Encoded' in df.columns,
            }
        except Exception as e:
            out[key] = {'error': str(e)}
    from flask import jsonify
    return jsonify(out)


@app.route('/reset')
def reset_session():
    session.clear()
    flash('Pipeline reset.', 'info')
    return redirect(url_for('index'))


# ── Error handlers ────────────────────────────────────────────────────────────

@app.errorhandler(413)
def too_large(e):
    flash('File too large (max 16 MB).', 'danger')
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=config.DEBUG, host='0.0.0.0', port=5000)
