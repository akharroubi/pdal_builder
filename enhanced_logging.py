import os
import sys
import time
import psutil
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional
from PySide6.QtCore import QObject, Signal


class PerformanceMetrics:
    """Track performance metrics for pipeline execution."""
    
    def __init__(self):
        self.start_time = None
        self.end_time = None
        self.start_memory = None
        self.end_memory = None
        self.peak_memory = None
        self.process = psutil.Process()
    
    def start(self):
        """Start tracking metrics."""
        self.start_time = time.time()
        self.start_memory = self.process.memory_info().rss / (1024 * 1024)  # MB
        self.peak_memory = self.start_memory
    
    def update_peak_memory(self):
        """Update peak memory usage."""
        current_memory = self.process.memory_info().rss / (1024 * 1024)
        if current_memory > self.peak_memory:
            self.peak_memory = current_memory
    
    def end(self):
        """Stop tracking and calculate final metrics."""
        self.end_time = time.time()
        self.end_memory = self.process.memory_info().rss / (1024 * 1024)
        self.update_peak_memory()
    
    def get_elapsed_time(self) -> float:
        """Get elapsed time in seconds."""
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        elif self.start_time:
            return time.time() - self.start_time
        return 0.0
    
    def get_memory_usage(self) -> dict:
        """Get memory usage statistics."""
        return {
            'start_mb': round(self.start_memory, 2) if self.start_memory else 0,
            'end_mb': round(self.end_memory, 2) if self.end_memory else 0,
            'peak_mb': round(self.peak_memory, 2) if self.peak_memory else 0,
            'delta_mb': round((self.end_memory - self.start_memory), 2) if self.end_memory and self.start_memory else 0
        }
    
    def get_summary(self) -> str:
        """Get a formatted summary of metrics."""
        elapsed = self.get_elapsed_time()
        memory = self.get_memory_usage()
        
        summary = [
            f"Execution Time: {elapsed:.2f} seconds ({elapsed/60:.2f} minutes)",
            f"Memory Usage:",
            f"  Start: {memory['start_mb']} MB",
            f"  End: {memory['end_mb']} MB",
            f"  Peak: {memory['peak_mb']} MB",
            f"  Delta: {memory['delta_mb']:+.2f} MB"
        ]
        
        return "\n".join(summary)


class EnhancedLogger(QObject):
    """Enhanced logging system with file export and performance tracking."""
    
    log_signal = Signal(str, str)  # message, level
    
    def __init__(self, log_dir: str = None):
        super().__init__()
        
        # Setup log directory
        if log_dir is None:
            log_dir = os.path.join(os.path.dirname(__file__), 'logs')
        
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # Setup logging
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = self.log_dir / f"pdal_pipeline_{self.session_id}.log"
        
        # Configure logger
        self.logger = logging.getLogger(f"PDALPipeline_{self.session_id}")
        self.logger.setLevel(logging.DEBUG)
        
        # File handler
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)
        
        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter('%(levelname)s: %(message)s')
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # Performance metrics
        self.metrics = PerformanceMetrics()
        
        # Log session start
        self.info("=" * 80)
        self.info("PDAL Pipeline Builder - Session Started")
        self.info(f"Session ID: {self.session_id}")
        self.info(f"Log File: {self.log_file}")
        self.info("=" * 80)
    
    def debug(self, message: str):
        """Log debug message."""
        self.logger.debug(message)
        self.log_signal.emit(message, "debug")
    
    def info(self, message: str):
        """Log info message."""
        self.logger.info(message)
        self.log_signal.emit(message, "info")
    
    def warning(self, message: str):
        """Log warning message."""
        self.logger.warning(message)
        self.log_signal.emit(message, "warning")
    
    def error(self, message: str):
        """Log error message."""
        self.logger.error(message)
        self.log_signal.emit(message, "error")
    
    def critical(self, message: str):
        """Log critical message."""
        self.logger.critical(message)
        self.log_signal.emit(message, "critical")
    
    def log_validation_result(self, result):
        """Log a validation result."""
        level_map = {
            'error': self.error,
            'warning': self.warning,
            'info': self.info
        }
        
        log_func = level_map.get(result.severity, self.info)
        log_func(f"[VALIDATION] {result.message}")
        
        if result.details:
            self.debug(f"  Details: {result.details}")
    
    def log_pipeline_start(self, pipeline_name: str = "Unknown"):
        """Log the start of a pipeline execution."""
        self.info("")
        self.info("▶ " + "=" * 78)
        self.info(f"▶ PIPELINE EXECUTION STARTED: {pipeline_name}")
        self.info("▶ " + "=" * 78)
        self.metrics.start()
        self.info(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        # Log system info
        mem = psutil.virtual_memory()
        self.info(f"System Memory: {mem.available / (1024**3):.2f} GB available / {mem.total / (1024**3):.2f} GB total")
    
    def log_pipeline_stage(self, stage_name: str, stage_number: int, total_stages: int):
        """Log a pipeline stage."""
        self.info(f"[Stage {stage_number}/{total_stages}] {stage_name}")
        self.metrics.update_peak_memory()
    
    def log_pipeline_end(self, success: bool, pipeline_name: str = "Unknown"):
        """Log the end of a pipeline execution."""
        self.metrics.end()
        
        self.info("")
        if success:
            self.info("✓ " + "=" * 78)
            self.info(f"✓ PIPELINE COMPLETED SUCCESSFULLY: {pipeline_name}")
            self.info("✓ " + "=" * 78)
        else:
            self.error("✗ " + "=" * 78)
            self.error(f"✗ PIPELINE FAILED: {pipeline_name}")
            self.error("✗ " + "=" * 78)
        
        self.info(f"End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.info("")
        self.info("Performance Metrics:")
        self.info(self.metrics.get_summary())
        self.info("=" * 80)
    
    def log_file_operation(self, operation: str, filepath: str, success: bool = True):
        """Log a file operation."""
        status = "✓" if success else "✗"
        level = self.info if success else self.error
        level(f"{status} {operation}: {filepath}")
    
    def export_log_summary(self, output_path: str = None) -> str:
        """Export a summary log to a separate file."""
        if output_path is None:
            output_path = self.log_dir / f"pdal_summary_{self.session_id}.txt"
        
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("PDAL Pipeline Builder - Execution Summary\n")
                f.write("=" * 80 + "\n")
                f.write(f"Session ID: {self.session_id}\n")
                f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Full Log: {self.log_file}\n")
                f.write("=" * 80 + "\n\n")
                
                # Read and filter log file for important messages
                if self.log_file.exists():
                    with open(self.log_file, 'r', encoding='utf-8') as log:
                        for line in log:
                            # Include errors, warnings, and important info
                            if any(x in line for x in ['ERROR', 'WARNING', 'CRITICAL', 'STARTED', 'COMPLETED', 'FAILED', 'Performance']):
                                f.write(line)
                
                f.write("\n" + "=" * 80 + "\n")
                f.write("End of Summary\n")
                f.write("=" * 80 + "\n")
            
            self.info(f"Summary exported to: {output_path}")
            return str(output_path)
        
        except Exception as e:
            self.error(f"Failed to export summary: {str(e)}")
            return ""
    
    def get_log_file_path(self) -> str:
        """Get the path to the current log file."""
        return str(self.log_file)
    
    def cleanup_old_logs(self, days_to_keep: int = 30):
        """Remove log files older than specified days."""
        try:
            cutoff_time = time.time() - (days_to_keep * 24 * 60 * 60)
            removed_count = 0
            
            for log_file in self.log_dir.glob("pdal_*.log"):
                if log_file.stat().st_mtime < cutoff_time:
                    log_file.unlink()
                    removed_count += 1
            
            if removed_count > 0:
                self.info(f"Cleaned up {removed_count} old log files (older than {days_to_keep} days)")
        
        except Exception as e:
            self.warning(f"Error cleaning up old logs: {str(e)}")


class LogExportDialog:
    """Helper for exporting logs with different formats."""
    
    @staticmethod
    def export_to_html(log_file_path: str, output_path: str):
        """Export log to HTML format with syntax highlighting."""
        try:
            with open(log_file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            html = ['<!DOCTYPE html>',
                    '<html>',
                    '<head>',
                    '<meta charset="UTF-8">',
                    '<title>PDAL Pipeline Log</title>',
                    '<style>',
                    'body { font-family: Consolas, monospace; background: #1e1e1e; color: #d4d4d4; padding: 20px; }',
                    '.log-line { margin: 2px 0; }',
                    '.ERROR { color: #f44336; font-weight: bold; }',
                    '.WARNING { color: #ff9800; }',
                    '.INFO { color: #4caf50; }',
                    '.DEBUG { color: #888; }',
                    '.timestamp { color: #888; }',
                    '</style>',
                    '</head>',
                    '<body>',
                    '<h1>PDAL Pipeline Execution Log</h1>']
            
            for line in lines:
                css_class = ''
                if 'ERROR' in line:
                    css_class = 'ERROR'
                elif 'WARNING' in line:
                    css_class = 'WARNING'
                elif 'INFO' in line:
                    css_class = 'INFO'
                elif 'DEBUG' in line:
                    css_class = 'DEBUG'
                
                html.append(f'<div class="log-line {css_class}">{line.rstrip()}</div>')
            
            html.extend(['</body>', '</html>'])
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(html))
            
            return True
        
        except Exception as e:
            print(f"Error exporting to HTML: {str(e)}")
            return False
