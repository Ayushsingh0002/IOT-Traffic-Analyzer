"""
MITRE ATT&CK Framework data for IoT traffic threat mapping.
"""

MITRE_TECHNIQUES = {
    'DDoS': {
        'technique_id': 'T1498',
        'technique': 'Network Denial of Service',
        'tactic': 'Impact',
        'tactic_id': 'TA0040',
        'description': (
            'Adversaries may perform Network Denial of Service (DoS) attacks to degrade or block '
            'the availability of targeted resources to users. Network DoS can be performed by '
            'exhausting the network bandwidth IoT devices rely on.'
        ),
        'mitigation': (
            'Filter network traffic to block attack packets at the network perimeter before '
            'reaching targeted IoT infrastructure. Enable rate limiting on routers and gateways. '
            'Use upstream DDoS protection services.'
        ),
        'severity': 'Critical',
        'color': '#dc3545'
    },
    'BENIGN': {
        'technique_id': None,
        'technique': 'Normal Traffic',
        'tactic': 'N/A',
        'tactic_id': None,
        'description': 'Normal, expected network traffic from IoT devices with no detected malicious patterns.',
        'mitigation': 'Continue standard monitoring.',
        'severity': 'Info',
        'color': '#28a745'
    },
    'Benign': {
        'technique_id': None,
        'technique': 'Normal Traffic',
        'tactic': 'N/A',
        'tactic_id': None,
        'description': 'Normal, expected network traffic from IoT devices with no detected malicious patterns.',
        'mitigation': 'Continue standard monitoring.',
        'severity': 'Info',
        'color': '#28a745'
    },
    'PortScan': {
        'technique_id': 'T1046',
        'technique': 'Network Service Discovery',
        'tactic': 'Discovery',
        'tactic_id': 'TA0007',
        'description': (
            'Adversaries may attempt to get a listing of services running on remote hosts and '
            'local network infrastructure devices, including those that may be vulnerable to '
            'remote software exploitation. Port scanning is commonly used to identify open ports '
            'on IoT devices before exploitation.'
        ),
        'mitigation': (
            'Use network intrusion detection/prevention systems to detect port scanning activity. '
            'Implement firewall rules to drop unsolicited connection attempts. '
            'Enable port-knocking or network segmentation for critical IoT assets.'
        ),
        'severity': 'Medium',
        'color': '#ffc107'
    },
    'Bot': {
        'technique_id': 'T1583',
        'technique': 'Acquire Infrastructure',
        'tactic': 'Resource Development',
        'tactic_id': 'TA0042',
        'description': (
            'Adversaries may buy, lease, or rent infrastructure that can be used during targeting. '
            'IoT botnet activity involves compromised devices being enrolled into botnets for '
            'coordinated attacks, cryptocurrency mining, or as command-and-control nodes.'
        ),
        'mitigation': (
            'Keep IoT device firmware updated. Change default credentials immediately. '
            'Monitor for unusual outbound traffic patterns. '
            'Implement network segmentation to limit botnet propagation.'
        ),
        'severity': 'High',
        'color': '#fd7e14'
    },
    'Botnet': {
        'technique_id': 'T1583',
        'technique': 'Acquire Infrastructure',
        'tactic': 'Resource Development',
        'tactic_id': 'TA0042',
        'description': (
            'Adversaries may buy, lease, or rent infrastructure that can be used during targeting. '
            'IoT botnet activity involves compromised devices being enrolled into botnets for '
            'coordinated attacks, cryptocurrency mining, or as command-and-control nodes.'
        ),
        'mitigation': (
            'Keep IoT device firmware updated. Change default credentials immediately. '
            'Monitor for unusual outbound traffic patterns. '
            'Implement network segmentation to limit botnet propagation.'
        ),
        'severity': 'High',
        'color': '#fd7e14'
    },
    'BruteForce': {
        'technique_id': 'T1110',
        'technique': 'Brute Force',
        'tactic': 'Credential Access',
        'tactic_id': 'TA0006',
        'description': (
            'Adversaries may use brute force techniques to gain access to accounts when passwords '
            'are unknown or when password hashes are obtained. IoT devices with weak or default '
            'credentials are particularly vulnerable to brute force attacks.'
        ),
        'mitigation': (
            'Enforce account lockout policies. Use multi-factor authentication where possible. '
            'Monitor authentication logs for repeated failures. '
            'Change default IoT device credentials and disable unnecessary remote access.'
        ),
        'severity': 'High',
        'color': '#fd7e14'
    },
    'Infiltration': {
        'technique_id': 'T1071',
        'technique': 'Application Layer Protocol',
        'tactic': 'Command and Control',
        'tactic_id': 'TA0011',
        'description': (
            'Adversaries may communicate using application layer protocols to avoid detection/network '
            'filtering by blending in with existing traffic. Commands to the remote system, and often '
            'the results of those commands, will be embedded within the protocol traffic between '
            'the client and server.'
        ),
        'mitigation': (
            'Network intrusion detection and prevention systems that use network signatures to '
            'identify traffic for specific adversary malware can be used to mitigate activity '
            'at the network level. Deep packet inspection on IoT gateways.'
        ),
        'severity': 'Critical',
        'color': '#dc3545'
    },
    'Web Attack': {
        'technique_id': 'T1190',
        'technique': 'Exploit Public-Facing Application',
        'tactic': 'Initial Access',
        'tactic_id': 'TA0001',
        'description': (
            'Adversaries may attempt to exploit a weakness in an Internet-facing host or system '
            'to initially access a network. IoT web interfaces are commonly targeted for SQL '
            'injection, XSS, and command injection vulnerabilities.'
        ),
        'mitigation': (
            'Use a Web Application Firewall (WAF) to filter malicious requests. '
            'Regularly patch IoT device firmware and web interfaces. '
            'Apply input validation and sanitization on all IoT web interfaces.'
        ),
        'severity': 'High',
        'color': '#fd7e14'
    },
    'DoS': {
        'technique_id': 'T1499',
        'technique': 'Endpoint Denial of Service',
        'tactic': 'Impact',
        'tactic_id': 'TA0040',
        'description': (
            'Adversaries may perform Endpoint Denial of Service (DoS) attacks to degrade or block '
            'the availability of services to users. Endpoint DoS can be performed by exhausting '
            'the system resources those services are hosted on.'
        ),
        'mitigation': (
            'Leverage rate limiting, connection limiting, and traffic shaping at network boundaries. '
            'Implement resource quotas on IoT devices. '
            'Deploy network-level monitoring to detect anomalous traffic spikes.'
        ),
        'severity': 'High',
        'color': '#fd7e14'
    },
    'Heartbleed': {
        'technique_id': 'T1212',
        'technique': 'Exploitation for Credential Access',
        'tactic': 'Credential Access',
        'tactic_id': 'TA0006',
        'description': (
            'Adversaries may exploit software vulnerabilities in an attempt to collect credentials. '
            'The Heartbleed vulnerability (CVE-2014-0160) allows reading of memory from OpenSSL '
            'implementations, potentially exposing sensitive data.'
        ),
        'mitigation': (
            'Patch OpenSSL to version 1.0.1g or later. '
            'Revoke and reissue SSL certificates on affected systems. '
            'Monitor for unusual SSL/TLS traffic patterns.'
        ),
        'severity': 'Critical',
        'color': '#dc3545'
    },
    'FTP-Patator': {
        'technique_id': 'T1110.001',
        'technique': 'Brute Force: Password Guessing',
        'tactic': 'Credential Access',
        'tactic_id': 'TA0006',
        'description': (
            'Adversaries with no prior knowledge of legitimate credentials may guess passwords '
            'to attempt access to accounts via FTP brute force attack tools like Patator.'
        ),
        'mitigation': (
            'Disable FTP if not required. Use SFTP instead. '
            'Implement account lockout after failed attempts. '
            'Monitor FTP logs for brute force patterns.'
        ),
        'severity': 'High',
        'color': '#fd7e14'
    },
    'SSH-Patator': {
        'technique_id': 'T1110.001',
        'technique': 'Brute Force: Password Guessing',
        'tactic': 'Credential Access',
        'tactic_id': 'TA0006',
        'description': (
            'Adversaries may use SSH brute force tools to gain unauthorized access to IoT devices. '
            'SSH is commonly exposed on IoT devices and targeted with automated credential stuffing.'
        ),
        'mitigation': (
            'Use SSH key-based authentication instead of passwords. '
            'Implement fail2ban or similar tools. '
            'Restrict SSH access to known IP ranges.'
        ),
        'severity': 'High',
        'color': '#fd7e14'
    },
    'Unknown': {
        'technique_id': 'T1040',
        'technique': 'Network Sniffing',
        'tactic': 'Discovery',
        'tactic_id': 'TA0007',
        'description': 'Unclassified threat detected with anomalous network behavior patterns.',
        'mitigation': 'Investigate traffic manually. Apply network isolation if necessary.',
        'severity': 'Medium',
        'color': '#6c757d'
    }
}

MITRE_TACTICS = {
    'TA0001': 'Initial Access',
    'TA0002': 'Execution',
    'TA0003': 'Persistence',
    'TA0004': 'Privilege Escalation',
    'TA0005': 'Defense Evasion',
    'TA0006': 'Credential Access',
    'TA0007': 'Discovery',
    'TA0008': 'Lateral Movement',
    'TA0009': 'Collection',
    'TA0010': 'Exfiltration',
    'TA0011': 'Command and Control',
    'TA0040': 'Impact',
    'TA0042': 'Resource Development',
    'TA0043': 'Reconnaissance',
}

SEVERITY_ORDER = ['Critical', 'High', 'Medium', 'Low', 'Info']
