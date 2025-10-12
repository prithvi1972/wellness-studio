"""
Web components for screen time tracking
"""

from .server import WebServer
from .api import APIRouter
from .templates import TemplateManager

__all__ = [
    'WebServer',
    'APIRouter',
    'TemplateManager'
]
