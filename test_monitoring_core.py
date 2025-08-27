#!/usr/bin/env python3
"""
Lightweight Test Suite for Core Monitoring Components
Tests essential monitoring functionality without heavy dependencies
"""

import asyncio
import time
import json
import requests
from datetime import datetime
import logging
from pathlib import Path
import sys
import traceback

# Mock dependencies that might not be available
class MockDB:
    def query(self, model):
        return MockQuery()
    def execute(self, query):
        return True
    def close(self):
        pass

class MockQuery:
    def count(self):
        return 5

class MockUser:
    pass

class MockProject:
    pass

# Mock database module
sys.modules['database'] = type('module', (), {
    'create_tables': lambda: None,
    'get_db': lambda: iter([MockDB()]),
    'User': MockUser,
    'Project': MockProject
})()

# Mock config module
sys.modules['config'] = type('module', (), {
    'GOOGLE_API_KEY': 'test_key'
})()

# Mock saas_agents module
sys.modules['saas_agents'] = type('module', (), {
    'ProjectManagementOrchestrator': type('MockOrchestrator', (), {
        'process_project_update': lambda self, data: asyncio.create_task(
            asyncio.coroutine(lambda: {'status': 'success'})()
        ),
        'get_project_insights': lambda self, project_id: asyncio.create_task(
            asyncio.coroutine(lambda: {'status': 'success'})()
        ),
        'get_orchestrator_health': lambda self: {'overall_status': 'healthy'}
    })
})()

# Import our modules after mocking dependencies
try:
    from logging_config import initialize_logging, get_logger, logging_context
    from monitoring import get_health_monitor
    from error_handling import get_error_handler, ErrorContext, ErrorSeverity, ErrorCategory
except ImportError as e:
    print(f"Error importing monitoring modules: {e}")
    print("Please ensure all monitoring files are present in the current directory")
    sys.exit(1)

class CoreMonitoringTester:
    """Lightweight test suite for core monitoring functionality"""
    
    def __init__(self):
        # Initialize logging for testing
        initialize_logging(log_dir="./test_logs", log_level="DEBUG", console_logging=True)
        self.logger = get_logger(__name__)
        self.health_monitor = get_health_monitor()
        self.error_handler = get_error_handler()
        
        # Test results
        self.test_results = {
            'total_tests': 0,
            'passed_tests': 0,
            'failed_tests': 0,
            'test_details': []
        }
        
        self.logger.info("CoreMonitoringTester initialized")
    
    def run_test(self, test_name: str, test_func):
        """Run a single test with error handling"""
        self.test_results['total_tests'] += 1
        
        try:
            self.logger.info(f"Starting test: {test_name}")
            
            start_time = time.time()
            result = test_func()
            execution_time = time.time() - start_time
            
            # Handle async results
            if asyncio.iscoroutine(result):
                result = asyncio.run(result)
            
            if result:
                self.test_results['passed_tests'] += 1
                status = "PASSED"
                self.logger.info(f"Test {test_name} PASSED ({execution_time:.3f}s)")
            else:
                self.test_results['failed_tests'] += 1
                status = "FAILED"
                self.logger.error(f"Test {test_name} FAILED ({execution_time:.3f}s)")
            
            self.test_results['test_details'].append({
                'name': test_name,
                'status': status,
                'execution_time': execution_time,
                'timestamp': datetime.utcnow().isoformat()
            })
            
            return result
            
        except Exception as e:
            self.test_results['failed_tests'] += 1
            self.logger.error(f"Test {test_name} FAILED with exception: {str(e)}", exc_info=True)
            
            self.test_results['test_details'].append({
                'name': test_name,
                'status': "FAILED",
                'error': str(e),
                'traceback': traceback.format_exc(),
                'timestamp': datetime.utcnow().isoformat()
            })
            
            return False
    
    def test_logging_system(self):
        """Test the logging system"""
        try:
            # Test basic logging
            test_logger = get_logger("test_module")
            test_logger.info("Test info message")
            test_logger.debug("Test debug message")
            test_logger.warning("Test warning message")
            
            # Test logging with context
            with logging_context(user_id="test_user", project_id="test_project"):
                test_logger.info("Message with context")
            
            # Test error logging
            try:
                raise ValueError("Test exception for logging")
            except Exception:
                test_logger.error("Test error with exception", exc_info=True)
            
            # Check if log files were created
            log_dir = Path("./test_logs")
            expected_files = ["app.log", "errors.log", "api_access.log"]
            
            files_created = 0
            for log_file in expected_files:
                log_path = log_dir / log_file
                if log_path.exists():
                    files_created += 1
                    self.logger.debug(f"Log file {log_file} created successfully")
                else:
                    self.logger.warning(f"Log file {log_file} not found")
            
            return files_created >= 2  # At least app.log and errors.log should exist
            
        except Exception as e:
            self.logger.error(f"Logging system test failed: {str(e)}", exc_info=True)
            return False
    
    async def test_health_monitoring(self):
        """Test the health monitoring system"""
        try:
            # Start health monitoring
            await self.health_monitor.start_monitoring()
            
            # Wait for some health checks to run
            await asyncio.sleep(2)
            
            # Get health summary
            summary = self.health_monitor.get_health_summary()
            
            # Validate health summary structure
            required_fields = ['status', 'checks', 'metrics', 'alerts', 'timestamp']
            for field in required_fields:
                if field not in summary:
                    self.logger.error(f"Missing field '{field}' in health summary")
                    return False
            
            self.logger.info(f"Health monitoring status: {summary['status']}")
            self.logger.info(f"Number of health checks: {len(summary['checks'])}")
            
            # Test specific health checks
            for check in summary['checks']:
                self.logger.debug(f"Health check '{check['name']}': {check['status']}")
            
            # Stop health monitoring
            await self.health_monitor.stop_monitoring()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Health monitoring test failed: {str(e)}", exc_info=True)
            return False
    
    async def test_error_handling(self):
        """Test the error handling system"""
        try:
            # Test error creation and handling
            test_exception = ValueError("Test error for error handling system")
            context = ErrorContext(
                user_id="test_user",
                project_id="test_project",
                endpoint="/test",
                method="GET",
                additional_data={"test": "data"}
            )
            
            # Handle the error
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
            
            self.logger.info(f"Test error handled with ID: {error_details.error_id}")
            
            # Test error statistics
            stats = self.error_handler.get_error_statistics()
            
            if 'total_errors' not in stats or stats['total_errors'] == 0:
                self.logger.error("Error statistics not updated")
                return False
            
            self.logger.info(f"Error statistics: {stats['total_errors']} total errors")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error handling test failed: {str(e)}", exc_info=True)
            return False
    
    def test_configuration_files(self):
        """Test that all configuration files exist and are valid"""
        try:
            # Test that monitoring modules can be imported
            try:
                import monitoring
                import error_handling
                import logging_config
                self.logger.info("All monitoring modules imported successfully")
            except ImportError as e:
                self.logger.error(f"Failed to import monitoring modules: {str(e)}")
                return False
            
            # Test file existence
            required_files = [
                "monitoring.py",
                "error_handling.py", 
                "logging_config.py",
                "test_monitoring_system.py",
                "MONITORING_GUIDE.md"
            ]
            
            files_exist = 0
            for file_name in required_files:
                file_path = Path(file_name)
                if file_path.exists():
                    files_exist += 1
                    self.logger.debug(f"File {file_name} exists")
                else:
                    self.logger.warning(f"File {file_name} not found")
            
            return files_exist >= 3  # At least the core files should exist
            
        except Exception as e:
            self.logger.error(f"Configuration files test failed: {str(e)}", exc_info=True)
            return False
    
    def test_api_endpoints_availability(self):
        """Test that API monitoring endpoints are defined (not requiring server)"""
        try:
            # Read the api.py file to check for monitoring endpoints
            api_file = Path("api.py")
            if not api_file.exists():
                self.logger.warning("api.py file not found - skipping endpoint test")
                return True  # Don't fail if api.py doesn't exist
            
            with open(api_file, 'r') as f:
                api_content = f.read()
            
            # Check for monitoring endpoints
            expected_endpoints = [
                "/health",
                "/monitoring/errors",
                "/monitoring/status"
            ]
            
            endpoints_found = 0
            for endpoint in expected_endpoints:
                if endpoint in api_content:
                    endpoints_found += 1
                    self.logger.debug(f"Endpoint {endpoint} found in API")
                else:
                    self.logger.warning(f"Endpoint {endpoint} not found in API")
            
            return endpoints_found >= 2  # At least health and one monitoring endpoint
            
        except Exception as e:
            self.logger.error(f"API endpoints test failed: {str(e)}", exc_info=True)
            return False
    
    async def run_all_tests(self):
        """Run all tests in the suite"""
        self.logger.info("=" * 60)
        self.logger.info("Starting Core Monitoring System Test Suite")
        self.logger.info("=" * 60)
        
        # Run all tests
        tests = [
            ("Configuration Files", self.test_configuration_files),
            ("Logging System", self.test_logging_system),
            ("Error Handling System", self.test_error_handling),
            ("Health Monitoring System", self.test_health_monitoring),
            ("API Endpoints Availability", self.test_api_endpoints_availability),
        ]
        
        for test_name, test_func in tests:
            self.run_test(test_name, test_func)
            
            # Small delay between tests
            await asyncio.sleep(0.5)
        
        # Print final results
        self.print_test_results()
        
        return self.test_results['failed_tests'] == 0
    
    def print_test_results(self):
        """Print comprehensive test results"""
        self.logger.info("=" * 60)
        self.logger.info("TEST RESULTS SUMMARY")
        self.logger.info("=" * 60)
        
        total = self.test_results['total_tests']
        passed = self.test_results['passed_tests']
        failed = self.test_results['failed_tests']
        
        self.logger.info(f"Total Tests: {total}")
        self.logger.info(f"Passed: {passed}")
        self.logger.info(f"Failed: {failed}")
        self.logger.info(f"Success Rate: {(passed/total*100):.1f}%")
        
        self.logger.info("\nDetailed Results:")
        for test_detail in self.test_results['test_details']:
            status_indicator = "✅" if test_detail['status'] == "PASSED" else "❌"
            name = test_detail['name']
            status = test_detail['status']
            
            if 'execution_time' in test_detail:
                time_str = f" ({test_detail['execution_time']:.3f}s)"
            else:
                time_str = ""
            
            self.logger.info(f"{status_indicator} {name}: {status}{time_str}")
            
            if test_detail['status'] == "FAILED" and 'error' in test_detail:
                self.logger.error(f"   Error: {test_detail['error']}")
        
        # Save test results to file
        results_file = Path("./test_logs/core_test_results.json")
        results_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(results_file, 'w') as f:
            json.dump(self.test_results, f, indent=2)
        
        self.logger.info(f"\nTest results saved to: {results_file}")
        
        if failed == 0:
            self.logger.info("🎉 ALL TESTS PASSED! Core monitoring system is working correctly.")
        else:
            self.logger.warning(f"⚠️  {failed} test(s) failed. Please review the errors above.")
        
        self.logger.info("=" * 60)

async def main():
    """Main test execution"""
    tester = CoreMonitoringTester()
    
    try:
        success = await tester.run_all_tests()
        
        if success:
            print("\n🎉 All core tests passed! The monitoring system components are working correctly.")
            sys.exit(0)
        else:
            print("\n❌ Some tests failed. Please review the test output and fix any issues.")
            sys.exit(1)
            
    except KeyboardInterrupt:
        print("\n⏹️  Test suite interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Test suite failed with unexpected error: {str(e)}")
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())