import time
import logging
import os
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from src.utils import load_config

class FileEventHandler(FileSystemEventHandler):
    def __init__(self, callback):
        self.callback = callback
        self.last_processed = {}
        self.debounce_seconds = 2

    def on_created(self, event):
        if event.is_directory:
            return
        self._process_event(event)

    def on_modified(self, event):
        if event.is_directory:
            return
        self._process_event(event)

    def _process_event(self, event):
        filepath = event.src_path
        current_time = time.time()
        
        # Debounce: check if we processed this file recently
        if filepath in self.last_processed:
            if current_time - self.last_processed[filepath] < self.debounce_seconds:
                return
        
        self.last_processed[filepath] = current_time
        
        # Wait a brief moment to ensure file write is complete (simple heuristic)
        time.sleep(1) 
        
        logging.info(f"Detected file change: {filepath}")
        try:
            self.callback(filepath)
        except Exception as e:
            logging.error(f"Error processing file {filepath}: {e}")

class Watcher:
    def __init__(self, callback):
        self.config = load_config()
        self.directory = self.config.get('monitored_directory', '.')
        self.callback = callback
        self.observer = Observer()

    def start(self):
        if not os.path.exists(self.directory):
            logging.error(f"Monitored directory does not exist: {self.directory}")
            return

        event_handler = FileEventHandler(self.callback)
        self.observer.schedule(event_handler, self.directory, recursive=False)
        self.observer.start()
        logging.info(f"Started watching directory: {self.directory}")

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        self.observer.stop()
        self.observer.join()
        logging.info("Watcher stopped.")
