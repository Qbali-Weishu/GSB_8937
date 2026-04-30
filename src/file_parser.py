import os
from abc import ABC, abstractmethod
from typing import List, Tuple


class DocumentParser(ABC):
    @abstractmethod
    def parse(self, file_path: str) -> List[Tuple[str, str]]:
        pass


class WordParser(DocumentParser):
    def parse(self, file_path: str) -> List[Tuple[str, str]]:
        try:
            from docx import Document
        except ImportError:
            raise ImportError("python-docx not installed. Run: pip install python-docx")
        
        doc = Document(file_path)
        paragraphs = []
        
        for i, para in enumerate(doc.paragraphs):
            text = para.text.strip()
            if text:
                paragraphs.append((f"paragraph_{i}", text))
        
        for table in doc.tables:
            for row_idx, row in enumerate(table.rows):
                row_text = []
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    if cell_text:
                        row_text.append(cell_text)
                if row_text:
                    table_row = " | ".join(row_text)
                    paragraphs.append((f"table_row_{row_idx}", table_row))
        
        return paragraphs


class PdfParser(DocumentParser):
    def parse(self, file_path: str) -> List[Tuple[str, str]]:
        try:
            import pdfplumber
        except ImportError:
            raise ImportError("pdfplumber not installed. Run: pip install pdfplumber")
        
        paragraphs = []
        
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                text = page.extract_text()
                if text:
                    lines = text.split('\n')
                    for line_idx, line in enumerate(lines):
                        line = line.strip()
                        if line:
                            paragraphs.append((f"page_{page_num}_line_{line_idx}", line))
        
        return paragraphs


class FileParser:
    def __init__(self):
        self.parsers = {
            '.docx': WordParser(),
            '.pdf': PdfParser()
        }
    
    def _deduplicate_paragraphs(self, paragraphs: List[Tuple[str, str]]) -> List[Tuple[str, str]]:
        seen_texts = set()
        seen_pids = set()
        result = []
        
        for pid, text in paragraphs:
            if pid in seen_pids:
                continue
            
            clean_text = text.strip()
            if not clean_text:
                continue
            
            if clean_text in seen_texts:
                continue
            
            seen_pids.add(pid)
            seen_texts.add(clean_text)
            result.append((pid, text))
        
        return result
    
    def parse(self, file_path: str) -> List[Tuple[str, str]]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext not in self.parsers:
            raise ValueError(f"Unsupported file format: {ext}. Supported: .docx, .pdf")
        
        paragraphs = self.parsers[ext].parse(file_path)
        return self._deduplicate_paragraphs(paragraphs)
    
    def get_plain_text(self, file_path: str) -> str:
        paragraphs = self.parse(file_path)
        return '\n'.join([text for _, text in paragraphs])
