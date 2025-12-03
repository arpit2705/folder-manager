import logging
import hashlib
import os
import yaml

def setup_logging(config_path="config.yaml"):
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    log_file = config.get('logging', {}).get('file', 'activity.log')
    level_str = config.get('logging', {}).get('level', 'INFO')
    level = getattr(logging, level_str.upper(), logging.INFO)

    logging.basicConfig(
        filename=log_file,
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    # Also log to console
    console = logging.StreamHandler()
    console.setLevel(level)
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    console.setFormatter(formatter)
    logging.getLogger('').addHandler(console)

def calculate_file_hash(filepath):
    """Calculates the SHA256 hash of a file."""
    sha256_hash = hashlib.sha256()
    try:
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    except Exception as e:
        logging.error(f"Error hashing file {filepath}: {e}")
        return None

def load_config(config_path="config.yaml"):
    if not os.path.exists(config_path):
        # Fallback to default if not found (or raise error)
        return {}
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)
