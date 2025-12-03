import os
import logging
import PyPDF2
from PIL import Image
import pytesseract

# Set tesseract path if needed (Windows default often needs this)
# pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

class Extractor:
    def extract_content(self, filepath):
        """Extracts text content from a file based on its extension."""
        _, ext = os.path.splitext(filepath)
        ext = ext.lower()

        try:
            if ext == '.pdf':
                return self._extract_pdf(filepath)
            elif ext in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']:
                return self._extract_image(filepath)
            elif ext in ['.txt', '.md', '.csv', '.log', '.py', '.js', '.html', '.css', '.json', '.yaml', '.yml']:
                return self._extract_text(filepath)
            else:
                logging.info(f"Unsupported file type for content extraction: {ext}")
                return ""
        except Exception as e:
            logging.error(f"Failed to extract content from {filepath}: {e}")
            return ""

    def _extract_pdf(self, filepath):
        text = ""
        try:
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            logging.error(f"Error reading PDF {filepath}: {e}")
        return text

    def _extract_image(self, filepath):
        try:
            image = Image.open(filepath)
            text = pytesseract.image_to_string(image)
            return text
        except Exception as e:
            logging.error(f"Error performing OCR on {filepath}: {e}")
            # Check if tesseract is installed
            if "tesseract is not installed" in str(e).lower():
                logging.warning("Tesseract OCR is not installed or not found in PATH.")
            return ""

    def _extract_text(self, filepath):
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except Exception as e:
            logging.error(f"Error reading text file {filepath}: {e}")
            return ""
