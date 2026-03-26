"""
Constants & Pattern Definitions

Detection patterns optimized from SISA projects (18+ patterns).
"""

# ─── Regex Patterns for Sensitive Data Detection ──────────────────────

DETECTION_PATTERNS = {
    # Credentials & Auth
    "password": {
        "regex": r"(?:password|passwd|pwd|pass)\s*[:=]\s*['\"]?(\S+)['\"]?",
        "risk": "critical",
        "label": "Password",
        "category": "credentials",
    },
    "api_key": {
        "regex": r"(?:api[_-]?key|apikey|api_secret)\s*[:=]\s*['\"]?([A-Za-z0-9_\-]{16,})['\"]?",
        "risk": "high",
        "label": "API Key",
        "category": "credentials",
    },
    "api_key_prefix": {
        "regex": r"(?:sk|pk|ak|rk)[_-](?:live|test|prod|dev|staging)[_-][A-Za-z0-9_\-]{8,}",
        "risk": "high",
        "label": "Prefixed API Key",
        "category": "credentials",
    },
    "token": {
        "regex": r"(?:token|bearer|auth_token|access_token|refresh_token)\s*[:=]\s*['\"]?([A-Za-z0-9_\-\.]{16,})['\"]?",
        "risk": "high",
        "label": "Token / Bearer",
        "category": "credentials",
    },
    "jwt": {
        "regex": r"eyJ[A-Za-z0-9_\-]+\.eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+",
        "risk": "high",
        "label": "JWT Token",
        "category": "credentials",
    },

    # Cloud & Infrastructure
    "aws_access_key": {
        "regex": r"AKIA[0-9A-Z]{16}",
        "risk": "critical",
        "label": "AWS Access Key",
        "category": "cloud",
    },
    "aws_secret_key": {
        "regex": r"aws_secret_access_key\s*[:=]\s*['\"]?([A-Za-z0-9/+=]{40})['\"]?",
        "risk": "critical",
        "label": "AWS Secret Key",
        "category": "cloud",
    },
    "azure_connection_string": {
        "regex": r"DefaultEndpointsProtocol=https?;[^;]*AccountName=[^;]*AccountKey=[^;]*",
        "risk": "critical",
        "label": "Azure Connection String",
        "category": "cloud",
    },
    "gcp_service_account": {
        "regex": r'"type":\s*"service_account".*?"private_key":\s*"-----BEGIN PRIVATE KEY-----',
        "risk": "critical",
        "label": "GCP Service Account Key",
        "category": "cloud",
    },

    # Private Keys & Certificates
    "private_key": {
        "regex": r"-----BEGIN\s+(RSA|DSA|EC|OPENSSH|PRIVATE)\s+PRIVATE\s+KEY",
        "risk": "critical",
        "label": "Private Key",
        "category": "keys",
    },
    "certificate": {
        "regex": r"-----BEGIN CERTIFICATE-----",
        "risk": "high",
        "label": "X.509 Certificate",
        "category": "keys",
    },

    # Database & Connection Strings
    "connection_string": {
        "regex": r"(?:mongodb|mysql|postgres|postgresql|redis|amqp|jdbc)://[^\s'\"]+",
        "risk": "high",
        "label": "Connection String",
        "category": "database",
    },
    "sql_password": {
        "regex": r"(?:Server|User|Password|UID|PWD)=([^\s;]+)",
        "risk": "high",
        "label": "SQL Server Credential",
        "category": "database",
    },

    # PII & Financial Data
    "email": {
        "regex": r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}",
        "risk": "low",
        "label": "Email Address",
        "category": "pii",
    },
    "phone": {
        "regex": r"(?:\+?\d{1,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{4}",
        "risk": "low",
        "label": "Phone Number",
        "category": "pii",
    },
    "credit_card": {
        "regex": r"\b(?:\d{4}[- ]?){3}\d{4}\b",
        "risk": "critical",
        "label": "Credit Card Number",
        "category": "pii",
    },
    "ssn": {
        "regex": r"\b\d{3}-\d{2}-\d{4}\b",
        "risk": "critical",
        "label": "Social Security Number",
        "category": "pii",
    },
    "ipv4": {
        "regex": r"\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b",
        "risk": "low",
        "label": "IPv4 Address",
        "category": "network",
    },
    "ipv6": {
        "regex": r"(?:[0-9a-fA-F]{0,4}:){2,7}[0-9a-fA-F]{0,4}",
        "risk": "low",
        "label": "IPv6 Address",
        "category": "network",
    },
}

# ─── Log Anomaly Patterns ────────────────────────────────────────────

LOG_ANOMALIES = {
    "brute_force": {
        "pattern": r"(\d+)\s+failed\s+(?:login|attempt)",
        "risk": "high",
        "label": "Brute Force Attack",
    },
    "sql_injection": {
        "pattern": r"(?:union|select|insert|update|delete|drop|exec|script)\s+",
        "risk": "high",
        "label": "SQL Injection Attempt",
    },
    "path_traversal": {
        "pattern": r"\.\./|\.\.",
        "risk": "high",
        "label": "Path Traversal Attempt",
    },
    "stack_trace": {
        "pattern": r"(Traceback|Exception|StackTrace|at |at\s+)",
        "risk": "medium",
        "label": "Stack Trace Leak",
    },
    "debug_mode": {
        "pattern": r"(?:debug|verbose)\s*[:=]\s*(?:true|on|enabled)",
        "risk": "medium",
        "label": "Debug Mode Enabled",
    },
    "failed_auth": {
        "pattern": r"(?:unauthorized|forbidden|invalid\s+(?:token|password|credential))",
        "risk": "medium",
        "label": "Authentication Failure",
    },
    "error_spike": {
        "pattern": r"error.*error.*error",
        "risk": "medium",
        "label": "Multiple Error Events",
    },
    "suspicious_user_agent": {
        "pattern": r"(?:bot|crawler|scanner|nmap|sqlmap|nikto)",
        "risk": "medium",
        "label": "Suspicious User Agent",
    },
}

# ─── Risk Scoring Weights ────────────────────────────────────────────

RISK_WEIGHTS = {
    "critical": {"base": 25, "multiplier": 4.0},
    "high": {"base": 15, "multiplier": 2.5},
    "medium": {"base": 8, "multiplier": 1.5},
    "low": {"base": 2, "multiplier": 0.5},
}

# ─── Response Actions ────────────────────────────────────────────────

RISK_ACTIONS = {
    "critical": {
        "action": "BLOCK_IMMEDIATE",
        "description": "Immediately block and quarantine. Escalate to security team.",
        "color": "#ff0000",
    },
    "high": {
        "action": "MASK_REVIEW",
        "description": "Mask sensitive content. Mark for review within 24 hours.",
        "color": "#ff9900",
    },
    "medium": {
        "action": "MASK_LOG",
        "description": "Mask sensitive content. Log event for audit.",
        "color": "#ffff00",
    },
    "low": {
        "action": "LOG_MONITOR",
        "description": "Log event. Monitor for patterns.",
        "color": "#90ee90",
    },
}

# ─── Masking Profiles ────────────────────────────────────────────────

MASKING_PROFILES = {
    "email": lambda val: val[:2] + "*" * (len(val) - 4) + val[-2:] if len(val) > 4 else "***",
    "phone": lambda val: "***-***-" + val[-4:],
    "credit_card": lambda val: "**** **** **** " + val[-4:],
    "ssn": lambda val: "***-**-" + val[-4:],
    "api_key": lambda val: val[:6] + "*" * (len(val) - 10) + val[-4:] if len(val) > 10 else "***",
    "password": lambda val: "***REDACTED***",
    "token": lambda val: val[:6] + "*" * (len(val) - 10) + val[-4:] if len(val) > 10 else "***",
    "ipv4": lambda val: val.rsplit(".", 1)[0] + ".***",
    "connection_string": lambda val: "***CONNECTION_STRING_REDACTED***",
}
