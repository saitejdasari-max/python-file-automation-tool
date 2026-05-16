"""
file_automator
==============
A production-level file organisation tool.

Public API surface — import from here for library usage::

    from file_automator.src import FileOrganizer, ConfigManager

"""

from .config_manager import ConfigManager
from .file_organizer import FileOrganizer
from .models import OrganizationStats
from .renamer import FileRenamer

__all__ = ["ConfigManager", "FileOrganizer", "OrganizationStats", "FileRenamer"]
__version__ = "1.0.0"
