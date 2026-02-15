"""
Services package for assignment generator
"""

from .content_service import ContentService
from .reference_service import ReferenceService
from .document_service import DocumentService

__all__ = ['ContentService', 'ReferenceService', 'DocumentService']
