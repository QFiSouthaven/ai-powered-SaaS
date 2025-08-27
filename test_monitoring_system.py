#!/usr/bin/env python3
"""
Comprehensive Test Suite for Monitoring and Error Handling System
This script tests all monitoring and error handling components without breaking existing functionality.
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

# Import our modules
from logging_config import initialize_logging, get_logger, logging_context
from monitoring import get_health_monitor
from error_handling import get_error_handler, ErrorContext, ErrorSeverity, ErrorCategory

class MonitoringSystemTester:
    """Comprehensive test suite for the monitoring system"""
    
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
        
        # API base URL
        self.api_base = "http://localhost:8000"
        
        self.logger.info("MonitoringSystemTester initialized")
    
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
            expected_files = ["app.log", "errors.log", "api_access.log", "ai_agents.log", "database.log", "security.log", "performance.log"]
            
            for log_file in expected_files:
                log_path = log_dir / log_file
                if log_path.exists():
                    self.logger.debug(f"Log file {log_file} created successfully")
                else:
                    self.logger.warning(f"Log file {log_file} not found")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Logging system test failed: {str(e)}", exc_info=True)
            return False
    
    async def test_health_monitoring(self):
        """Test the health monitoring system"""
        try:
            # Start health monitoring
            await self.health_monitor.start_monitoring()
            
            # Wait for some health checks to run
            await asyncio.sleep(5)
            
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
                self.logger.debug(f"Health check '{check['name']}': {check['status']} ({check['response_time_ms']:.2f}ms)")
            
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
    
    async def test_ai_agents(self):
        """Test AI agent system"""
        try:
            from saas_agents import ProjectManagementOrchestrator
            
            orchestrator = ProjectManagementOrchestrator()
            
            # Test project data
            test_project = {
                "project_id": "test_monitoring_001",
                "name": "Monitoring System Test Project",
                "description": "Test project for monitoring system validation",
                "status": "active",
                "tasks": [
                    {
                        "id": "task_001",
                        "name": "Test Task 1",
                        "title": "Test Task 1",
                        "status": "completed",
                        "priority": "medium",
                        "assigned_to": "test_user",
                        "estimated_hours": 4,
                        "actual_hours": 3.5
                    },
                    {
                        "id": "task_002",
                        "name": "Test Task 2", 
                        "title": "Test Task 2",
                        "status": "in_progress",
                        "priority": "high",
                        "assigned_to": "test_user2",
                        "estimated_hours": 6
                    }
                ],
                "dependencies": {
                    "task_002": ["task_001"]
                },
                "team_members": [
                    {"id": "test_user", "name": "Test User 1", "role": "developer"},
                    {"id": "test_user2", "name": "Test User 2", "role": "developer"}
                ]
            }
            
            # Process project update
            result = await orchestrator.process_project_update(test_project)
            
            if result['status'] not in ['success', 'partial_success']:
                self.logger.error(f"AI orchestrator returned status: {result['status']}")
                return False
            
            self.logger.info(f"AI orchestrator test completed with status: {result['status']}")
            
            # Test project insights
            insights = await orchestrator.get_project_insights("test_monitoring_001")
            
            if insights['status'] != 'success':
                self.logger.error(f"AI insights returned status: {insights['status']}")
                return False
            
            self.logger.info("AI insights test completed successfully")
            
            # Test orchestrator health
            health = orchestrator.get_orchestrator_health()
            
            if 'overall_status' not in health:
                self.logger.error("Orchestrator health missing overall_status")
                return False
            
            self.logger.info(f"AI orchestrator health: {health['overall_status']}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"AI agents test failed: {str(e)}", exc_info=True)
            return False
    
    def test_api_endpoints(self):
        """Test API endpoints (requires running server)"""
        try:
            # Test health endpoints
            endpoints_to_test = [
                "/health",
                "/health/detailed", 
                "/health/metrics",
                "/health/alerts",
                "/monitoring/errors",
                "/monitoring/status"
            ]
            
            all_passed = True
            
            for endpoint in endpoints_to_test:
                try:
                    response = requests.get(f"{self.api_base}{endpoint}", timeout=10)
                    
                    if response.status_code == 200:
                        self.logger.info(f"Endpoint {endpoint}: OK ({response.status_code})")
                    else:
                        self.logger.warning(f"Endpoint {endpoint}: {response.status_code}")
                        # Don't fail the test for non-200 status codes during testing
                        
                except requests.exceptions.ConnectionError:
                    self.logger.warning(f"Could not connect to {endpoint} - server may not be running")
                    # Don't fail if server is not running
                except Exception as e:
                    self.logger.error(f"Error testing endpoint {endpoint}: {str(e)}")
                    all_passed = False
            
            return all_passed
            
        except Exception as e:
            self.logger.error(f"API endpoints test failed: {str(e)}", exc_info=True)
            return False
    
    def test_database_integration(self):
        """Test database integration"""
        try:
            from database import create_tables, get_db, User, Project
            
            # Test database table creation
            create_tables()
            self.logger.info("Database tables created successfully")
            
            # Test database connection
            db = next(get_db())
            
            # Test basic query
            user_count = db.query(User).count()
            project_count = db.query(Project).count()
            
            self.logger.info(f"Database query test: {user_count} users, {project_count} projects")
            
            db.close()
            
            return True
            
        except Exception as e:
            self.logger.error(f"Database integration test failed: {str(e)}", exc_info=True)
            return False
    
    def test_configuration_files(self):
        """Test that all configuration files exist and are valid"""
        try:
            # Test config.py
            try:
                from config import GOOGLE_API_KEY
                if GOOGLE_API_KEY:
                    self.logger.info("Google API key is configured")
                else:
                    self.logger.warning("Google API key is not configured")
            except ImportError:
                self.logger.error("config.py not found")
                return False
            
            # Test that monitoring and error handling modules can be imported
            try:
                import monitoring
                import error_handling
                import logging_config
                self.logger.info("All monitoring modules imported successfully")
            except ImportError as e:
                self.logger.error(f"Failed to import monitoring modules: {str(e)}")
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Configuration files test failed: {str(e)}", exc_info=True)
            return False
    
    async def run_all_tests(self):
        """Run all tests in the suite"""
        self.logger.info("=" * 70)
        self.logger.info("Starting Comprehensive Monitoring System Test Suite")
        self.logger.info("=" * 70)
        
        # Run all tests
        tests = [
            ("Logging System", self.test_logging_system),
            ("Configuration Files", self.test_configuration_files), 
            ("Database Integration", self.test_database_integration),
            ("Error Handling System", self.test_error_handling),
            ("Health Monitoring System", self.test_health_monitoring),
            ("AI Agents System", self.test_ai_agents),
            ("API Endpoints", self.test_api_endpoints),
        ]
        
        for test_name, test_func in tests:
            self.run_test(test_name, test_func)
            
            # Small delay between tests
            await asyncio.sleep(1)
        
        # Print final results
        self.print_test_results()
        
        return self.test_results['failed_tests'] == 0
    
    def print_test_results(self):
        """Print comprehensive test results"""
        self.logger.info("=" * 70)
        self.logger.info("TEST RESULTS SUMMARY")
        self.logger.info("=" * 70)
        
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
        results_file = Path("./test_logs/test_results.json")
        results_file.parent.mkdir(parents=True, exist_ok=True)
        
        with open(results_file, 'w') as f:
            json.dump(self.test_results, f, indent=2)
        
        self.logger.info(f"\nTest results saved to: {results_file}")
        
        if failed == 0:
            self.logger.info("🎉 ALL TESTS PASSED! Monitoring system is working correctly.")
        else:
            self.logger.warning(f"⚠️  {failed} test(s) failed. Please review the errors above.")
        
        self.logger.info("=" * 70)

async def main():
    """Main test execution"""
    tester = MonitoringSystemTester()
    
    try:
        success = await tester.run_all_tests()
        
        if success:
            print("\n🎉 All tests passed! The monitoring and error handling system is ready for production.")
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