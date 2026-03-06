"""
Helper utility functions
"""

import os
from pathlib import Path


def ensure_dir(directory):
    """
    Ensure a directory exists, create if it doesn't
    
    Parameters:
    -----------
    directory : str
        Path to directory
    """
    Path(directory).mkdir(parents=True, exist_ok=True)


def get_file_extension(filename):
    """
    Get file extension from filename
    
    Parameters:
    -----------
    filename : str
        Filename or path
    
    Returns:
    --------
    str : File extension (without the dot)
    """
    return os.path.splitext(filename)[1][1:] if os.path.splitext(filename)[1] else ""


def is_gzipped(filename):
    """
    Check if a file is gzipped
    
    Parameters:
    -----------
    filename : str
        Filename or path
    
    Returns:
    --------
    bool : True if file is gzipped
    """
    return filename.endswith('.gz')
