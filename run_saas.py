#!/usr/bin/env python3
"""
AI-Powered Project Management SaaS - Main Application Runner
This script starts the complete SaaS application with all components.
"""

import asyncio
import subprocess
import sys
import os
import time
import signal
from pathlib import Path

class SaaSApplicationRunner:
    """Main application runner for the AI-powered project management SaaS"""
    
    def __init__(self):
        self.processes = []
        self.base_dir = Path(__file__).parent
        
    def log(self, message, level="INFO"):
        """Log messages with timestamp"""
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")
        
    def check_dependencies(self):
        """Check if required dependencies are installed"""
        self.log("Checking dependencies...")
        
        # Check Python dependencies
        required_packages = [
            'fastapi', 'uvicorn', 'sqlalchemy', 'google-generativeai',
            'numpy', 'pandas', 'scikit-learn', 'redis', 'asyncpg'
        ]
        
        missing_packages = []
        for package in required_packages:
            try:
                __import__(package.replace('-', '_'))
            except ImportError:
                missing_packages.append(package)
        
        if missing_packages:
            self.log(f"Missing Python packages: {', '.join(missing_packages)}", "ERROR")
            self.log("Install with: pip install " + " ".join(missing_packages))
            return False
        
        # Check Node.js
        try:
            result = subprocess.run(['node', '--version'], capture_output=True, text=True)
            if result.returncode == 0:
                self.log(f"Node.js version: {result.stdout.strip()}")
            else:
                self.log("Node.js not found. Please install Node.js", "ERROR")
                return False
        except FileNotFoundError:
            self.log("Node.js not found. Please install Node.js", "ERROR")
            return False
        
        return True
    
    def setup_database(self):
        """Initialize the database"""
        self.log("Setting up database...")
        try:
            from database import create_tables, initialize_achievements, get_db
            create_tables()
            
            # Initialize achievements
            db = next(get_db())
            initialize_achievements(db)
            db.close()
            
            self.log("Database initialized successfully")
            return True
        except Exception as e:
            self.log(f"Database setup failed: {e}", "ERROR")
            return False
    
    def test_ai_agents(self):
        """Test the AI agent system"""
        self.log("Testing AI agent system...")
        try:
            from saas_agents import ProjectManagementOrchestrator
            import asyncio
            
            async def test_agents():
                orchestrator = ProjectManagementOrchestrator()
                
                # Sample project data for testing
                test_project = {
                    "project_id": "test_001",
                    "name": "Test Project",
                    "tasks": [
                        {
                            "id": "task_001",
                            "name": "Test Task 1",
                            "status": "completed",
                            "assigned_to": ["user1"],
                            "deadline": "2024-12-31T23:59:59"
                        }
                    ],
                    "dependencies": {},
                    "team_members": [
                        {"id": "user1", "name": "Test User"}
                    ]
                }
                
                result = await orchestrator.process_project_update(test_project)
                return result.get("status") == "success"
            
            success = asyncio.run(test_agents())
            if success:
                self.log("AI agents test passed")
                return True
            else:
                self.log("AI agents test failed", "ERROR")
                return False
                
        except Exception as e:
            self.log(f"AI agents test failed: {e}", "ERROR")
            return False
    
    def start_backend(self):
        """Start the FastAPI backend server"""
        self.log("Starting FastAPI backend server...")
        try:
            # Start FastAPI server
            process = subprocess.Popen([
                sys.executable, '-m', 'uvicorn', 
                'api:app', 
                '--host', '0.0.0.0', 
                '--port', '8000',
                '--reload'
            ], cwd=self.base_dir)
            
            self.processes.append(('backend', process))
            self.log("Backend server started on http://localhost:8000")
            return True
            
        except Exception as e:
            self.log(f"Failed to start backend: {e}", "ERROR")
            return False
    
    def setup_frontend(self):
        """Setup and start the React frontend"""
        self.log("Setting up React frontend...")
        frontend_dir = self.base_dir / 'frontend'
        
        if not frontend_dir.exists():
            self.log("Frontend directory not found", "ERROR")
            return False
        
        try:
            # Install dependencies if needed
            if not (frontend_dir / 'node_modules').exists():
                self.log("Installing frontend dependencies...")
                result = subprocess.run(['npm', 'install'], cwd=frontend_dir, check=True)
            
            # Start development server
            self.log("Starting React development server...")
            process = subprocess.Popen([
                'npm', 'run', 'dev'
            ], cwd=frontend_dir)
            
            self.processes.append(('frontend', process))
            self.log("Frontend server started on http://localhost:3000")
            return True
            
        except Exception as e:
            self.log(f"Failed to setup frontend: {e}", "ERROR")
            return False
    
    def wait_for_servers(self):
        """Wait for servers to be ready"""
        self.log("Waiting for servers to initialize...")
        time.sleep(10)  # Give servers time to start
        
        # Test backend
        try:
            import requests
            response = requests.get('http://localhost:8000/')
            if response.status_code == 200:
                self.log("Backend server is ready")
            else:
                self.log("Backend server not responding properly", "WARNING")
        except Exception as e:
            self.log(f"Backend server check failed: {e}", "WARNING")
        
        # Frontend will be available at localhost:3000
        self.log("Frontend server should be ready at http://localhost:3000")
    
    def cleanup(self, signum=None, frame=None):
        """Clean up processes"""
        self.log("Shutting down application...")
        for name, process in self.processes:
            try:
                self.log(f"Stopping {name} server...")
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            except Exception as e:
                self.log(f"Error stopping {name}: {e}", "WARNING")
        
        self.log("Application shutdown complete")
        sys.exit(0)
    
    def run(self):
        """Main run method"""
        self.log("Starting AI-Powered Project Management SaaS Application")
        self.log("=" * 70)
        
        # Setup signal handlers
        signal.signal(signal.SIGINT, self.cleanup)
        signal.signal(signal.SIGTERM, self.cleanup)
        
        # Check dependencies
        if not self.check_dependencies():
            self.log("Dependency check failed. Exiting.", "ERROR")
            return False
        
        # Setup database
        if not self.setup_database():
            self.log("Database setup failed. Exiting.", "ERROR")
            return False
        
        # Test AI agents
        if not self.test_ai_agents():
            self.log("AI agent test failed. Continuing anyway...", "WARNING")
        
        # Start backend
        if not self.start_backend():
            self.log("Backend startup failed. Exiting.", "ERROR")
            return False
        
        # Setup and start frontend
        if not self.setup_frontend():
            self.log("Frontend setup failed. Continuing with backend only...", "WARNING")
        
        # Wait for servers
        self.wait_for_servers()
        
        # Application ready
        self.log("=" * 70)
        self.log("🚀 AI-POWERED PROJECT MANAGEMENT SAAS READY!")
        self.log("=" * 70)
        self.log("Backend API: http://localhost:8000")
        self.log("Frontend UI: http://localhost:3000")
        self.log("API Documentation: http://localhost:8000/docs")
        self.log("=" * 70)
        self.log("Features Available:")
        self.log("✅ Multi-agent AI system for bottleneck prediction")
        self.log("✅ Real-time collaboration and updates")
        self.log("✅ Gamification with points, badges, and leaderboards")
        self.log("✅ Visual strategy game-like dashboard")
        self.log("✅ Project optimization suggestions")
        self.log("=" * 70)
        self.log("Press Ctrl+C to shutdown")
        
        try:
            # Keep the main thread alive
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.cleanup()

def main():
    """Main entry point"""
    runner = SaaSApplicationRunner()
    runner.run()

if __name__ == "__main__":
    main()