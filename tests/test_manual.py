import os
import time
import shutil
from src.extractor import Extractor
from src.classifier import Classifier
from src.organizer import Organizer

def test_system():
    print("Testing System Components...")
    
    # Setup test files
    test_dir = "test_downloads"
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)
    
    # 1. Test Extractor & Classifier
    print("\n[Test 1] Extraction & Classification")
    
    # Bank Statement
    bank_file = os.path.join(test_dir, "statement.txt")
    with open(bank_file, "w") as f:
        f.write("This is a bank statement with transaction details.")
    
    extractor = Extractor()
    classifier = Classifier()
    
    content = extractor.extract_content(bank_file)
    category = classifier.predict(bank_file, content)
    print(f"File: {bank_file}, Category: {category} (Expected: bank_statements)")
    
    # Assignment
    assign_file = os.path.join(test_dir, "project_report.txt")
    with open(assign_file, "w") as f:
        f.write("Final project report for CS101.")
        
    content = extractor.extract_content(assign_file)
    category = classifier.predict(assign_file, content)
    print(f"File: {assign_file}, Category: {category} (Expected: assignments)")

    # 2. Test Organizer
    print("\n[Test 2] Organizer")
    organizer = Organizer()
    # Override base target for testing
    organizer.base_target_dir = "test_organized"
    if os.path.exists(organizer.base_target_dir):
        shutil.rmtree(organizer.base_target_dir)
        
    organizer.move_file(bank_file, "bank_statements")
    
    expected_path = os.path.join("test_organized", "Bank Statements", "statement.txt")
    if os.path.exists(expected_path):
        print(f"SUCCESS: File moved to {expected_path}")
    else:
        print(f"FAILURE: File not found at {expected_path}")

    # 3. Test Undo
    print("\n[Test 3] Undo")
    organizer.undo_last_action()
    if os.path.exists(bank_file):
        print(f"SUCCESS: File returned to {bank_file}")
    else:
        print(f"FAILURE: File not returned to {bank_file}")

    # Cleanup
    # shutil.rmtree(test_dir)
    # shutil.rmtree("test_organized")

if __name__ == "__main__":
    test_system()
