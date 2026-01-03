import fitz  # pymupdf
from typing import Generator, Tuple
from src.core.text_cleaner import TextCleaner

class PDFReader:
    """
    Adapter for PyMuPDF to read PDF files and yield clean text.
    """
    def __init__(self, file_path: str):
        self.file_path = file_path
        self.doc = None
        self.cleaner = TextCleaner()

    def open(self):
        self.doc = fitz.open(self.file_path)

    def close(self):
        if self.doc:
            self.doc.close()

    def get_metadata(self):
        if not self.doc:
            self.open()
        return self.doc.metadata

    def get_page_count(self):
        if not self.doc:
            self.open()
        return len(self.doc)

    def yield_chunks(self, start_page: int = 0) -> Generator[Tuple[int, str], None, None]:
        """
        Yields (page_index, clean_text) starting from start_page.
        """
        if not self.doc:
            self.open()

        total_pages = len(self.doc)
        
        for page_num in range(start_page, total_pages):
            page = self.doc.load_page(page_num)
            text = page.get_text("text")
            
            clean_text = self.cleaner.clean_text(text)
            
            # If page is empty after cleaning (e.g. blank page or just page number), skip or yield empty?
            # Yielding empty allows "Progress bar" to tick correctly on UI.
            
            yield page_num, clean_text
