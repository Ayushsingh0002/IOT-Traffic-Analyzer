"""
Script to generate realistic sample IoT traffic CSV data.
Run: python generate_sample.py
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)

N = 250
LABELS = {
    'BENIGN': 100,
    'DDoS': 40,
    'PortScan': 35,
    'Bot': 25,
    'Infiltration': 15,
    'Web Attack': 20,
    'DoS': 15,
}

rows = []
flow_id = 1

src_ips = ['192.168.1.' + str(i) for i in range(1, 20)]
dst_ips = ['10.0.0.' + str(i) for i in range(1, 10)] + ['203.0.113.' + str(i) for i in range(1, 5)]

for label, count in LABELS.items():
    for _ in range(count):
        is_attack = label != 'BENIGN'

        if label == 'DDoS':
            fwd_pkts = np.random.randint(500, 5000)
            bwd_pkts = np.random.randint(1, 50)
            duration = np.random.uniform(100000, 5000000)
            fwd_len = fwd_pkts * np.random.uniform(50, 200)
            bwd_len = bwd_pkts * np.random.uniform(20, 100)
            flow_bytes_s = (fwd_len + bwd_len) / (duration / 1e6 + 1e-9)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-9)
            dst_port = np.random.choice([80, 443, 8080])
        elif label == 'PortScan':
            fwd_pkts = np.random.randint(1, 10)
            bwd_pkts = np.random.randint(0, 3)
            duration = np.random.uniform(10, 5000)
            fwd_len = fwd_pkts * np.random.uniform(20, 60)
            bwd_len = bwd_pkts * np.random.uniform(20, 60)
            flow_bytes_s = (fwd_len + bwd_len) / (duration / 1e6 + 1e-9)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-9)
            dst_port = np.random.randint(1, 1024)
        elif label == 'Bot':
            fwd_pkts = np.random.randint(10, 200)
            bwd_pkts = np.random.randint(10, 200)
            duration = np.random.uniform(500000, 10000000)
            fwd_len = fwd_pkts * np.random.uniform(30, 150)
            bwd_len = bwd_pkts * np.random.uniform(30, 150)
            flow_bytes_s = (fwd_len + bwd_len) / (duration / 1e6 + 1e-9)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-9)
            dst_port = np.random.choice([6667, 1234, 4444, 8888])
        elif label == 'Infiltration':
            fwd_pkts = np.random.randint(5, 100)
            bwd_pkts = np.random.randint(5, 100)
            duration = np.random.uniform(1000000, 50000000)
            fwd_len = fwd_pkts * np.random.uniform(100, 500)
            bwd_len = bwd_pkts * np.random.uniform(100, 500)
            flow_bytes_s = (fwd_len + bwd_len) / (duration / 1e6 + 1e-9)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-9)
            dst_port = np.random.choice([80, 443, 8080, 3128])
        elif label == 'Web Attack':
            fwd_pkts = np.random.randint(3, 50)
            bwd_pkts = np.random.randint(2, 30)
            duration = np.random.uniform(50000, 2000000)
            fwd_len = fwd_pkts * np.random.uniform(200, 2000)
            bwd_len = bwd_pkts * np.random.uniform(100, 1000)
            flow_bytes_s = (fwd_len + bwd_len) / (duration / 1e6 + 1e-9)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-9)
            dst_port = np.random.choice([80, 443, 8080, 8443])
        elif label == 'DoS':
            fwd_pkts = np.random.randint(200, 2000)
            bwd_pkts = np.random.randint(1, 20)
            duration = np.random.uniform(50000, 1000000)
            fwd_len = fwd_pkts * np.random.uniform(60, 300)
            bwd_len = bwd_pkts * np.random.uniform(20, 80)
            flow_bytes_s = (fwd_len + bwd_len) / (duration / 1e6 + 1e-9)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-9)
            dst_port = np.random.choice([80, 443, 22])
        else:  # BENIGN
            fwd_pkts = np.random.randint(2, 80)
            bwd_pkts = np.random.randint(2, 80)
            duration = np.random.uniform(10000, 5000000)
            fwd_len = fwd_pkts * np.random.uniform(100, 1500)
            bwd_len = bwd_pkts * np.random.uniform(100, 1500)
            flow_bytes_s = (fwd_len + bwd_len) / (duration / 1e6 + 1e-9)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-9)
            dst_port = np.random.choice([80, 443, 22, 53, 8080])

        fwd_pkt_max = np.random.uniform(fwd_len / max(fwd_pkts, 1) * 0.8, fwd_len / max(fwd_pkts, 1) * 2)
        fwd_pkt_min = np.random.uniform(20, fwd_pkt_max * 0.5)
        fwd_pkt_mean = fwd_len / max(fwd_pkts, 1)
        bwd_pkt_max = np.random.uniform(bwd_len / max(bwd_pkts, 1) * 0.8, bwd_len / max(bwd_pkts, 1) * 2) if bwd_pkts > 0 else 0
        bwd_pkt_min = np.random.uniform(20, max(bwd_pkt_max * 0.5, 21)) if bwd_pkts > 0 else 0
        bwd_pkt_mean = bwd_len / max(bwd_pkts, 1) if bwd_pkts > 0 else 0

        iat_mean = duration / max(fwd_pkts + bwd_pkts, 1)
        iat_std = iat_mean * np.random.uniform(0.1, 2.0)
        iat_max = iat_mean * np.random.uniform(2, 10)
        iat_min = np.random.uniform(1, iat_mean * 0.5 + 1)
        fwd_iat_total = duration * np.random.uniform(0.3, 0.9)
        bwd_iat_total = duration * np.random.uniform(0.1, 0.7)

        protocol = np.random.choice([6, 17], p=[0.8, 0.2])

        row = {
            'Flow ID': f'FLOW-{flow_id:06d}',
            'Source IP': np.random.choice(src_ips),
            'Source Port': np.random.randint(1024, 65535),
            'Destination IP': np.random.choice(dst_ips),
            'Destination Port': dst_port,
            'Protocol': protocol,
            'Flow Duration': round(duration, 2),
            'Total Fwd Packets': fwd_pkts,
            'Total Backward Packets': bwd_pkts,
            'Total Length of Fwd Packets': round(fwd_len, 2),
            'Total Length of Bwd Packets': round(bwd_len, 2),
            'Flow Bytes/s': round(min(flow_bytes_s, 1e9), 2),
            'Flow Packets/s': round(min(flow_pkts_s, 1e7), 2),
            'Fwd Packet Length Max': round(fwd_pkt_max, 2),
            'Fwd Packet Length Min': round(fwd_pkt_min, 2),
            'Fwd Packet Length Mean': round(fwd_pkt_mean, 2),
            'Bwd Packet Length Max': round(bwd_pkt_max, 2),
            'Bwd Packet Length Min': round(bwd_pkt_min, 2),
            'Bwd Packet Length Mean': round(bwd_pkt_mean, 2),
            'Flow IAT Mean': round(iat_mean, 2),
            'Flow IAT Std': round(iat_std, 2),
            'Flow IAT Max': round(iat_max, 2),
            'Flow IAT Min': round(iat_min, 2),
            'Fwd IAT Total': round(fwd_iat_total, 2),
            'Bwd IAT Total': round(bwd_iat_total, 2),
            'Label': label
        }
        rows.append(row)
        flow_id += 1

df = pd.DataFrame(rows)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)

os.makedirs('sample_data', exist_ok=True)
df.to_csv('sample_data/sample_iot_traffic.csv', index=False)
print(f'Generated {len(df)} rows with {df["Label"].value_counts().to_dict()}')
print('Saved to sample_data/sample_iot_traffic.csv')
