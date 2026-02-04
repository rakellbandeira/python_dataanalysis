# src/__init__.py
"""
Samsung Dashboard - Source Package

This properly imports and exports all submodules.
"""

# Import all submodules
from src import data_loader
from src import data_processor
from src import analysis
from src import visualizations

# Define what gets exported
__all__ = [
    'data_loader',
    'data_processor',
    'analysis',
    'visualizations',
]

# Package metadata
__version__ = '1.0.0'
__author__ = 'Your Name'
__description__ = 'Samsung Complaint Analysis Dashboard'