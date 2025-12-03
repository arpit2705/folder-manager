import os
import shutil
import logging
import json
import time
from src.utils import load_config

import uuid

class Organizer:
    def __init__(self):
        self.config = load_config()
        self.base_target_dir = self.config.get('base_target_directory', 'Organized')
        self.history_file = "history.json"
        self.pending_file = "pending.json"
        self._load_history()
        self._load_pending()

    def _load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    self.history = json.load(f)
            except:
                self.history = []
        else:
            self.history = []

    def _save_history(self):
        try:
            with open(self.history_file, 'w') as f:
                json.dump(self.history, f, indent=4)
        except Exception as e:
            logging.error(f"Failed to save history: {e}")

    def _load_pending(self):
        if os.path.exists(self.pending_file):
            try:
                with open(self.pending_file, 'r') as f:
                    self.pending_actions = json.load(f)
            except:
                self.pending_actions = []
        else:
            self.pending_actions = []

    def _save_pending(self):
        try:
            with open(self.pending_file, 'w') as f:
                json.dump(self.pending_actions, f, indent=4)
        except Exception as e:
            logging.error(f"Failed to save pending actions: {e}")

    def add_pending(self, filepath, category):
        """Adds a file to the pending list."""
        action_id = str(uuid.uuid4())
        self.pending_actions.append({
            "id": action_id,
            "filepath": filepath,
            "category": category,
            "timestamp": time.time()
        })
        self._save_pending()
        logging.info(f"Added to pending: {filepath} ({category})")
        return action_id

    def approve_pending(self, action_id):
        """Approves a pending action and moves the file."""
        self._load_pending() # Reload to ensure fresh state
        action = next((a for a in self.pending_actions if a['id'] == action_id), None)
        if not action:
            logging.error(f"Pending action not found: {action_id}")
            return False

        success = self.move_file(action['filepath'], action['category'])
        if success:
            self.pending_actions = [a for a in self.pending_actions if a['id'] != action_id]
            self._save_pending()
            return True
        return False

    def reject_pending(self, action_id):
        """Rejects a pending action (removes from list)."""
        self._load_pending()
        self.pending_actions = [a for a in self.pending_actions if a['id'] != action_id]
        self._save_pending()
        logging.info(f"Rejected pending action: {action_id}")
        return True

    def get_pending_actions(self):
        self._load_pending()
        return self.pending_actions

    def move_file(self, filepath, category):
        """Moves a file to the category directory safely."""
        if not os.path.exists(filepath):
            logging.error(f"File not found: {filepath}")
            return False

        category_path = self.config.get('categories', {}).get(category, {}).get('path', category)
        target_dir = os.path.join(self.base_target_dir, category_path)
        
        if not os.path.exists(target_dir):
            os.makedirs(target_dir)

        filename = os.path.basename(filepath)
        target_path = os.path.join(target_dir, filename)

        # Handle duplicates
        counter = 1
        while os.path.exists(target_path):
            name, ext = os.path.splitext(filename)
            target_path = os.path.join(target_dir, f"{name}_{counter}{ext}")
            counter += 1

        try:
            shutil.move(filepath, target_path)
            logging.info(f"Moved {filepath} to {target_path}")
            
            # Record action for undo
            self.history.append({
                "original_path": filepath,
                "current_path": target_path,
                "timestamp": time.time(),
                "category": category
            })
            self._save_history()
            return True
        except Exception as e:
            logging.error(f"Failed to move file {filepath}: {e}")
            return False

    def undo_last_action(self):
        """Reverses the last file move."""
        self._load_history() # Ensure history is loaded
        if not self.history:
            logging.info("No actions to undo.")
            return False

        last_action = self.history.pop()
        current_path = last_action["current_path"]
        original_path = last_action["original_path"]

        if not os.path.exists(current_path):
            logging.error(f"File missing for undo: {current_path}")
            self._save_history() # Save the popped state anyway
            return False

        try:
            # Ensure original directory exists (it might have been deleted?)
            original_dir = os.path.dirname(original_path)
            if not os.path.exists(original_dir):
                os.makedirs(original_dir)

            shutil.move(current_path, original_path)
            logging.info(f"Undid move: {current_path} -> {original_path}")
            self._save_history()
            return True
        except Exception as e:
            logging.error(f"Failed to undo action: {e}")
            # Put it back in history if failed? 
            self.history.append(last_action)
            return False
    
    def get_recent_actions(self, limit=10):
        self._load_history()
        return self.history[-limit:][::-1]
