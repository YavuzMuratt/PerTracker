"""
Logging & Error Handling Module
Sistem loglama ve hata yönetimi için temel yapı.
"""

import logging

def setup_logging(log_file='system.log'):
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s %(levelname)s %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()
        ]
    )