"""
Document content extractors for various file formats
Supports: TXT, DOCX, PDF, XLSX, PPTX
"""

import os
from pathlib import Path
from typing import Dict, Optional, Tuple
from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)

try:
    from docx import Document as DocxDocument
except ImportError:
    DocxDocument = None

try:
    from PyPDF2 import PdfReader
except ImportError:
    PdfReader = None

try:
    from openpyxl import load_workbook
except ImportError:
    load_workbook = None

try:
    from pptx import Presentation
except ImportError:
    Presentation = None


class DocumentExtractor(ABC):
    """Base class for document extraction"""
    
    @abstractmethod
    def extract(self, file_path: str) -> Tuple[str, Dict]:
        """
        Extract content and metadata from document
        Returns: (content, metadata_dict)
        """
        pass


class TextExtractor(DocumentExtractor):
    """Extract from plain text files"""
    
    def extract(self, file_path: str) -> Tuple[str, Dict]:
        """Extract text content"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            metadata = self._get_file_metadata(file_path)
            return content, metadata
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {e}")
            return "", {}
    
    def _get_file_metadata(self, file_path: str) -> Dict:
        """Extract file metadata"""
        stat = os.stat(file_path)
        return {
            "fileName": os.path.basename(file_path),
            "filePath": file_path,
            "fileSize": stat.st_size,
            "createdDateTime": stat.st_ctime,
            "modifiedDateTime": stat.st_mtime,
            "fileType": "text"
        }


class DocxExtractor(DocumentExtractor):
    """Extract from DOCX files"""
    
    def extract(self, file_path: str) -> Tuple[str, Dict]:
        """Extract DOCX content"""
        if not DocxDocument:
            logger.warning("python-docx not installed, skipping DOCX file")
            return "", {}
        
        try:
            doc = DocxDocument(file_path)
            content = "\n".join([para.text for para in doc.paragraphs])
            
            metadata = self._get_file_metadata(file_path)
            metadata["author"] = doc.core_properties.author or "Unknown"
            metadata["title"] = doc.core_properties.title or ""
            metadata["fileType"] = "docx"
            
            return content, metadata
        except Exception as e:
            logger.error(f"Error extracting DOCX from {file_path}: {e}")
            return "", {}
    
    def _get_file_metadata(self, file_path: str) -> Dict:
        """Extract file metadata"""
        stat = os.stat(file_path)
        return {
            "fileName": os.path.basename(file_path),
            "filePath": file_path,
            "fileSize": stat.st_size,
            "createdDateTime": stat.st_ctime,
            "modifiedDateTime": stat.st_mtime
        }


class PdfExtractor(DocumentExtractor):
    """Extract from PDF files"""
    
    def extract(self, file_path: str) -> Tuple[str, Dict]:
        """Extract PDF content"""
        if not PdfReader:
            logger.warning("PyPDF2 not installed, skipping PDF file")
            return "", {}
        
        try:
            reader = PdfReader(file_path)
            content = "\n".join([page.extract_text() for page in reader.pages])
            
            metadata = self._get_file_metadata(file_path)
            metadata["pages"] = len(reader.pages)
            metadata["fileType"] = "pdf"
            
            return content, metadata
        except Exception as e:
            logger.error(f"Error extracting PDF from {file_path}: {e}")
            return "", {}
    
    def _get_file_metadata(self, file_path: str) -> Dict:
        """Extract file metadata"""
        stat = os.stat(file_path)
        return {
            "fileName": os.path.basename(file_path),
            "filePath": file_path,
            "fileSize": stat.st_size,
            "createdDateTime": stat.st_ctime,
            "modifiedDateTime": stat.st_mtime
        }


class ExcelExtractor(DocumentExtractor):
    """Extract from Excel files"""
    
    def extract(self, file_path: str) -> Tuple[str, Dict]:
        """Extract Excel content"""
        if not load_workbook:
            logger.warning("openpyxl not installed, skipping Excel file")
            return "", {}
        
        try:
            workbook = load_workbook(file_path)
            content_parts = []
            
            for sheet in workbook.sheetnames:
                ws = workbook[sheet]
                content_parts.append(f"Sheet: {sheet}\n")
                
                for row in ws.iter_rows(values_only=True):
                    content_parts.append("\t".join(str(cell) if cell else "" for cell in row))
            
            content = "\n".join(content_parts)
            metadata = self._get_file_metadata(file_path)
            metadata["sheets"] = len(workbook.sheetnames)
            metadata["fileType"] = "xlsx"
            
            return content, metadata
        except Exception as e:
            logger.error(f"Error extracting Excel from {file_path}: {e}")
            return "", {}
    
    def _get_file_metadata(self, file_path: str) -> Dict:
        """Extract file metadata"""
        stat = os.stat(file_path)
        return {
            "fileName": os.path.basename(file_path),
            "filePath": file_path,
            "fileSize": stat.st_size,
            "createdDateTime": stat.st_ctime,
            "modifiedDateTime": stat.st_mtime
        }


class PowerPointExtractor(DocumentExtractor):
    """Extract from PowerPoint files"""
    
    def extract(self, file_path: str) -> Tuple[str, Dict]:
        """Extract PowerPoint content"""
        if not Presentation:
            logger.warning("python-pptx not installed, skipping PowerPoint file")
            return "", {}
        
        try:
            prs = Presentation(file_path)
            content_parts = []
            
            for slide_idx, slide in enumerate(prs.slides, 1):
                content_parts.append(f"Slide {slide_idx}:\n")
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        content_parts.append(shape.text)
            
            content = "\n".join(content_parts)
            metadata = self._get_file_metadata(file_path)
            metadata["slides"] = len(prs.slides)
            metadata["fileType"] = "pptx"
            
            return content, metadata
        except Exception as e:
            logger.error(f"Error extracting PowerPoint from {file_path}: {e}")
            return "", {}
    
    def _get_file_metadata(self, file_path: str) -> Dict:
        """Extract file metadata"""
        stat = os.stat(file_path)
        return {
            "fileName": os.path.basename(file_path),
            "filePath": file_path,
            "fileSize": stat.st_size,
            "createdDateTime": stat.st_ctime,
            "modifiedDateTime": stat.st_mtime
        }


class ExtractorFactory:
    """Factory for creating appropriate extractor based on file type"""
    
    _extractors = {
        ".txt": TextExtractor,
        ".docx": DocxExtractor,
        ".doc": DocxExtractor,
        ".pdf": PdfExtractor,
        ".xlsx": ExcelExtractor,
        ".xls": ExcelExtractor,
        ".pptx": PowerPointExtractor,
        ".ppt": PowerPointExtractor,
    }
    
    @staticmethod
    def get_extractor(file_path: str) -> Optional[DocumentExtractor]:
        """Get appropriate extractor for file"""
        ext = Path(file_path).suffix.lower()
        extractor_class = ExtractorFactory._extractors.get(ext)
        
        if not extractor_class:
            logger.warning(f"No extractor found for {ext}")
            return None
        
        return extractor_class()
