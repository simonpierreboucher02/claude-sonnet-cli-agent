#!/usr/bin/env python3
"""
Utility Functions for Unified Claude Agent

This module provides common utility functions used throughout the Claude agent system,
including color handling, file operations, backup management, and other helper functions.

Features:
- Cross-platform color output with fallback
- File handling and validation
- Backup and archive management
- String manipulation and formatting
- System information utilities
- Progress indicators and status display
"""

import os
import sys
import re
import shutil
import json
import hashlib
from pathlib import Path
from typing import List, Dict, Any, Optional, Set, Tuple, Union
from datetime import datetime, timedelta
import tempfile
import logging


class ColorHelper:
    """Helper class for colored terminal output with graceful fallback"""
    
    def __init__(self, force_color: bool = False, disable_color: bool = False):
        """
        Initialize color helper
        
        Args:
            force_color: Force color output even if terminal doesn't support it
            disable_color: Disable all color output
        """
        self._colors_enabled = self._should_use_colors(force_color, disable_color)
        
        # Color codes
        self._colors = {
            'red': '\033[31m',
            'green': '\033[32m',
            'yellow': '\033[33m',
            'blue': '\033[34m',
            'magenta': '\033[35m',
            'cyan': '\033[36m',
            'white': '\033[37m',
            'bright_red': '\033[91m',
            'bright_green': '\033[92m',
            'bright_yellow': '\033[93m',
            'bright_blue': '\033[94m',
            'bright_magenta': '\033[95m',
            'bright_cyan': '\033[96m',
            'bright_white': '\033[97m',
            'reset': '\033[0m',
            'bold': '\033[1m',
            'dim': '\033[2m',
            'underline': '\033[4m',
        }
    
    def _should_use_colors(self, force_color: bool, disable_color: bool) -> bool:
        """Determine if colors should be used"""
        if disable_color:
            return False
        if force_color:
            return True
        
        # Check if we're in a terminal that supports colors
        if not sys.stdout.isatty():
            return False
        
        # Check environment variables
        if os.getenv('NO_COLOR'):
            return False
        if os.getenv('FORCE_COLOR'):
            return True
        
        # Check TERM environment variable
        term = os.getenv('TERM', '').lower()
        if 'color' in term or term in ['xterm', 'xterm-256color', 'screen', 'tmux']:
            return True
        
        # Platform-specific checks
        if sys.platform == 'win32':
            # Windows 10 version 1607 and later support ANSI escape sequences
            try:
                import platform
                version = platform.version()
                major, minor, build = map(int, version.split('.'))
                return build >= 14393
            except:
                return False
        
        return True
    
    def _colorize(self, text: str, color: str) -> str:
        """Apply color to text if colors are enabled"""
        if not self._colors_enabled or color not in self._colors:
            return text
        return f"{self._colors[color]}{text}{self._colors['reset']}"
    
    def red(self, text: str = "") -> str:
        """Return red colored text"""
        return self._colorize(text, 'red') if text else self._colors.get('red', '')
    
    def green(self, text: str = "") -> str:
        """Return green colored text"""
        return self._colorize(text, 'green') if text else self._colors.get('green', '')
    
    def yellow(self, text: str = "") -> str:
        """Return yellow colored text"""
        return self._colorize(text, 'yellow') if text else self._colors.get('yellow', '')
    
    def blue(self, text: str = "") -> str:
        """Return blue colored text"""
        return self._colorize(text, 'blue') if text else self._colors.get('blue', '')
    
    def magenta(self, text: str = "") -> str:
        """Return magenta colored text"""
        return self._colorize(text, 'magenta') if text else self._colors.get('magenta', '')
    
    def cyan(self, text: str = "") -> str:
        """Return cyan colored text"""
        return self._colorize(text, 'cyan') if text else self._colors.get('cyan', '')
    
    def white(self, text: str = "") -> str:
        """Return white colored text"""
        return self._colorize(text, 'white') if text else self._colors.get('white', '')
    
    def bright_red(self, text: str = "") -> str:
        """Return bright red colored text"""
        return self._colorize(text, 'bright_red') if text else self._colors.get('bright_red', '')
    
    def bright_green(self, text: str = "") -> str:
        """Return bright green colored text"""
        return self._colorize(text, 'bright_green') if text else self._colors.get('bright_green', '')
    
    def bright_yellow(self, text: str = "") -> str:
        """Return bright yellow colored text"""
        return self._colorize(text, 'bright_yellow') if text else self._colors.get('bright_yellow', '')
    
    def bright_blue(self, text: str = "") -> str:
        """Return bright blue colored text"""
        return self._colorize(text, 'bright_blue') if text else self._colors.get('bright_blue', '')
    
    def bright_cyan(self, text: str = "") -> str:
        """Return bright cyan colored text"""
        return self._colorize(text, 'bright_cyan') if text else self._colors.get('bright_cyan', '')
    
    def bright_white(self, text: str = "") -> str:
        """Return bright white colored text"""
        return self._colorize(text, 'bright_white') if text else self._colors.get('bright_white', '')
    
    def bold(self, text: str = "") -> str:
        """Return bold text"""
        return self._colorize(text, 'bold') if text else self._colors.get('bold', '')
    
    def dim(self, text: str = "") -> str:
        """Return dim text"""
        return self._colorize(text, 'dim') if text else self._colors.get('dim', '')
    
    def underline(self, text: str = "") -> str:
        """Return underlined text"""
        return self._colorize(text, 'underline') if text else self._colors.get('underline', '')
    
    def reset(self) -> str:
        """Return reset sequence"""
        return self._colors.get('reset', '') if self._colors_enabled else ''
    
    def success(self, text: str) -> str:
        """Return text formatted as success message"""
        return self.bright_green(f"✓ {text}")
    
    def error(self, text: str) -> str:
        """Return text formatted as error message"""
        return self.bright_red(f"✗ {text}")
    
    def warning(self, text: str) -> str:
        """Return text formatted as warning message"""
        return self.bright_yellow(f"⚠ {text}")
    
    def info(self, text: str) -> str:
        """Return text formatted as info message"""
        return self.bright_blue(f"ℹ {text}")


class FileHelper:
    """Helper class for file operations and validations"""
    
    def __init__(self, supported_extensions: Set[str]):
        """
        Initialize file helper
        
        Args:
            supported_extensions: Set of supported file extensions (with dots)
        """
        self.supported_extensions = supported_extensions
        self.max_file_size = 2 * 1024 * 1024  # 2MB default
    
    def is_supported_file(self, file_path: Path) -> bool:
        """Check if file extension is supported"""
        return file_path.suffix.lower() in self.supported_extensions
    
    def get_file_info(self, file_path: Path) -> Dict[str, Any]:
        """Get detailed file information"""
        if not file_path.exists():
            return {"exists": False}
        
        stat = file_path.stat()
        return {
            "exists": True,
            "size": stat.st_size,
            "size_human": self.format_file_size(stat.st_size),
            "extension": file_path.suffix.lower(),
            "name": file_path.name,
            "stem": file_path.stem,
            "modified": datetime.fromtimestamp(stat.st_mtime),
            "is_supported": self.is_supported_file(file_path),
            "is_text": self.is_text_file(file_path),
            "mime_type": self.guess_mime_type(file_path)
        }
    
    def format_file_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format"""
        if size_bytes < 1024:
            return f"{size_bytes} B"
        elif size_bytes < 1024**2:
            return f"{size_bytes/1024:.1f} KB"
        elif size_bytes < 1024**3:
            return f"{size_bytes/(1024**2):.1f} MB"
        else:
            return f"{size_bytes/(1024**3):.1f} GB"
    
    def is_text_file(self, file_path: Path) -> bool:
        """Check if file is likely a text file"""
        try:
            with open(file_path, 'rb') as f:
                chunk = f.read(1024)
                return b'\0' not in chunk  # Binary files often contain null bytes
        except:
            return False
    
    def guess_mime_type(self, file_path: Path) -> str:
        """Guess MIME type based on file extension"""
        ext = file_path.suffix.lower()
        
        mime_types = {
            '.txt': 'text/plain',
            '.md': 'text/markdown',
            '.py': 'text/x-python',
            '.js': 'text/javascript',
            '.ts': 'text/typescript',
            '.html': 'text/html',
            '.css': 'text/css',
            '.json': 'application/json',
            '.yaml': 'text/yaml',
            '.yml': 'text/yaml',
            '.xml': 'text/xml',
            '.csv': 'text/csv',
            '.log': 'text/plain',
            '.sql': 'text/x-sql',
            '.sh': 'text/x-shellscript',
            '.dockerfile': 'text/x-dockerfile',
            '.gitignore': 'text/plain',
        }
        
        return mime_types.get(ext, 'application/octet-stream')
    
    def read_file_safely(self, file_path: Path, max_size: int = None) -> Tuple[bool, str]:
        """
        Safely read a file with size and encoding checks
        
        Returns:
            Tuple of (success, content_or_error_message)
        """
        if not file_path.exists():
            return False, f"File not found: {file_path}"
        
        if not file_path.is_file():
            return False, f"Not a regular file: {file_path}"
        
        # Check file size
        file_size = file_path.stat().st_size
        max_allowed = max_size or self.max_file_size
        
        if file_size > max_allowed:
            return False, f"File too large: {self.format_file_size(file_size)} (max: {self.format_file_size(max_allowed)})"
        
        # Try to read with different encodings
        encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
        
        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    content = f.read()
                return True, content
            except UnicodeDecodeError:
                continue
            except Exception as e:
                return False, f"Error reading file: {e}"
        
        return False, "Could not decode file with any supported encoding"
    
    def process_file_inclusions(self, content: str, upload_dir: Path, logger: logging.Logger) -> str:
        """Process {filename} inclusions in content"""
        def replace_file(match):
            filename = match.group(1).strip()
            
            search_paths = [
                Path('.'),
                Path('src'),
                Path('lib'),
                Path('scripts'),
                Path('data'),
                Path('documents'),
                Path('files'),
                Path('config'),
                Path('configs'),
                upload_dir
            ]
            
            for search_path in search_paths:
                file_path = search_path / filename
                if file_path.exists() and file_path.is_file():
                    if not self.is_supported_file(file_path):
                        logger.warning(f"Unsupported file type: {filename}")
                        return f"[WARNING: Unsupported file type {filename}]"
                    
                    success, file_content = self.read_file_safely(file_path)
                    if success:
                        # Add file info header
                        file_info = self._get_file_header(filename, file_path.suffix)
                        full_content = file_info + file_content
                        
                        logger.info(f"Included file: {filename} ({len(file_content)} chars, {file_path.suffix})")
                        return full_content
                    else:
                        logger.error(f"Error reading file {filename}: {file_content}")
                        return f"[ERROR: {file_content}]"
            
            logger.warning(f"File not found: {filename}")
            return f"[ERROR: File {filename} not found]"
        
        return re.sub(r'\{([^}]+)\}', replace_file, content)
    
    def _get_file_header(self, filename: str, extension: str) -> str:
        """Get appropriate file header based on extension"""
        ext = extension.lower()
        
        if ext in ['.py', '.r', '.rb', '.sh', '.pl', '.yaml', '.yml']:
            return f"# File: {filename} ({extension})\n"
        elif ext in ['.js', '.ts', '.java', '.c', '.cpp', '.cs', '.go', '.rs', '.swift']:
            return f"// File: {filename} ({extension})\n"
        elif ext in ['.html', '.xml']:
            return f"<!-- File: {filename} ({extension}) -->\n"
        elif ext in ['.css', '.scss', '.sass']:
            return f"/* File: {filename} ({extension}) */\n"
        elif ext in ['.sql']:
            return f"-- File: {filename} ({extension})\n"
        else:
            return f"File: {filename} ({extension})\n"
    
    def ensure_gitignore_entry(self, entry: str, gitignore_path: str = ".gitignore") -> bool:
        """Ensure an entry exists in .gitignore file"""
        try:
            gitignore_file = Path(gitignore_path)
            
            # Read existing content
            existing_content = ""
            if gitignore_file.exists():
                existing_content = gitignore_file.read_text(encoding='utf-8')
            
            # Check if entry already exists
            if entry.strip() in existing_content:
                return True
            
            # Add entry
            with open(gitignore_file, 'a', encoding='utf-8') as f:
                if existing_content and not existing_content.endswith('\n'):
                    f.write('\n')
                f.write(f'\n# API Keys and Secrets\n{entry}\n')
            
            return True
            
        except Exception as e:
            print(f"Warning: Could not update .gitignore: {e}")
            return False
    
    def find_files(self, 
                  search_paths: List[Path], 
                  pattern: str = "*", 
                  recursive: bool = True,
                  include_hidden: bool = False) -> List[Path]:
        """Find files matching pattern in search paths"""
        found_files = []
        
        for search_path in search_paths:
            if not search_path.exists():
                continue
            
            try:
                if recursive:
                    files = search_path.rglob(pattern)
                else:
                    files = search_path.glob(pattern)
                
                for file_path in files:
                    if (file_path.is_file() and
                        (include_hidden or not file_path.name.startswith('.')) and
                        self.is_supported_file(file_path)):
                        found_files.append(file_path)
                        
            except Exception as e:
                print(f"Warning: Error searching in {search_path}: {e}")
        
        return sorted(found_files)


class BackupManager:
    """Manager for creating and maintaining backups"""
    
    def __init__(self, backup_dir: Path, max_backups: int = 10):
        """
        Initialize backup manager
        
        Args:
            backup_dir: Directory to store backups
            max_backups: Maximum number of backups to keep
        """
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.max_backups = max_backups
    
    def create_backup(self, source_file: Path, backup_prefix: str = "backup") -> Optional[Path]:
        """Create a backup of the source file"""
        if not source_file.exists():
            return None
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{backup_prefix}_{timestamp}.{source_file.suffix.lstrip('.')}"
        backup_path = self.backup_dir / backup_name
        
        try:
            shutil.copy2(source_file, backup_path)
            self._cleanup_old_backups(backup_prefix)
            return backup_path
        except Exception as e:
            print(f"Warning: Failed to create backup: {e}")
            return None
    
    def _cleanup_old_backups(self, backup_prefix: str):
        """Remove old backups keeping only the most recent ones"""
        try:
            backups = sorted(
                self.backup_dir.glob(f"{backup_prefix}_*.json"),
                key=lambda x: x.stat().st_mtime,
                reverse=True
            )
            
            # Remove old backups
            for old_backup in backups[self.max_backups:]:
                old_backup.unlink()
                
        except Exception as e:
            print(f"Warning: Error cleaning up old backups: {e}")
    
    def list_backups(self, backup_prefix: str = None) -> List[Dict[str, Any]]:
        """List all backups with their information"""
        pattern = f"{backup_prefix}_*" if backup_prefix else "*"
        backups = []
        
        for backup_file in self.backup_dir.glob(pattern):
            if backup_file.is_file():
                stat = backup_file.stat()
                backups.append({
                    "name": backup_file.name,
                    "path": backup_file,
                    "size": stat.st_size,
                    "size_human": FileHelper(set()).format_file_size(stat.st_size),
                    "created": datetime.fromtimestamp(stat.st_ctime),
                    "modified": datetime.fromtimestamp(stat.st_mtime)
                })
        
        return sorted(backups, key=lambda x: x["modified"], reverse=True)
    
    def restore_backup(self, backup_path: Path, target_path: Path) -> bool:
        """Restore a backup to the target location"""
        try:
            if backup_path.exists():
                shutil.copy2(backup_path, target_path)
                return True
            return False
        except Exception as e:
            print(f"Error restoring backup: {e}")
            return False


class ProgressIndicator:
    """Simple progress indicator for long-running operations"""
    
    def __init__(self, total: int = 100, width: int = 50, show_percentage: bool = True):
        """
        Initialize progress indicator
        
        Args:
            total: Total number of steps
            width: Width of the progress bar
            show_percentage: Whether to show percentage
        """
        self.total = total
        self.current = 0
        self.width = width
        self.show_percentage = show_percentage
        self.start_time = datetime.now()
    
    def update(self, amount: int = 1):
        """Update progress by the specified amount"""
        self.current = min(self.current + amount, self.total)
        self._display()
    
    def _display(self):
        """Display current progress"""
        if self.total <= 0:
            return
        
        percentage = self.current / self.total
        filled_width = int(self.width * percentage)
        
        bar = '█' * filled_width + '░' * (self.width - filled_width)
        
        if self.show_percentage:
            percentage_str = f" {percentage * 100:.1f}%"
        else:
            percentage_str = ""
        
        # Calculate elapsed time and ETA
        elapsed = datetime.now() - self.start_time
        if self.current > 0:
            eta = elapsed * (self.total - self.current) / self.current
            eta_str = f" ETA: {eta.seconds}s"
        else:
            eta_str = ""
        
        print(f"\r[{bar}]{percentage_str}{eta_str}", end="", flush=True)
        
        if self.current >= self.total:
            print()  # New line when complete


def format_timestamp(timestamp: Union[str, datetime], format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """Format timestamp string or datetime object"""
    if isinstance(timestamp, str):
        try:
            dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except:
            return timestamp
    else:
        dt = timestamp
    
    return dt.strftime(format_str)


def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
    """Truncate text to maximum length with suffix"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def calculate_file_hash(file_path: Path, algorithm: str = "md5") -> str:
    """Calculate file hash using specified algorithm"""
    hash_algo = hashlib.new(algorithm)
    
    try:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_algo.update(chunk)
        return hash_algo.hexdigest()
    except Exception:
        return ""


def get_system_info() -> Dict[str, Any]:
    """Get basic system information"""
    import platform
    
    return {
        "platform": platform.system(),
        "platform_version": platform.version(),
        "architecture": platform.architecture()[0],
        "python_version": platform.python_version(),
        "hostname": platform.node(),
        "user": os.getenv('USER', os.getenv('USERNAME', 'unknown')),
        "terminal_size": shutil.get_terminal_size((80, 24)),
        "supports_color": sys.stdout.isatty() and os.getenv('TERM', '') != 'dumb'
    }


def create_temp_directory(prefix: str = "claude_agent_") -> Path:
    """Create a temporary directory"""
    temp_dir = tempfile.mkdtemp(prefix=prefix)
    return Path(temp_dir)


def safe_json_load(file_path: Path, default: Any = None) -> Any:
    """Safely load JSON file with fallback to default"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default


def safe_json_save(data: Any, file_path: Path) -> bool:
    """Safely save data to JSON file"""
    try:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Error saving JSON to {file_path}: {e}")
        return False


def validate_agent_id(agent_id: str) -> Tuple[bool, str]:
    """Validate agent ID format"""
    if not agent_id:
        return False, "Agent ID cannot be empty"
    
    if len(agent_id) < 2:
        return False, "Agent ID must be at least 2 characters long"
    
    if len(agent_id) > 50:
        return False, "Agent ID must be 50 characters or less"
    
    # Allow letters, numbers, hyphens, and underscores
    if not re.match(r'^[a-zA-Z0-9_-]+$', agent_id):
        return False, "Agent ID can only contain letters, numbers, hyphens, and underscores"
    
    # Must start with a letter or number
    if not agent_id[0].isalnum():
        return False, "Agent ID must start with a letter or number"
    
    return True, "Valid agent ID"


def parse_time_duration(duration_str: str) -> Optional[timedelta]:
    """Parse duration string like '1h', '30m', '2d' into timedelta"""
    if not duration_str:
        return None
    
    pattern = r'^(\d+)([smhd])$'
    match = re.match(pattern, duration_str.lower())
    
    if not match:
        return None
    
    value, unit = match.groups()
    value = int(value)
    
    if unit == 's':
        return timedelta(seconds=value)
    elif unit == 'm':
        return timedelta(minutes=value)
    elif unit == 'h':
        return timedelta(hours=value)
    elif unit == 'd':
        return timedelta(days=value)
    
    return None


def mask_sensitive_data(text: str, mask_char: str = "*") -> str:
    """Mask potentially sensitive data in text"""
    # This is a basic implementation - in production you'd want more sophisticated detection
    patterns = [
        (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', lambda m: f"{m.group()[:2]}***{m.group()[-4:]}"),
        (r'\b\d{3}-?\d{3}-?\d{4}\b', "***-***-****"),
        (r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b', "**** **** **** ****"),
    ]
    
    result = text
    for pattern, replacement in patterns:
        if callable(replacement):
            result = re.sub(pattern, replacement, result)
        else:
            result = re.sub(pattern, replacement, result)
    
    return result