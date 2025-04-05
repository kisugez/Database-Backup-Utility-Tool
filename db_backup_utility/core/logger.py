"""
Logger configuration module using betterstack-compatible logging.

This module sets up structured logging for all backup and restore operations.
"""

import logging
import sys
from typing import Optional
from datetime import datetime


class ColoredFormatter(logging.Formatter):
    """
    Custom formatter that adds colors to log levels for better readability.
    
    This formatter works on all platforms but colors are only visible on
    terminals that support ANSI color codes.
    """
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
    }
    RESET = '\033[0m'
    
    def format(self, record):
        """Format the log record with colors."""
        # Add color to levelname
        levelname = record.levelname
        if levelname in self.COLORS:
            record.levelname = f"{self.COLORS[levelname]}{levelname}{self.RESET}"
        
        # Format the message
        formatted = super().format(record)
        
        return formatted


def setup_logger(
    name: str = "db_backup_utility",
    level: int = logging.INFO,
    log_file: Optional[str] = None,
    betterstack_token: Optional[str] = None
) -> logging.Logger:
    """
    Set up and configure the logger for the application.
    
    This function creates a logger with console output and optional file output.
    It also supports integration with Betterstack (Logtail) for centralized logging.
    
    Args:
        name: Name of the logger (default: "db_backup_utility")
        level: Logging level (default: logging.INFO)
        log_file: Optional path to log file for persistent logging
        betterstack_token: Optional Betterstack (Logtail) source token
        
    Returns:
        Configured logger instance
        
    Example:
        >>> logger = setup_logger(level=logging.DEBUG, log_file="backup.log")
        >>> logger.info("Starting backup operation")
    """
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(level)
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # Console handler with colored output
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_formatter = ColoredFormatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler (optional)
    if log_file:
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(level)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    # Betterstack/Logtail handler (optional)
    if betterstack_token:
        try:
            from logtail import LogtailHandler
            logtail_handler = LogtailHandler(source_token=betterstack_token)
            logtail_handler.setLevel(level)
            logger.addHandler(logtail_handler)
            logger.info("Betterstack logging enabled")
        except ImportError:
            logger.warning(
                "logtail-python not installed. "
                "Install with: pip install logtail-python"
            )
    
    return logger


def get_logger(name: str = "db_backup_utility") -> logging.Logger:
    """
    Get an existing logger instance.
    
    Args:
        name: Name of the logger to retrieve
        
    Returns:
        Logger instance
    """
    return logging.getLogger(name)
