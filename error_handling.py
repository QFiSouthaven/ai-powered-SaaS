# Advanced Error Handling System for AI-Powered Project Management SaaS
import json
import logging
import traceback
import asyncio
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, List, Callable, Union
from dataclasses import dataclass, asdict
from enum import Enum
from functools import wraps
from contextlib import contextmanager
import time

# Configure logging
logger = logging.getLogger(__name__)

class ErrorSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class ErrorCategory(Enum):
    SYSTEM = "system"
    DATABASE = "database"
    API = "api"
    AI_AGENT = "ai_agent"
    AUTHENTICATION = "authentication"
    VALIDATION = "validation"
    NETWORK = "network"
    BUSINESS_LOGIC = "business_logic"

@dataclass
class ErrorContext:
    """Context information for error tracking"""
    user_id: Optional[str] = None
    project_id: Optional[str] = None
    request_id: Optional[str] = None
    endpoint: Optional[str] = None
    method: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    timestamp: datetime = None
    additional_data: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()
        if self.additional_data is None:
            self.additional_data = {}

@dataclass
class ErrorDetails:
    """Detailed error information"""
    error_id: str
    severity: ErrorSeverity
    category: ErrorCategory
    title: str
    description: str
    exception_type: str
    exception_message: str
    stack_trace: str
    context: ErrorContext
    timestamp: datetime
    resolved: bool = False
    resolution_notes: Optional[str] = None
    retry_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        result = asdict(self)
        result['severity'] = self.severity.value
        result['category'] = self.category.value
        result['timestamp'] = self.timestamp.isoformat()
        result['context']['timestamp'] = self.context.timestamp.isoformat()
        return result

class RetryConfig:
    """Configuration for retry logic"""
    def __init__(self, max_retries: int = 3, base_delay: float = 1.0, 
                 max_delay: float = 60.0, exponential_backoff: bool = True):
        self.max_retries = max_retries
        self.base_delay = base_delay
        self.max_delay = max_delay
        self.exponential_backoff = exponential_backoff

class CircuitBreakerConfig:
    """Configuration for circuit breaker pattern"""
    def __init__(self, failure_threshold: int = 5, recovery_timeout: float = 60.0, 
                 expected_exception: type = Exception):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.expected_exception = expected_exception

class CircuitBreakerState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

class CircuitBreaker:
    """Circuit breaker implementation for fault tolerance"""
    
    def __init__(self, config: CircuitBreakerConfig):
        self.config = config
        self.state = CircuitBreakerState.CLOSED
        self.failure_count = 0
        self.last_failure_time = None
        self.success_count = 0
        
    def can_execute(self) -> bool:
        """Check if operation can be executed"""
        if self.state == CircuitBreakerState.CLOSED:
            return True
        elif self.state == CircuitBreakerState.OPEN:
            if time.time() - self.last_failure_time > self.config.recovery_timeout:
                self.state = CircuitBreakerState.HALF_OPEN
                self.success_count = 0
                return True
            return False
        else:  # HALF_OPEN
            return True
    
    def record_success(self):
        """Record successful operation"""
        if self.state == CircuitBreakerState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= 2:  # Require 2 successes to close
                self.state = CircuitBreakerState.CLOSED
                self.failure_count = 0
        else:
            self.failure_count = 0
    
    def record_failure(self):
        """Record failed operation"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.config.failure_threshold:
            self.state = CircuitBreakerState.OPEN

class ErrorHandler:
    """Central error handling system"""
    
    def __init__(self):
        self.error_log: List[ErrorDetails] = []
        self.error_handlers: Dict[ErrorCategory, List[Callable]] = {}
        self.retry_configs: Dict[str, RetryConfig] = {}
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        
        # Default retry configurations
        self.setup_default_retry_configs()
        
        # Setup default circuit breakers
        self.setup_default_circuit_breakers()
    
    def setup_default_retry_configs(self):
        """Setup default retry configurations for different operations"""
        self.retry_configs.update({
            'database': RetryConfig(max_retries=3, base_delay=1.0),
            'api': RetryConfig(max_retries=2, base_delay=0.5),
            'ai_agent': RetryConfig(max_retries=2, base_delay=2.0),
            'network': RetryConfig(max_retries=3, base_delay=1.0),
        })
    
    def setup_default_circuit_breakers(self):
        """Setup default circuit breakers"""
        self.circuit_breakers.update({
            'database': CircuitBreaker(CircuitBreakerConfig(failure_threshold=5, recovery_timeout=60.0)),
            'gemini_api': CircuitBreaker(CircuitBreakerConfig(failure_threshold=3, recovery_timeout=30.0)),
            'external_api': CircuitBreaker(CircuitBreakerConfig(failure_threshold=5, recovery_timeout=60.0)),
        })
    
    def register_error_handler(self, category: ErrorCategory, handler: Callable):
        """Register a custom error handler for a specific category"""
        if category not in self.error_handlers:
            self.error_handlers[category] = []
        self.error_handlers[category].append(handler)
    
    async def handle_error(self, exception: Exception, context: ErrorContext, 
                          severity: ErrorSeverity = ErrorSeverity.MEDIUM,
                          category: ErrorCategory = ErrorCategory.SYSTEM,
                          title: Optional[str] = None,
                          custom_message: Optional[str] = None) -> ErrorDetails:
        """Handle an error with comprehensive logging and processing"""
        
        # Generate error ID
        error_id = str(uuid.uuid4())
        
        # Extract error information
        exception_type = type(exception).__name__
        exception_message = str(exception)
        stack_trace = traceback.format_exc()
        
        # Create error details
        error_details = ErrorDetails(
            error_id=error_id,
            severity=severity,
            category=category,
            title=title or f"{exception_type}: {exception_message}",
            description=custom_message or exception_message,
            exception_type=exception_type,
            exception_message=exception_message,
            stack_trace=stack_trace,
            context=context,
            timestamp=datetime.utcnow()
        )
        
        # Store error
        self.error_log.append(error_details)
        
        # Log error based on severity
        log_message = f"Error {error_id}: {error_details.title}"
        if severity == ErrorSeverity.CRITICAL:
            logger.critical(log_message, exc_info=True)
        elif severity == ErrorSeverity.HIGH:
            logger.error(log_message, exc_info=True)
        elif severity == ErrorSeverity.MEDIUM:
            logger.warning(log_message)
        else:
            logger.info(log_message)
        
        # Execute custom handlers
        if category in self.error_handlers:
            for handler in self.error_handlers[category]:
                try:
                    await handler(error_details)
                except Exception as handler_error:
                    logger.error(f"Error handler failed: {str(handler_error)}", exc_info=True)
        
        # Trigger monitoring alert for critical errors
        if severity == ErrorSeverity.CRITICAL:
            try:
                from monitoring import get_health_monitor
                monitor = get_health_monitor()
                await monitor.alert_manager.create_alert(
                    severity=monitor.alert_manager.AlertSeverity.CRITICAL,
                    title=f"Critical Error: {exception_type}",
                    description=error_details.description,
                    source="error_handler",
                    metadata={"error_id": error_id, "category": category.value}
                )
            except Exception as alert_error:
                logger.error(f"Failed to create monitoring alert: {str(alert_error)}")
        
        return error_details
    
    def get_error_statistics(self, hours: int = 24) -> Dict[str, Any]:
        """Get error statistics for the specified time period"""
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        recent_errors = [e for e in self.error_log if e.timestamp >= cutoff_time]
        
        # Count by severity
        severity_counts = {severity.value: 0 for severity in ErrorSeverity}
        for error in recent_errors:
            severity_counts[error.severity.value] += 1
        
        # Count by category
        category_counts = {category.value: 0 for category in ErrorCategory}
        for error in recent_errors:
            category_counts[error.category.value] += 1
        
        # Error rate over time (hourly buckets)
        hourly_errors = {}
        for error in recent_errors:
            hour_key = error.timestamp.replace(minute=0, second=0, microsecond=0)
            hourly_errors[hour_key] = hourly_errors.get(hour_key, 0) + 1
        
        return {
            'time_period_hours': hours,
            'total_errors': len(recent_errors),
            'error_rate_per_hour': len(recent_errors) / max(hours, 1),
            'severity_distribution': severity_counts,
            'category_distribution': category_counts,
            'hourly_breakdown': {k.isoformat(): v for k, v in hourly_errors.items()},
            'critical_errors': len([e for e in recent_errors if e.severity == ErrorSeverity.CRITICAL]),
            'unresolved_errors': len([e for e in recent_errors if not e.resolved])
        }

# Global error handler instance
error_handler = ErrorHandler()

def get_error_handler() -> ErrorHandler:
    """Get the global error handler instance"""
    return error_handler

# Decorators for error handling

def handle_errors(severity: ErrorSeverity = ErrorSeverity.MEDIUM,
                 category: ErrorCategory = ErrorCategory.SYSTEM,
                 title: Optional[str] = None,
                 reraise: bool = True):
    """Decorator for automatic error handling"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            try:
                return await func(*args, **kwargs)
            except Exception as e:
                context = ErrorContext(
                    additional_data={
                        'function': func.__name__,
                        'args': str(args)[:200],  # Limit length
                        'kwargs': str(kwargs)[:200]
                    }
                )
                
                await error_handler.handle_error(
                    exception=e,
                    context=context,
                    severity=severity,
                    category=category,
                    title=title
                )
                
                if reraise:
                    raise
                return None
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                context = ErrorContext(
                    additional_data={
                        'function': func.__name__,
                        'args': str(args)[:200],
                        'kwargs': str(kwargs)[:200]
                    }
                )
                
                # For sync functions, we can't await, so we use asyncio.create_task
                loop = None
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        loop.create_task(error_handler.handle_error(
                            exception=e,
                            context=context,
                            severity=severity,
                            category=category,
                            title=title
                        ))
                except:
                    # Fallback to basic logging
                    logger.error(f"Error in {func.__name__}: {str(e)}", exc_info=True)
                
                if reraise:
                    raise
                return None
        
        return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
    return decorator

def with_retry(operation_name: str = 'default', 
               custom_config: Optional[RetryConfig] = None):
    """Decorator for automatic retry logic"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            config = custom_config or error_handler.retry_configs.get(operation_name, RetryConfig())
            
            last_exception = None
            for attempt in range(config.max_retries + 1):
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    
                    if attempt == config.max_retries:
                        break
                    
                    # Calculate delay
                    if config.exponential_backoff:
                        delay = min(config.base_delay * (2 ** attempt), config.max_delay)
                    else:
                        delay = config.base_delay
                    
                    logger.warning(f"Retry {attempt + 1}/{config.max_retries} for {func.__name__} after {delay}s delay: {str(e)}")
                    await asyncio.sleep(delay)
            
            # All retries failed
            context = ErrorContext(
                additional_data={
                    'function': func.__name__,
                    'retry_attempts': config.max_retries,
                    'operation_name': operation_name
                }
            )
            
            await error_handler.handle_error(
                exception=last_exception,
                context=context,
                severity=ErrorSeverity.HIGH,
                category=ErrorCategory.SYSTEM,
                title=f"Operation failed after {config.max_retries} retries"
            )
            
            raise last_exception
        
        return async_wrapper if asyncio.iscoroutinefunction(func) else func
    return decorator

def with_circuit_breaker(breaker_name: str):
    """Decorator for circuit breaker pattern"""
    def decorator(func):
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            breaker = error_handler.circuit_breakers.get(breaker_name)
            if not breaker:
                # If no circuit breaker configured, execute normally
                return await func(*args, **kwargs)
            
            if not breaker.can_execute():
                raise Exception(f"Circuit breaker '{breaker_name}' is open")
            
            try:
                result = await func(*args, **kwargs)
                breaker.record_success()
                return result
            except Exception as e:
                breaker.record_failure()
                raise
        
        return async_wrapper if asyncio.iscoroutinefunction(func) else func
    return decorator

@contextmanager
def error_context(**context_data):
    """Context manager for setting error context"""
    # This is a simplified version - in a real implementation,
    # you'd use contextvars or similar for proper context management
    original_context = getattr(error_context, '_current_context', None)
    error_context._current_context = ErrorContext(additional_data=context_data)
    try:
        yield error_context._current_context
    finally:
        error_context._current_context = original_context

# Utility functions for common error scenarios

async def handle_database_error(exception: Exception, operation: str, 
                               context: ErrorContext) -> ErrorDetails:
    """Handle database-specific errors"""
    return await error_handler.handle_error(
        exception=exception,
        context=context,
        severity=ErrorSeverity.HIGH,
        category=ErrorCategory.DATABASE,
        title=f"Database Error: {operation}",
        custom_message=f"Database operation '{operation}' failed: {str(exception)}"
    )

async def handle_ai_agent_error(exception: Exception, agent_name: str,
                               context: ErrorContext) -> ErrorDetails:
    """Handle AI agent specific errors"""
    return await error_handler.handle_error(
        exception=exception,
        context=context,
        severity=ErrorSeverity.HIGH,
        category=ErrorCategory.AI_AGENT,
        title=f"AI Agent Error: {agent_name}",
        custom_message=f"AI agent '{agent_name}' encountered an error: {str(exception)}"
    )

async def handle_api_error(exception: Exception, endpoint: str,
                          context: ErrorContext) -> ErrorDetails:
    """Handle API-specific errors"""
    return await error_handler.handle_error(
        exception=exception,
        context=context,
        severity=ErrorSeverity.MEDIUM,
        category=ErrorCategory.API,
        title=f"API Error: {endpoint}",
        custom_message=f"API endpoint '{endpoint}' failed: {str(exception)}"
    )

# Custom exception classes for better error categorization

class SaaSException(Exception):
    """Base exception for SaaS application"""
    def __init__(self, message: str, severity: ErrorSeverity = ErrorSeverity.MEDIUM,
                 category: ErrorCategory = ErrorCategory.SYSTEM):
        super().__init__(message)
        self.severity = severity
        self.category = category

class DatabaseConnectionError(SaaSException):
    """Database connection specific error"""
    def __init__(self, message: str):
        super().__init__(message, ErrorSeverity.CRITICAL, ErrorCategory.DATABASE)

class AIAgentError(SaaSException):
    """AI agent specific error"""
    def __init__(self, message: str, agent_name: str):
        super().__init__(f"{agent_name}: {message}", ErrorSeverity.HIGH, ErrorCategory.AI_AGENT)
        self.agent_name = agent_name

class ValidationError(SaaSException):
    """Validation error"""
    def __init__(self, message: str, field: Optional[str] = None):
        super().__init__(message, ErrorSeverity.LOW, ErrorCategory.VALIDATION)
        self.field = field

class AuthenticationError(SaaSException):
    """Authentication error"""
    def __init__(self, message: str):
        super().__init__(message, ErrorSeverity.MEDIUM, ErrorCategory.AUTHENTICATION)

# Example usage and testing
if __name__ == "__main__":
    async def test_error_handling():
        # Test basic error handling
        try:
            raise ValueError("Test error")
        except Exception as e:
            context = ErrorContext(user_id="test_user")
            await error_handler.handle_error(e, context)
        
        # Test retry decorator
        @with_retry("test_operation")
        async def failing_function():
            raise ConnectionError("Simulated connection error")
        
        try:
            await failing_function()
        except Exception as e:
            print(f"Final error after retries: {e}")
        
        # Print error statistics
        stats = error_handler.get_error_statistics()
        print(json.dumps(stats, indent=2))
    
    asyncio.run(test_error_handling())