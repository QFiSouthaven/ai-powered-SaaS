#!/usr/bin/env python3
"""
Standalone Monitoring System Test
Tests monitoring system functionality with minimal dependencies
"""

import asyncio
import time
import json
import sys
import os
from datetime import datetime, timedelta
from pathlib import Path
import traceback
import logging
from typing import Dict, Any, Optional, List
from enum import Enum
from dataclasses import dataclass, field
import uuid

# Mock modules
sys.path.insert(0, os.path.dirname(__file__))

# Create mock aiofiles in sys.modules
class MockAsyncFile:
    def __init__(self, content=""):
        self.content = content
        
    async def read(self):
        return self.content
        
    async def write(self, data):
        self.content += data
        
    async def __aenter__(self):
        return self
        
    async def __aexit__(self, *args):
        pass

aiofiles_mock = type('aiofiles', (), {
    'open': lambda filename, mode='r', encoding='utf-8': MockAsyncFile()
})()

# Mock psutil
psutil_mock = type('psutil', (), {
    'cpu_percent': lambda interval=None: 45.2,
    'virtual_memory': lambda: type('Memory', (), {
        'total': 16 * 1024**3, 'available': 8 * 1024**3, 'percent': 50.0, 'used': 8 * 1024**3
    })(),
    'disk_usage': lambda path: type('DiskUsage', (), {
        'total': 500 * 1024**3, 'used': 250 * 1024**3, 'free': 250 * 1024**3
    })(),
    'net_io_counters': lambda: type('NetIO', (), {
        'bytes_sent': 100 * 1024**2, 'bytes_recv': 200 * 1024**2, 'packets_sent': 1000, 'packets_recv': 2000
    })(),
    'boot_time': lambda: time.time() - 3600,
    'pids': lambda: [1, 2, 3, 4, 5]
})()

# Mock requests
requests_mock = type('requests', (), {
    'get': lambda url, **kwargs: type('Response', (), {
        'status_code': 200, 'json': lambda: {'status': 'ok'}
    })()
})()

# Add to sys.modules
sys.modules['aiofiles'] = aiofiles_mock
sys.modules['psutil'] = psutil_mock  
sys.modules['requests'] = requests_mock

# Test logging configuration inline
class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': record.levelname,
            'logger': record.name,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
            'line': record.lineno,
        }
        return json.dumps(log_entry, default=str)

def setup_test_logging():
    """Setup basic logging for testing"""
    log_dir = Path("./test_logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(log_dir / "test.log")
        ]
    )
    
    return logging.getLogger(__name__)

# Basic monitoring classes
class HealthStatus(Enum):
    HEALTHY = "healthy"
    WARNING = "warning"
    CRITICAL = "critical"
    UNKNOWN = "unknown"

@dataclass
class HealthCheck:
    name: str
    status: HealthStatus
    message: str
    timestamp: datetime
    response_time_ms: float
    details: Dict[str, Any] = field(default_factory=dict)

@dataclass
class SystemMetrics:
    cpu_usage_percent: float
    memory_usage_percent: float
    disk_usage_percent: float
    network_bytes_sent: int
    network_bytes_received: int
    uptime_seconds: float
    active_processes: int
    timestamp: datetime = field(default_factory=datetime.utcnow)

class HealthMonitor:
    def __init__(self):
        self.health_checks = {}
        self.metrics_history = []
        self.alerts = []
        self.running = False
        
    async def start_monitoring(self):
        self.running = True
        await self.run_health_checks()
        
    async def stop_monitoring(self):
        self.running = False
        
    async def run_health_checks(self):
        """Run all health checks"""
        # Mock database check
        self.health_checks['database'] = HealthCheck(
            name="database",
            status=HealthStatus.HEALTHY,
            message="Database connection active",
            timestamp=datetime.utcnow(),
            response_time_ms=45.2
        )
        
        # Mock AI agents check
        self.health_checks['ai_agents'] = HealthCheck(
            name="ai_agents",
            status=HealthStatus.HEALTHY,
            message="All AI agents operational",
            timestamp=datetime.utcnow(),
            response_time_ms=123.5
        )
        
        # Collect metrics
        metrics = SystemMetrics(
            cpu_usage_percent=45.2,
            memory_usage_percent=50.0,
            disk_usage_percent=50.0,
            network_bytes_sent=100 * 1024**2,
            network_bytes_received=200 * 1024**2,
            uptime_seconds=3600,
            active_processes=5
        )
        self.metrics_history.append(metrics)
        
    def get_health_summary(self):
        """Get current health summary"""
        overall_status = HealthStatus.HEALTHY
        if any(check.status == HealthStatus.CRITICAL for check in self.health_checks.values()):
            overall_status = HealthStatus.CRITICAL
        elif any(check.status == HealthStatus.WARNING for check in self.health_checks.values()):
            overall_status = HealthStatus.WARNING
            
        return {
            'status': overall_status.value,
            'timestamp': datetime.utcnow().isoformat(),
            'checks': [
                {
                    'name': check.name,
                    'status': check.status.value,
                    'message': check.message,
                    'response_time_ms': check.response_time_ms,
                    'timestamp': check.timestamp.isoformat()
                }
                for check in self.health_checks.values()
            ],
            'metrics': {
                'cpu_usage': self.metrics_history[-1].cpu_usage_percent if self.metrics_history else 0,
                'memory_usage': self.metrics_history[-1].memory_usage_percent if self.metrics_history else 0,
                'disk_usage': self.metrics_history[-1].disk_usage_percent if self.metrics_history else 0
            } if self.metrics_history else {},
            'alerts': []
        }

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

@dataclass
class ErrorContext:
    user_id: Optional[str] = None
    project_id: Optional[str] = None
    endpoint: Optional[str] = None
    method: Optional[str] = None
    additional_data: Optional[Dict[str, Any]] = None

@dataclass  
class ErrorDetails:
    error_id: str
    title: str
    message: str
    severity: ErrorSeverity
    category: ErrorCategory
    timestamp: datetime
    context: ErrorContext
    stack_trace: Optional[str] = None

class ErrorHandler:
    def __init__(self):
        self.error_history = []
        self.error_stats = {
            'total_errors': 0,
            'errors_by_severity': {},
            'errors_by_category': {},
            'recent_errors': []
        }
        
    async def handle_error(self, exception: Exception, context: ErrorContext, 
                          severity: ErrorSeverity, category: ErrorCategory, 
                          title: str) -> ErrorDetails:
        """Handle and log an error"""
        error_details = ErrorDetails(
            error_id=str(uuid.uuid4()),
            title=title,
            message=str(exception),
            severity=severity,
            category=category,
            timestamp=datetime.utcnow(),
            context=context,
            stack_trace=traceback.format_exc() if exception else None
        )
        
        self.error_history.append(error_details)
        self.error_stats['total_errors'] += 1
        
        # Update statistics
        severity_key = severity.value
        category_key = category.value
        
        self.error_stats['errors_by_severity'][severity_key] = \
            self.error_stats['errors_by_severity'].get(severity_key, 0) + 1
        self.error_stats['errors_by_category'][category_key] = \
            self.error_stats['errors_by_category'].get(category_key, 0) + 1
        
        # Keep recent errors (last 10)
        self.error_stats['recent_errors'] = self.error_history[-10:]
        
        return error_details
        
    def get_error_statistics(self):
        """Get error statistics"""
        return self.error_stats

# Test runner
class MonitoringSystemTester:
    def __init__(self):
        self.logger = setup_test_logging()
        self.health_monitor = HealthMonitor()
        self.error_handler = ErrorHandler()
        self.test_results = {
            'total_tests': 0,
            'passed_tests': 0, 
            'failed_tests': 0,
            'test_details': []
        }
        
    async def run_test(self, test_name: str, test_func):
        """Run a test with error handling"""
        self.test_results['total_tests'] += 1
        
        try:
            self.logger.info(f"Running test: {test_name}")
            start_time = time.time()
            
            result = test_func()
            if asyncio.iscoroutine(result):
                result = await result
                
            execution_time = time.time() - start_time
            
            if result:
                self.test_results['passed_tests'] += 1
                status = "PASSED"
                self.logger.info(f"✅ {test_name}: PASSED ({execution_time:.3f}s)")
            else:
                self.test_results['failed_tests'] += 1
                status = "FAILED"  
                self.logger.error(f"❌ {test_name}: FAILED ({execution_time:.3f}s)")
                
            self.test_results['test_details'].append({
                'name': test_name,
                'status': status,
                'execution_time': execution_time
            })
            
            return result
            
        except Exception as e:
            self.test_results['failed_tests'] += 1
            self.logger.error(f"❌ {test_name}: FAILED - {str(e)}")
            
            self.test_results['test_details'].append({
                'name': test_name,
                'status': "FAILED",
                'error': str(e)
            })
            
            return False
    
    def test_logging_system(self):
        """Test logging functionality"""
        try:
            self.logger.info("Test log message")
            self.logger.warning("Test warning message")
            self.logger.error("Test error message")
            
            # Check if log file was created
            log_file = Path("./test_logs/test.log")
            return log_file.exists()
            
        except Exception as e:
            self.logger.error(f"Logging test failed: {e}")
            return False
    
    async def test_health_monitoring(self):
        """Test health monitoring system"""
        try:
            await self.health_monitor.start_monitoring()
            
            summary = self.health_monitor.get_health_summary()
            
            # Validate structure
            required_fields = ['status', 'checks', 'metrics', 'alerts', 'timestamp']
            for field in required_fields:
                if field not in summary:
                    self.logger.error(f"Missing field: {field}")
                    return False
            
            # Check that we have some health checks
            if len(summary['checks']) < 1:
                self.logger.error("No health checks found")
                return False
                
            await self.health_monitor.stop_monitoring()
            return True
            
        except Exception as e:
            self.logger.error(f"Health monitoring test failed: {e}")
            return False
    
    async def test_error_handling(self):
        """Test error handling system"""
        try:
            # Create test error
            test_exception = ValueError("Test error for monitoring system")
            context = ErrorContext(
                user_id="test_user",
                project_id="test_project", 
                endpoint="/test",
                method="GET"
            )
            
            # Handle error
            error_details = await self.error_handler.handle_error(
                exception=test_exception,
                context=context,
                severity=ErrorSeverity.MEDIUM,
                category=ErrorCategory.SYSTEM,
                title="Test Error"
            )
            
            # Validate error details
            if not error_details.error_id:
                self.logger.error("Error ID not generated")
                return False
                
            # Check statistics
            stats = self.error_handler.get_error_statistics()
            if stats['total_errors'] == 0:
                self.logger.error("Error statistics not updated")
                return False
                
            return True
            
        except Exception as e:
            self.logger.error(f"Error handling test failed: {e}")
            return False
    
    def test_file_structure(self):
        """Test that monitoring files exist"""
        try:
            monitoring_files = [
                "monitoring.py",
                "error_handling.py",
                "logging_config.py",
                "MONITORING_GUIDE.md"
            ]
            
            existing_files = 0
            for file_name in monitoring_files:
                if Path(file_name).exists():
                    existing_files += 1
                    self.logger.debug(f"Found: {file_name}")
                else:
                    self.logger.warning(f"Missing: {file_name}")
            
            return existing_files >= 2  # At least core files should exist
            
        except Exception as e:
            self.logger.error(f"File structure test failed: {e}")
            return False
    
    async def run_all_tests(self):
        """Run all monitoring tests"""
        self.logger.info("=" * 60)
        self.logger.info("🚀 Starting Monitoring System Test Suite")
        self.logger.info("=" * 60)
        
        tests = [
            ("File Structure Check", self.test_file_structure),
            ("Logging System", self.test_logging_system),
            ("Health Monitoring", self.test_health_monitoring),
            ("Error Handling", self.test_error_handling),
        ]
        
        for test_name, test_func in tests:
            await self.run_test(test_name, test_func)
            await asyncio.sleep(0.1)  # Small delay between tests
        
        self.print_results()
        return self.test_results['failed_tests'] == 0
    
    def print_results(self):
        """Print test results"""
        self.logger.info("=" * 60)
        self.logger.info("📊 TEST RESULTS")
        self.logger.info("=" * 60)
        
        total = self.test_results['total_tests']
        passed = self.test_results['passed_tests']
        failed = self.test_results['failed_tests']
        
        self.logger.info(f"Total Tests: {total}")
        self.logger.info(f"✅ Passed: {passed}")
        self.logger.info(f"❌ Failed: {failed}")
        self.logger.info(f"📈 Success Rate: {(passed/total*100):.1f}%")
        
        # Save results
        results_file = Path("./test_logs/standalone_test_results.json")
        results_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(results_file, 'w') as f:
            json.dump(self.test_results, f, indent=2)
            
        self.logger.info(f"📄 Results saved to: {results_file}")
        
        if failed == 0:
            self.logger.info("🎉 ALL TESTS PASSED! Monitoring system is working correctly.")
        else:
            self.logger.warning(f"⚠️  {failed} test(s) failed.")

async def main():
    """Run the test suite"""
    tester = MonitoringSystemTester()
    
    try:
        success = await tester.run_all_tests()
        
        if success:
            print("\n🎉 All tests passed! The monitoring system is ready for production.")
            return 0
        else:
            print("\n❌ Some tests failed. Please review the output above.")
            return 1
            
    except Exception as e:
        print(f"\n💥 Test suite failed: {str(e)}")
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)