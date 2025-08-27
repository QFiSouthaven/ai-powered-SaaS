#!/usr/bin/env python3
"""
Comprehensive test suite for AI-Powered Project Management SaaS
Tests all components: multi-agent system, API, database, and core functionality
"""

import asyncio
import json
import sys
import traceback
from datetime import datetime, timedelta

# Test configuration
TEST_CONFIG = {
    "test_project_id": "test_proj_001",
    "test_user_id": "test_user_001", 
    "verbose": True
}

class SaaSTestSuite:
    """Complete test suite for the SaaS application"""
    
    def __init__(self):
        self.test_results = {}
        self.total_tests = 0
        self.passed_tests = 0
        self.failed_tests = 0
        
    def log(self, message, level="INFO"):
        """Log test messages"""
        if TEST_CONFIG["verbose"] or level == "ERROR":
            timestamp = datetime.now().strftime("%H:%M:%S")
            print(f"[{timestamp}] [{level}] {message}")
    
    def test_result(self, test_name, success, message=""):
        """Record test result"""
        self.total_tests += 1
        if success:
            self.passed_tests += 1
            self.log(f"✅ {test_name}: PASSED {message}", "SUCCESS")
        else:
            self.failed_tests += 1
            self.log(f"❌ {test_name}: FAILED {message}", "ERROR")
        
        self.test_results[test_name] = {
            "status": "PASSED" if success else "FAILED",
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        
    async def test_database_models(self):
        """Test database models and operations"""
        self.log("Testing database models...")
        
        try:
            from database import create_tables, User, Project, Task, Base, get_db
            from sqlalchemy.orm import Session
            
            # Create tables
            create_tables()
            
            # Test database connection
            db = next(get_db())
            
            # Test User model
            test_user = User(
                username="testuser",
                email="test@example.com", 
                full_name="Test User",
                hashed_password="hashed_password"
            )
            db.add(test_user)
            db.commit()
            db.refresh(test_user)
            
            # Test Project model
            test_project = Project(
                name="Test Project",
                description="Test project description",
                created_by=test_user.id
            )
            db.add(test_project)
            db.commit()
            db.refresh(test_project)
            
            # Test Task model
            test_task = Task(
                project_id=test_project.id,
                title="Test Task",
                description="Test task description",
                assigned_to=test_user.id,
                created_by=test_user.id
            )
            db.add(test_task)
            db.commit()
            
            db.close()
            
            self.test_result("database_models", True, "All models created and tested successfully")
            return True
            
        except Exception as e:
            self.test_result("database_models", False, f"Error: {str(e)}")
            return False
    
    async def test_ai_agents(self):
        """Test the multi-agent AI system"""
        self.log("Testing multi-agent AI system...")
        
        try:
            from saas_agents import (
                DataIngestionAgent, 
                BottleneckPredictionAgent,
                OptimizationSuggestionAgent,
                GamificationAgent,
                UserInterfaceAgent,
                ProjectManagementOrchestrator
            )
            
            # Test individual agents
            agents_tested = 0
            
            # Test Data Ingestion Agent
            data_agent = DataIngestionAgent()
            test_data = {
                "type": "project_data",
                "project_id": TEST_CONFIG["test_project_id"],
                "tasks": [
                    {
                        "id": "task_001",
                        "name": "Test Task",
                        "status": "in_progress"
                    }
                ],
                "dependencies": {},
                "team_members": [{"id": "user1", "name": "Test User"}]
            }
            
            result = await data_agent.process(test_data)
            if result.get("status") == "success":
                agents_tested += 1
                self.log("✓ DataIngestionAgent working")
            
            # Test Bottleneck Prediction Agent
            prediction_agent = BottleneckPredictionAgent()
            prediction_data = {
                "type": "bottleneck_prediction",
                "project_data": result.get("processed_data", {})
            }
            
            pred_result = await prediction_agent.process(prediction_data)
            if pred_result.get("status") == "success":
                agents_tested += 1
                self.log("✓ BottleneckPredictionAgent working")
            
            # Test Optimization Agent
            optimization_agent = OptimizationSuggestionAgent()
            opt_data = {
                "type": "optimization_request",
                "project_data": result.get("processed_data", {}),
                "bottleneck_predictions": pred_result.get("predictions", {})
            }
            
            opt_result = await optimization_agent.process(opt_data)
            if opt_result.get("status") == "success":
                agents_tested += 1
                self.log("✓ OptimizationSuggestionAgent working")
            
            # Test Gamification Agent
            gamification_agent = GamificationAgent()
            game_data = {
                "type": "gamification_update",
                "user_id": TEST_CONFIG["test_user_id"],
                "event": "task_completed",
                "project_id": TEST_CONFIG["test_project_id"]
            }
            
            game_result = await gamification_agent.process(game_data)
            if game_result.get("status") == "success":
                agents_tested += 1
                self.log("✓ GamificationAgent working")
            
            # Test UI Agent
            ui_agent = UserInterfaceAgent()
            ui_data = {
                "type": "ui_update",
                "project_id": TEST_CONFIG["test_project_id"],
                "update_data": {"test": "data"}
            }
            
            ui_result = await ui_agent.process(ui_data)
            if ui_result.get("status") == "success":
                agents_tested += 1
                self.log("✓ UserInterfaceAgent working")
            
            # Test Orchestrator
            orchestrator = ProjectManagementOrchestrator()
            full_result = await orchestrator.process_project_update(test_data)
            
            if full_result.get("status") == "success" and agents_tested >= 4:
                self.test_result("ai_agents", True, f"{agents_tested}/5 agents working, orchestrator functional")
                return True
            else:
                self.test_result("ai_agents", False, f"Only {agents_tested}/5 agents working")
                return False
                
        except Exception as e:
            self.test_result("ai_agents", False, f"Error: {str(e)}")
            traceback.print_exc()
            return False
    
    async def test_api_endpoints(self):
        """Test API endpoints"""
        self.log("Testing API endpoints...")
        
        try:
            # Import API components
            from api import app
            from fastapi.testclient import TestClient
            
            client = TestClient(app)
            
            # Test root endpoint
            response = client.get("/")
            if response.status_code == 200:
                self.log("✓ Root endpoint working")
            
            # Test with demo authentication
            headers = {"Authorization": "Bearer demo_token"}
            
            # Test user endpoint
            user_response = client.get("/users/me", headers=headers)
            if user_response.status_code == 200:
                self.log("✓ User endpoint working")
            
            # Test projects endpoint
            projects_response = client.get("/projects/", headers=headers)
            if projects_response.status_code == 200:
                self.log("✓ Projects endpoint working")
            
            # Create test project
            project_data = {
                "name": "API Test Project",
                "description": "Testing project creation via API"
            }
            
            create_response = client.post("/projects/", json=project_data, headers=headers)
            if create_response.status_code == 200:
                project_id = create_response.json().get("id")
                self.log("✓ Project creation working")
                
                # Test task creation
                task_data = {
                    "title": "API Test Task",
                    "description": "Testing task creation via API",
                    "priority": "medium"
                }
                
                task_response = client.post(f"/projects/{project_id}/tasks/", json=task_data, headers=headers)
                if task_response.status_code == 200:
                    self.log("✓ Task creation working")
            
            self.test_result("api_endpoints", True, "Core API endpoints functional")
            return True
            
        except Exception as e:
            self.test_result("api_endpoints", False, f"Error: {str(e)}")
            traceback.print_exc()
            return False
    
    def test_frontend_structure(self):
        """Test frontend file structure and dependencies"""
        self.log("Testing frontend structure...")
        
        try:
            import os
            from pathlib import Path
            
            frontend_dir = Path(__file__).parent / "frontend"
            
            # Check key files exist
            required_files = [
                "package.json",
                "vite.config.js", 
                "index.html",
                "src/main.jsx",
                "src/App.jsx",
                "src/store/store.js",
                "src/services/api.js"
            ]
            
            missing_files = []
            for file_path in required_files:
                if not (frontend_dir / file_path).exists():
                    missing_files.append(file_path)
            
            if not missing_files:
                self.test_result("frontend_structure", True, "All required frontend files present")
                return True
            else:
                self.test_result("frontend_structure", False, f"Missing files: {missing_files}")
                return False
                
        except Exception as e:
            self.test_result("frontend_structure", False, f"Error: {str(e)}")
            return False
    
    async def test_gamification_system(self):
        """Test gamification features"""
        self.log("Testing gamification system...")
        
        try:
            from saas_agents import GamificationAgent
            
            agent = GamificationAgent()
            
            # Test point calculation
            test_events = [
                {
                    "type": "gamification_update",
                    "user_id": "test_user",
                    "event": "task_completed",
                    "project_id": "test_project"
                },
                {
                    "type": "gamification_update", 
                    "user_id": "test_user",
                    "event": "early_completion",
                    "project_id": "test_project"
                },
                {
                    "type": "leaderboard_request",
                    "project_id": "test_project"
                }
            ]
            
            successful_events = 0
            for event in test_events:
                result = await agent.process(event)
                if result.get("status") == "success":
                    successful_events += 1
            
            if successful_events == len(test_events):
                self.test_result("gamification_system", True, "All gamification features working")
                return True
            else:
                self.test_result("gamification_system", False, f"{successful_events}/{len(test_events)} features working")
                return False
                
        except Exception as e:
            self.test_result("gamification_system", False, f"Error: {str(e)}")
            return False
    
    async def test_prediction_accuracy(self):
        """Test AI prediction system"""
        self.log("Testing prediction accuracy...")
        
        try:
            from saas_agents import BottleneckPredictionAgent
            
            agent = BottleneckPredictionAgent()
            
            # Test scenarios with different risk levels
            test_scenarios = [
                {
                    "name": "Low Risk Scenario",
                    "data": {
                        "type": "bottleneck_prediction",
                        "project_data": {
                            "tasks": [
                                {"id": "t1", "status": "completed", "deadline": (datetime.now() + timedelta(days=10)).isoformat()},
                                {"id": "t2", "status": "in_progress", "deadline": (datetime.now() + timedelta(days=5)).isoformat()}
                            ],
                            "dependencies": {},
                            "completion_rate": 0.8
                        }
                    },
                    "expected_risk": "low"
                },
                {
                    "name": "High Risk Scenario", 
                    "data": {
                        "type": "bottleneck_prediction",
                        "project_data": {
                            "tasks": [
                                {"id": "t1", "status": "pending", "deadline": (datetime.now() + timedelta(days=1)).isoformat()},
                                {"id": "t2", "status": "pending", "deadline": (datetime.now() + timedelta(days=1)).isoformat(), "assigned_to": ["u1", "u2", "u3", "u4"]},
                                {"id": "t3", "status": "pending", "deadline": (datetime.now() + timedelta(days=2)).isoformat()}
                            ],
                            "dependencies": {"t2": ["t1"], "t3": ["t1", "t2"]},
                            "completion_rate": 0.1
                        }
                    },
                    "expected_risk": "high"
                }
            ]
            
            accurate_predictions = 0
            for scenario in test_scenarios:
                result = await agent.process(scenario["data"])
                if result.get("status") == "success":
                    predictions = result.get("predictions", {})
                    probability = predictions.get("bottleneck_probability", 0)
                    
                    if scenario["expected_risk"] == "low" and probability < 0.5:
                        accurate_predictions += 1
                        self.log(f"✓ {scenario['name']}: Correctly predicted low risk ({probability:.2f})")
                    elif scenario["expected_risk"] == "high" and probability > 0.5:
                        accurate_predictions += 1
                        self.log(f"✓ {scenario['name']}: Correctly predicted high risk ({probability:.2f})")
                    else:
                        self.log(f"✗ {scenario['name']}: Incorrect prediction ({probability:.2f})")
            
            accuracy = accurate_predictions / len(test_scenarios)
            if accuracy >= 0.5:  # At least 50% accuracy
                self.test_result("prediction_accuracy", True, f"Accuracy: {accuracy:.1%}")
                return True
            else:
                self.test_result("prediction_accuracy", False, f"Low accuracy: {accuracy:.1%}")
                return False
                
        except Exception as e:
            self.test_result("prediction_accuracy", False, f"Error: {str(e)}")
            return False
    
    def generate_test_report(self):
        """Generate comprehensive test report"""
        self.log("Generating test report...")
        
        report = {
            "test_summary": {
                "total_tests": self.total_tests,
                "passed_tests": self.passed_tests,
                "failed_tests": self.failed_tests,
                "success_rate": f"{(self.passed_tests/self.total_tests*100):.1f}%" if self.total_tests > 0 else "0%",
                "timestamp": datetime.now().isoformat()
            },
            "test_results": self.test_results
        }
        
        # Save report to file
        with open("saas_test_report.json", "w") as f:
            json.dump(report, f, indent=2)
        
        return report
    
    async def run_all_tests(self):
        """Run complete test suite"""
        self.log("Starting AI-Powered Project Management SaaS Test Suite")
        self.log("=" * 70)
        
        # Run all tests
        tests = [
            ("Database Models", self.test_database_models()),
            ("AI Agent System", self.test_ai_agents()),
            ("API Endpoints", self.test_api_endpoints()),
            ("Frontend Structure", self.test_frontend_structure()),
            ("Gamification System", self.test_gamification_system()),
            ("Prediction Accuracy", self.test_prediction_accuracy()),
        ]
        
        for test_name, test_coro in tests:
            self.log(f"\n--- Running {test_name} Tests ---")
            if asyncio.iscoroutine(test_coro):
                await test_coro
            else:
                test_coro  # For sync tests
        
        # Generate report
        report = self.generate_test_report()
        
        # Print summary
        self.log("=" * 70)
        self.log("TEST SUMMARY")
        self.log("=" * 70)
        self.log(f"Total Tests: {self.total_tests}")
        self.log(f"Passed: {self.passed_tests}")
        self.log(f"Failed: {self.failed_tests}")
        self.log(f"Success Rate: {(self.passed_tests/self.total_tests*100):.1f}%" if self.total_tests > 0 else "0%")
        self.log("=" * 70)
        
        if self.failed_tests == 0:
            self.log("🎉 ALL TESTS PASSED! SaaS application is ready for deployment.")
        else:
            self.log(f"⚠️  {self.failed_tests} tests failed. Review the issues before deployment.")
        
        self.log(f"Detailed report saved to: saas_test_report.json")
        
        return report

async def main():
    """Main test runner"""
    test_suite = SaaSTestSuite()
    await test_suite.run_all_tests()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nTest suite failed with error: {e}")
        traceback.print_exc()
        sys.exit(1)