# Comprehensive Logging Configuration for AI-Powered Project Management SaaS
import logging
import logging.handlers
import json
import os
import sys
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

class JsonFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging"""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON"""
        log_entry = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
        }
        
        # Add exception information if present
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)
        
        # Add extra fields if present
        if hasattr(record, 'user_id'):
            log_entry['user_id'] = record.user_id
        if hasattr(record, 'project_id'):
            log_entry['project_id'] = record.project_id
        if hasattr(record, 'request_id'):
            log_entry['request_id'] = record.request_id
        if hasattr(record, 'agent_name'):
            log_entry['agent_name'] = record.agent_name
        if hasattr(record, 'error_id'):
            log_entry['error_id'] = record.error_id
        
        return json.dumps(log_entry, default=str)

class ContextFilter(logging.Filter):
    """Filter to add contextual information to log records"""
    
    def __init__(self):
        super().__init__()
        self.context = {}
    
    def set_context(self, **kwargs):
        """Set context information"""
        self.context.update(kwargs)
    
    def clear_context(self):
        """Clear context information"""
        self.context.clear()
    
    def filter(self, record):
        """Add context information to log record"""
        for key, value in self.context.items():
            setattr(record, key, value)
        return True

class SaaSLoggerConfig:
    """Configuration class for SaaS logging setup"""
    
    def __init__(self, 
                 log_dir: str = "./logs",
                 log_level: str = "INFO",
                 max_file_size: int = 10 * 1024 * 1024,  # 10MB
                 backup_count: int = 5,
                 console_logging: bool = True,
                 json_logging: bool = True):
        
        self.log_dir = Path(log_dir)
        self.log_level = getattr(logging, log_level.upper())
        self.max_file_size = max_file_size
        self.backup_count = backup_count
        self.console_logging = console_logging
        self.json_logging = json_logging
        
        # Create log directory if it doesn't exist
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize context filter
        self.context_filter = ContextFilter()
        
        # Setup logging
        self.setup_logging()
    
    def setup_logging(self):
        """Setup comprehensive logging configuration"""
        
        # Clear existing handlers to avoid duplicates
        root_logger = logging.getLogger()
        for handler in root_logger.handlers[:]:
            root_logger.removeHandler(handler)
        
        # Set root logger level
        root_logger.setLevel(self.log_level)
        
        # Create formatters
        console_formatter = logging.Formatter(
            fmt='%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        json_formatter = JsonFormatter()
        
        # Console handler
        if self.console_logging:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(self.log_level)
            console_handler.setFormatter(console_formatter)
            console_handler.addFilter(self.context_filter)
            root_logger.addHandler(console_handler)
        
        # Main application log file (rotating)
        app_handler = logging.handlers.RotatingFileHandler(
            filename=self.log_dir / "app.log",
            maxBytes=self.max_file_size,
            backupCount=self.backup_count,
            encoding='utf-8'
        )
        app_handler.setLevel(self.log_level)
        app_handler.setFormatter(console_formatter if not self.json_logging else json_formatter)
        app_handler.addFilter(self.context_filter)
        root_logger.addHandler(app_handler)
        
        # Error log file (errors and critical only)
        error_handler = logging.handlers.RotatingFileHandler(
            filename=self.log_dir / "errors.log",
            maxBytes=self.max_file_size,
            backupCount=self.backup_count,
            encoding='utf-8'
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(json_formatter)
        error_handler.addFilter(self.context_filter)
        root_logger.addHandler(error_handler)
        
        # API access log
        api_logger = logging.getLogger('api')
        api_handler = logging.handlers.RotatingFileHandler(
            filename=self.log_dir / "api_access.log",
            maxBytes=self.max_file_size,
            backupCount=self.backup_count,
            encoding='utf-8'
        )
        api_handler.setLevel(logging.INFO)
        api_handler.setFormatter(json_formatter)
        api_handler.addFilter(self.context_filter)
        api_logger.addHandler(api_handler)
        api_logger.propagate = False
        
        # AI Agents log
        agents_logger = logging.getLogger('agents')
        agents_handler = logging.handlers.RotatingFileHandler(
            filename=self.log_dir / "ai_agents.log",
            maxBytes=self.max_file_size,
            backupCount=self.backup_count,
            encoding='utf-8'
        )
        agents_handler.setLevel(logging.INFO)
        agents_handler.setFormatter(json_formatter)
        agents_handler.addFilter(self.context_filter)
        agents_logger.addHandler(agents_handler)
        agents_logger.propagate = False
        
        # Database log
        db_logger = logging.getLogger('database')
        db_handler = logging.handlers.RotatingFileHandler(
            filename=self.log_dir / "database.log",
            maxBytes=self.max_file_size,
            backupCount=self.backup_count,
            encoding='utf-8'
        )
        db_handler.setLevel(logging.INFO)
        db_handler.setFormatter(json_formatter)
        db_handler.addFilter(self.context_filter)
        db_logger.addHandler(db_handler)
        db_logger.propagate = False
        
        # Security log
        security_logger = logging.getLogger('security')
        security_handler = logging.handlers.RotatingFileHandler(
            filename=self.log_dir / "security.log",
            maxBytes=self.max_file_size,
            backupCount=self.backup_count,
            encoding='utf-8'
        )
        security_handler.setLevel(logging.WARNING)
        security_handler.setFormatter(json_formatter)
        security_handler.addFilter(self.context_filter)
        security_logger.addHandler(security_handler)
        security_logger.propagate = False
        
        # Performance log
        perf_logger = logging.getLogger('performance')
        perf_handler = logging.handlers.RotatingFileHandler(
            filename=self.log_dir / "performance.log",
            maxBytes=self.max_file_size,
            backupCount=self.backup_count,
            encoding='utf-8'
        )
        perf_handler.setLevel(logging.INFO)
        perf_handler.setFormatter(json_formatter)
        perf_handler.addFilter(self.context_filter)
        perf_logger.addHandler(perf_handler)
        perf_logger.propagate = False
        
        # Suppress noisy third-party loggers
        logging.getLogger('urllib3').setLevel(logging.WARNING)
        logging.getLogger('httpx').setLevel(logging.WARNING)
        logging.getLogger('httpcore').setLevel(logging.WARNING)
        logging.getLogger('asyncio').setLevel(logging.WARNING)
        
        print(f"Logging initialized - Level: {logging.getLevelName(self.log_level)}, Directory: {self.log_dir}")
    
    def set_context(self, **kwargs):
        """Set logging context"""
        self.context_filter.set_context(**kwargs)
    
    def clear_context(self):
        """Clear logging context"""
        self.context_filter.clear_context()
    
    def get_logger(self, name: str) -> logging.Logger:
        """Get logger with proper configuration"""
        return logging.getLogger(name)

class LoggingContextManager:
    """Context manager for setting logging context"""
    
    def __init__(self, config: SaaSLoggerConfig, **context):
        self.config = config
        self.context = context
        self.previous_context = {}
    
    def __enter__(self):
        # Save previous context
        self.previous_context = self.config.context_filter.context.copy()
        
        # Set new context
        self.config.set_context(**self.context)
        
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        # Restore previous context
        self.config.context_filter.context = self.previous_context

class PerformanceLogger:
    """Logger for performance metrics"""
    
    def __init__(self):
        self.logger = logging.getLogger('performance')
    
    def log_api_call(self, 
                     endpoint: str, 
                     method: str, 
                     response_time: float,
                     status_code: int,
                     user_id: Optional[str] = None,
                     request_size: Optional[int] = None,
                     response_size: Optional[int] = None):
        """Log API call performance"""
        
        extra_data = {
            'endpoint': endpoint,
            'method': method,
            'response_time_ms': round(response_time * 1000, 2),
            'status_code': status_code,
            'user_id': user_id,
            'request_size_bytes': request_size,
            'response_size_bytes': response_size,
            'type': 'api_call'
        }
        
        # Filter out None values
        extra_data = {k: v for k, v in extra_data.items() if v is not None}
        
        self.logger.info(
            f"API {method} {endpoint} - {status_code} - {response_time*1000:.2f}ms",
            extra=extra_data
        )
    
    def log_database_query(self, 
                          query_type: str,
                          table_name: str,
                          execution_time: float,
                          rows_affected: Optional[int] = None):
        """Log database query performance"""
        
        extra_data = {
            'query_type': query_type,
            'table_name': table_name,
            'execution_time_ms': round(execution_time * 1000, 2),
            'rows_affected': rows_affected,
            'type': 'database_query'
        }
        
        self.logger.info(
            f"DB {query_type} {table_name} - {execution_time*1000:.2f}ms - {rows_affected} rows",
            extra=extra_data
        )
    
    def log_ai_agent_execution(self, 
                              agent_name: str,
                              operation: str,
                              execution_time: float,
                              success: bool,
                              error_message: Optional[str] = None):
        """Log AI agent execution performance"""
        
        extra_data = {
            'agent_name': agent_name,
            'operation': operation,
            'execution_time_ms': round(execution_time * 1000, 2),
            'success': success,
            'error_message': error_message,
            'type': 'ai_agent_execution'
        }
        
        level = logging.INFO if success else logging.WARNING
        message = f"Agent {agent_name} {operation} - {'SUCCESS' if success else 'FAILED'} - {execution_time*1000:.2f}ms"
        
        if error_message:
            message += f" - {error_message}"
        
        self.logger.log(level, message, extra=extra_data)

class SecurityLogger:
    """Logger for security events"""
    
    def __init__(self):
        self.logger = logging.getLogger('security')
    
    def log_auth_attempt(self, 
                        username: str,
                        ip_address: str,
                        success: bool,
                        failure_reason: Optional[str] = None):
        """Log authentication attempt"""
        
        extra_data = {
            'username': username,
            'ip_address': ip_address,
            'success': success,
            'failure_reason': failure_reason,
            'type': 'auth_attempt'
        }
        
        level = logging.INFO if success else logging.WARNING
        message = f"Auth {'SUCCESS' if success else 'FAILED'} - {username}@{ip_address}"
        
        if failure_reason:
            message += f" - {failure_reason}"
        
        self.logger.log(level, message, extra=extra_data)
    
    def log_suspicious_activity(self, 
                               activity_type: str,
                               description: str,
                               user_id: Optional[str] = None,
                               ip_address: Optional[str] = None,
                               severity: str = 'medium'):
        """Log suspicious activity"""
        
        extra_data = {
            'activity_type': activity_type,
            'description': description,
            'user_id': user_id,
            'ip_address': ip_address,
            'severity': severity,
            'type': 'suspicious_activity'
        }
        
        self.logger.warning(f"SUSPICIOUS: {activity_type} - {description}", extra=extra_data)
    
    def log_permission_violation(self, 
                                user_id: str,
                                resource: str,
                                action: str,
                                ip_address: Optional[str] = None):
        """Log permission violation"""
        
        extra_data = {
            'user_id': user_id,
            'resource': resource,
            'action': action,
            'ip_address': ip_address,
            'type': 'permission_violation'
        }
        
        self.logger.warning(f"PERMISSION DENIED - {user_id} -> {action} on {resource}", extra=extra_data)

# Global logger configuration instance
_logger_config: Optional[SaaSLoggerConfig] = None
_performance_logger: Optional[PerformanceLogger] = None
_security_logger: Optional[SecurityLogger] = None

def initialize_logging(log_dir: str = "./logs",
                      log_level: str = "INFO",
                      max_file_size: int = 10 * 1024 * 1024,
                      backup_count: int = 5,
                      console_logging: bool = True,
                      json_logging: bool = True) -> SaaSLoggerConfig:
    """Initialize logging configuration"""
    global _logger_config, _performance_logger, _security_logger
    
    _logger_config = SaaSLoggerConfig(
        log_dir=log_dir,
        log_level=log_level,
        max_file_size=max_file_size,
        backup_count=backup_count,
        console_logging=console_logging,
        json_logging=json_logging
    )
    
    _performance_logger = PerformanceLogger()
    _security_logger = SecurityLogger()
    
    return _logger_config

def get_logger(name: str) -> logging.Logger:
    """Get configured logger"""
    if _logger_config:
        return _logger_config.get_logger(name)
    return logging.getLogger(name)

def get_performance_logger() -> PerformanceLogger:
    """Get performance logger"""
    if _performance_logger:
        return _performance_logger
    raise RuntimeError("Logging not initialized. Call initialize_logging() first.")

def get_security_logger() -> SecurityLogger:
    """Get security logger"""
    if _security_logger:
        return _security_logger
    raise RuntimeError("Logging not initialized. Call initialize_logging() first.")

def set_logging_context(**kwargs):
    """Set logging context"""
    if _logger_config:
        _logger_config.set_context(**kwargs)

def clear_logging_context():
    """Clear logging context"""
    if _logger_config:
        _logger_config.clear_context()

def logging_context(**kwargs):
    """Context manager for logging context"""
    if _logger_config:
        return LoggingContextManager(_logger_config, **kwargs)
    
    # Fallback context manager that does nothing
    class NullContext:
        def __enter__(self): return self
        def __exit__(self, *args): pass
    
    return NullContext()

# Example usage
if __name__ == "__main__":
    # Initialize logging
    config = initialize_logging(
        log_dir="./logs",
        log_level="DEBUG",
        console_logging=True,
        json_logging=True
    )
    
    # Get loggers
    app_logger = get_logger(__name__)
    perf_logger = get_performance_logger()
    sec_logger = get_security_logger()
    
    # Test logging
    with logging_context(user_id="test_user", project_id="test_project"):
        app_logger.info("Application started successfully")
        app_logger.debug("Debug message with context")
        
        try:
            raise ValueError("Test error")
        except Exception as e:
            app_logger.error("Test error occurred", exc_info=True)
    
    # Test performance logging
    perf_logger.log_api_call("/api/projects", "GET", 0.123, 200, user_id="test_user")
    
    # Test security logging
    sec_logger.log_auth_attempt("testuser", "192.168.1.1", True)
    sec_logger.log_suspicious_activity("multiple_failed_logins", "5 failed attempts in 1 minute", ip_address="192.168.1.100")
    
    print("Logging test completed. Check logs directory for output files.")