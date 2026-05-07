import fitz  # PyMuPDF
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

def parse_pdf(file_path: str) -> Dict[str, Any]:
    """
    Extracts text from a PDF file page by page.
    Returns a dictionary containing the full text and individual pages.
    """
    logger.info(f"Parsing PDF: {file_path}")
    
    pages = []
    full_text = ""
    
    try:
        doc = fitz.open(file_path)
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text()
            
            # Skip empty pages
            if text.strip():
                pages.append({
                    "page": page_num + 1,
                    "text": text.strip()
                })
                full_text += text + "\n\n"
        
        doc.close()
        
        return {
            "pages": pages,
            "full_text": full_text.strip()
        }
    except Exception as e:
        logger.error(f"Error parsing PDF: {str(e)}")
        raise e
