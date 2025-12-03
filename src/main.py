import threading
import time
import logging
from src.watcher import Watcher
from src.extractor import Extractor
from src.classifier import Classifier
from src.organizer import Organizer
from src.app import run_app
from src.utils import setup_logging

def process_file(filepath):
    """Main logic to process a single file."""
    logging.info(f"Processing file: {filepath}")
    
    extractor = Extractor()
    classifier = Classifier()
    organizer = Organizer()

    # 1. Extract Content
    content = extractor.extract_content(filepath)
    
    # 2. Classify
    category = classifier.predict(filepath, content)
    logging.info(f"Classified {filepath} as {category}")

    # 3. Organize (Queue for Approval)
    organizer.add_pending(filepath, category)
    logging.info(f"Queued {filepath} for approval.")

def main():
    setup_logging()
    logging.info("Starting Autonomous File Organizer...")

    # Start Flask App in a separate thread
    flask_thread = threading.Thread(target=run_app, daemon=True)
    flask_thread.start()
    logging.info("Web Interface started at http://localhost:5000")

    # Start File Watcher
    watcher = Watcher(process_file)
    watcher.start()

if __name__ == "__main__":
    main()
