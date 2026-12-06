# 🔒 AI-Powered IoT Traffic Analysis Platform

A full-stack security analysis platform that uses machine learning to detect threats in IoT network traffic, map them to MITRE ATT&CK techniques, and generate comprehensive PDF reports.

## 🚀 Features

- **10-Step Analysis Pipeline** — Upload → Preprocess → Feature Engineer → MITRE Map → Train Models → Explain → Log → Alert → Dashboard → Report
- **4 ML Models** — Random Forest, XGBoost, MLP (LSTM-like), MLP (Transformer-like)
- **MITRE ATT&CK Mapping** — Automatic threat-to-technique mapping with descriptions and mitigations
- **SHAP & LIME** — Model explainability for both global and local interpretations
- **PDF Reports** — Professional security reports via ReportLab
- **Email Alerts** — SMTP-based alert system (configurable)
- **Dark Navy UI** — Professional dark theme with Chart.js visualizations

## 📦 Installation

```bash
# 1. Navigate to project directory
cd iot-traffic-analyzer

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

Then open http://localhost:5000 in your browser.

## 📁 Project Structure

```
iot-traffic-analyzer/
├── app.py                      # Flask main application
├── config.py                   # Configuration settings
├── requirements.txt
├── generate_sample.py          # Sample data generator
├── modules/
│   ├── preprocessing.py        # Step 2: Data cleaning
│   ├── feature_engineering.py  # Step 3: Feature derivation & scaling
│   ├── threat_intelligence.py  # Step 4: MITRE ATT&CK mapping
│   ├── ml_engine.py            # Step 5: ML model training
│   ├── explainability.py       # Step 6: SHAP & LIME
│   ├── log_analysis.py         # Step 7: Structured threat logs
│   ├── alerts.py               # Step 8: Email & dashboard alerts
│   ├── report_generator.py     # Step 10: PDF generation
│   └── mitre_data.py           # MITRE ATT&CK data dictionary
├── templates/                  # Jinja2 HTML templates
├── static/
│   ├── css/style.css
│   └── js/
│       ├── main.js             # Core JS: upload, AJAX, pipeline
│       ├── dashboard.js        # Dashboard polling & updates
│       └── charts.js           # Chart.js components
└── sample_data/
    └── sample_iot_traffic.csv  # 250-row sample dataset
```

## 📊 Dataset Format

The platform expects a CSV with these columns (extras are handled automatically):

| Column | Description |
|--------|-------------|
| Flow Duration | Flow duration in microseconds |
| Total Fwd Packets | Count of forward packets |
| Total Backward Packets | Count of backward packets |
| Flow Bytes/s | Bytes per second |
| Flow Packets/s | Packets per second |
| Fwd/Bwd Packet Length Mean | Average packet sizes |
| Flow IAT Mean/Std/Max/Min | Inter-arrival time stats |
| Fwd/Bwd IAT Total | Total inter-arrival times |
| **Label** | Attack type: BENIGN, DDoS, PortScan, Bot, etc. |

## 🤖 ML Models

| Model | Description |
|-------|-------------|
| Random Forest | 100 trees, max_depth=15 |
| XGBoost | 100 estimators, lr=0.1, max_depth=6 |
| Neural Net (LSTM-like) | MLP: 128→64→32, ReLU, Adam |
| Neural Net (Transformer-like) | MLP: 256→128→64→32, Tanh, alpha=0.001 |

## 🎯 MITRE ATT&CK Mappings

| Attack | Technique | Tactic |
|--------|-----------|--------|
| DDoS | T1498 — Network DoS | Impact |
| PortScan | T1046 — Network Service Discovery | Discovery |
| Bot | T1583 — Acquire Infrastructure | Resource Dev. |
| BruteForce | T1110 — Brute Force | Credential Access |
| Infiltration | T1071 — Application Layer Protocol | Command & Control |
| Web Attack | T1190 — Exploit Public-Facing App | Initial Access |
| DoS | T1499 — Endpoint DoS | Impact |

## 📧 Email Alert Setup

1. Open `config.py`
2. Set `EMAIL_USER` to your Gmail address
3. Set `EMAIL_PASS` to your Gmail App Password
4. Configure recipient on the Alerts page

## 🔧 Configuration

Edit `config.py`:

```python
SECRET_KEY = 'your-secret-key'
UPLOAD_FOLDER = 'static/uploads'
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USER = 'you@gmail.com'
EMAIL_PASS = 'app-password'
```

## 📖 Usage

1. **Upload** a CSV file (or use the sample dataset)
2. **Preprocess** — click "Run Preprocessing" to clean the data
3. **Feature Engineering** — click to derive new features and scale
4. **Threat Intel** — map labels to MITRE ATT&CK techniques
5. **Train Models** — train all 4 classifiers (~30-90 seconds)
6. **Explainability** — run SHAP & LIME analysis
7. **Logs** — browse the structured threat log
8. **Alerts** — send email notification about threats
9. **Dashboard** — view comprehensive charts and summaries
10. **Report** — generate and download the PDF report

## 📄 License

MIT License — Free for educational and commercial use.
