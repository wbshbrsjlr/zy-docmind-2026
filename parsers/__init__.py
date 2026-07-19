# @file : parsers/__init__.py
from parsers.base import load_documents
from parsers.pdf_parser import parse_pdf
from parsers.docx_parser import parse_docx
from parsers.excel_parser import parse_excel

__all__ = ["load_documents", "parse_pdf", "parse_docx", "parse_excel"]