import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / 'frontend'
TEMPLATE_DIR = FRONTEND_DIR / 'templates'
STATIC_DIR = FRONTEND_DIR / 'static'


class Config:
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'replace-this-development-secret-key')
    DB_HOST = os.getenv('DB_HOST', '127.0.0.1')
    DB_PORT = int(os.getenv('DB_PORT', '3306'))
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'netpulse_expo_db')
    DB_POOL_NAME = 'netpulse_pool'
    DB_POOL_SIZE = 5


# Demonstration thresholds. These are transparent rules for the prototype, not clinical/network standards.
LIMITS = {
    'latency_ms': 150.0,
    'jitter_ms': 30.0,
    'packet_loss': 3.0,
    'dns_ms': 250.0,
}
