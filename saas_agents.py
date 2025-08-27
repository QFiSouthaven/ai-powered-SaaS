# AI-Powered Project Management SaaS Multi-Agent System
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
import asyncio
import json
import uuid
import logging
from datetime import datetime, timedelta
import numpy as np
from sklearn.ensemble import RandomForestRegressor
import google.generativeai as genai
from config import GOOGLE_API_KEY

# Import error handling
from error_handling import (
    get_error_handler, ErrorContext, ErrorSeverity, ErrorCategory,
    handle_errors, with_retry, with_circuit_breaker,
    handle_ai_agent_error, AIAgentError
)

# Configure logging
logger = logging.getLogger(__name__)

# Configure Gemini
genai.configure(api_key=GOOGLE_API_KEY)

class SaaSAgent(ABC):
    """Enhanced base class for all SaaS agents with monitoring and error handling"""
    
    def __init__(self, name: str, capabilities: List[str]):
        self.name = name
        self.capabilities = capabilities
        self.id = str(uuid.uuid4())
        self.active = True
        self.error_handler = get_error_handler()
        self.execution_count = 0
        self.success_count = 0
        self.error_count = 0
        self.last_execution = None
        
    @abstractmethod
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process incoming data and return results"""
        pass
    
    async def safe_process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Safely process data with error handling and metrics"""
        self.execution_count += 1
        self.last_execution = datetime.utcnow()
        
        try:
            result = await self.process(data)
            self.success_count += 1
            
            # Validate result format
            if not isinstance(result, dict) or 'status' not in result:
                logger.warning(f"Agent {self.name} returned invalid result format")
                result = {
                    'status': 'warning',
                    'message': 'Agent returned invalid format',
                    'data': result,
                    'agent': self.name
                }
            
            return result
            
        except Exception as e:
            self.error_count += 1
            
            context = ErrorContext(
                additional_data={
                    'agent_name': self.name,
                    'agent_id': self.id,
                    'capabilities': self.capabilities,
                    'input_data_type': data.get('type', 'unknown')
                }
            )
            
            await self.error_handler.handle_error(
                exception=e,
                context=context,
                severity=ErrorSeverity.HIGH,
                category=ErrorCategory.AI_AGENT,
                title=f"AI Agent Error: {self.name}"
            )
            
            return {
                'status': 'error',
                'message': f'Agent {self.name} processing failed: {str(e)}',
                'agent': self.name,
                'error_type': type(e).__name__
            }
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get agent health status"""
        success_rate = self.success_count / max(self.execution_count, 1)
        
        status = 'healthy'
        if success_rate < 0.5:
            status = 'critical'
        elif success_rate < 0.8:
            status = 'degraded'
        
        return {
            'agent_name': self.name,
            'agent_id': self.id,
            'status': status,
            'active': self.active,
            'execution_count': self.execution_count,
            'success_count': self.success_count,
            'error_count': self.error_count,
            'success_rate': success_rate,
            'last_execution': self.last_execution.isoformat() if self.last_execution else None,
            'capabilities': self.capabilities
        }
    
    async def communicate(self, target_agent: str, message: Dict[str, Any]) -> None:
        """Send message to another agent"""
        # This will be implemented with the message broker
        logger.debug(f"Agent {self.name} communicating with {target_agent}")
        pass

class DataIngestionAgent(SaaSAgent):
    """Agent responsible for collecting and processing project data"""
    
    def __init__(self):
        super().__init__("DataIngestionAgent", ["data_collection", "data_processing", "validation"])
        self.data_store = {}
        
    @handle_errors(severity=ErrorSeverity.MEDIUM, category=ErrorCategory.AI_AGENT)
    @with_retry(operation_name='ai_agent')
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Collect and process project data with enhanced error handling"""
        try:
            if not data:
                raise ValueError("No data provided for processing")
                
            if data.get("type") == "project_data":
                logger.info(f"Processing project data for project {data.get('project_id')}")
                processed_data = await self._process_project_data(data)
                
                # Validate processed data
                if not processed_data or not processed_data.get('project_id'):
                    raise ValueError("Failed to process project data - invalid result")
                
                self.data_store[data.get("project_id")] = processed_data
                logger.debug(f"Successfully processed and stored data for project {data.get('project_id')}")
                
                return {
                    "status": "success",
                    "processed_data": processed_data,
                    "agent": self.name,
                    "timestamp": datetime.utcnow().isoformat()
                }
            else:
                logger.warning(f"DataIngestionAgent received invalid data type: {data.get('type')}")
                return {"status": "error", "message": "Invalid data type", "agent": self.name}
                
        except Exception as e:
            logger.error(f"DataIngestionAgent processing failed: {str(e)}", exc_info=True)
            raise AIAgentError(f"Data ingestion failed: {str(e)}", self.name)
    
    async def _process_project_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process raw project data with validation"""
        try:
            # Validate required fields
            project_id = data.get("project_id")
            if not project_id:
                raise ValueError("Project ID is required")
            
            project_data = {
                "project_id": project_id,
                "name": data.get("name", ""),
                "description": data.get("description", ""),
                "tasks": data.get("tasks", []),
                "deadlines": data.get("deadlines", {}),
                "dependencies": data.get("dependencies", {}),
                "team_members": data.get("team_members", []),
                "resources": data.get("resources", {}),
                "timestamp": datetime.utcnow().isoformat(),
                "status": data.get("status", "active")
            }
            
            # Validate tasks data
            if not isinstance(project_data["tasks"], list):
                logger.warning(f"Invalid tasks data for project {project_id}, converting to list")
                project_data["tasks"] = []
            
            # Validate and enrich data
            project_data["task_count"] = len(project_data["tasks"])
            project_data["completion_rate"] = self._calculate_completion_rate(project_data["tasks"])
            project_data["risk_factors"] = self._identify_risk_factors(project_data)
            project_data["health_indicators"] = self._calculate_health_indicators(project_data)
            
            return project_data
            
        except Exception as e:
            logger.error(f"Error processing project data: {str(e)}", exc_info=True)
            raise
    
    def _calculate_completion_rate(self, tasks: List[Dict]) -> float:
        """Calculate project completion rate with validation"""
        try:
            if not tasks or not isinstance(tasks, list):
                return 0.0
            
            valid_tasks = [task for task in tasks if isinstance(task, dict)]
            if not valid_tasks:
                return 0.0
                
            completed = sum(1 for task in valid_tasks if task.get("status") == "completed")
            return completed / len(valid_tasks)
            
        except Exception as e:
            logger.error(f"Error calculating completion rate: {str(e)}")
            return 0.0
    
    def _identify_risk_factors(self, project_data: Dict) -> List[str]:
        """Identify potential risk factors with enhanced analysis"""
        risks = []
        try:
            completion_rate = project_data.get("completion_rate", 0)
            task_count = project_data.get("task_count", 0)
            dependencies = project_data.get("dependencies", {})
            
            # Completion rate risks
            if completion_rate < 0.2:
                risks.append("very_low_completion_rate")
            elif completion_rate < 0.5:
                risks.append("low_completion_rate")
            
            # Dependency complexity risks
            dependency_count = len(dependencies) if isinstance(dependencies, dict) else 0
            if task_count > 0 and dependency_count > task_count * 0.7:
                risks.append("very_high_dependency_complexity")
            elif task_count > 0 and dependency_count > task_count * 0.4:
                risks.append("high_dependency_complexity")
            
            # Team size risks
            team_members = project_data.get("team_members", [])
            if isinstance(team_members, list):
                if len(team_members) == 0:
                    risks.append("no_team_assigned")
                elif len(team_members) == 1 and task_count > 5:
                    risks.append("team_understaffed")
            
            # Timeline risks
            tasks = project_data.get("tasks", [])
            if isinstance(tasks, list):
                overdue_tasks = sum(1 for task in tasks 
                                 if isinstance(task, dict) and 
                                    task.get("deadline") and 
                                    datetime.fromisoformat(task["deadline"]) < datetime.utcnow())
                if overdue_tasks > 0:
                    risks.append("overdue_tasks")
            
            return risks
            
        except Exception as e:
            logger.error(f"Error identifying risk factors: {str(e)}")
            return ["risk_analysis_failed"]
    
    def _calculate_health_indicators(self, project_data: Dict) -> Dict[str, Any]:
        """Calculate project health indicators"""
        try:
            return {
                "data_quality_score": self._calculate_data_quality_score(project_data),
                "team_engagement": self._calculate_team_engagement(project_data),
                "timeline_adherence": self._calculate_timeline_adherence(project_data),
                "last_updated": datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Error calculating health indicators: {str(e)}")
            return {"error": "health_calculation_failed"}
    
    def _calculate_data_quality_score(self, project_data: Dict) -> float:
        """Calculate data quality score based on completeness"""
        try:
            score = 0.0
            total_checks = 6
            
            if project_data.get("project_id"): score += 1
            if project_data.get("name"): score += 1
            if project_data.get("tasks"): score += 1
            if project_data.get("team_members"): score += 1
            if project_data.get("completion_rate", -1) >= 0: score += 1
            if project_data.get("timestamp"): score += 1
            
            return score / total_checks
        except:
            return 0.0
    
    def _calculate_team_engagement(self, project_data: Dict) -> float:
        """Calculate team engagement score"""
        try:
            tasks = project_data.get("tasks", [])
            if not tasks:
                return 0.0
            
            assigned_tasks = sum(1 for task in tasks if isinstance(task, dict) and task.get("assigned_to"))
            return assigned_tasks / len(tasks) if tasks else 0.0
        except:
            return 0.0
    
    def _calculate_timeline_adherence(self, project_data: Dict) -> float:
        """Calculate timeline adherence score"""
        try:
            tasks = project_data.get("tasks", [])
            if not tasks:
                return 1.0
            
            tasks_with_deadlines = [task for task in tasks 
                                  if isinstance(task, dict) and task.get("deadline")]
            
            if not tasks_with_deadlines:
                return 0.5  # Neutral score if no deadlines set
            
            on_time_tasks = 0
            for task in tasks_with_deadlines:
                try:
                    deadline = datetime.fromisoformat(task["deadline"])
                    if task.get("status") == "completed":
                        # Assume completed tasks are on time for simplification
                        on_time_tasks += 1
                    elif datetime.utcnow() <= deadline:
                        # Task is still on track
                        on_time_tasks += 1
                except:
                    continue
            
            return on_time_tasks / len(tasks_with_deadlines)
        except:
            return 0.0

class BottleneckPredictionAgent(SaaSAgent):
    """Enhanced AI agent for predicting project bottlenecks"""
    
    def __init__(self):
        super().__init__("BottleneckPredictionAgent", ["ml_prediction", "bottleneck_analysis", "risk_assessment"])
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.is_trained = False
        self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
        self.prediction_cache = {}
        self.cache_ttl = 300  # 5 minutes
        
    @handle_errors(severity=ErrorSeverity.HIGH, category=ErrorCategory.AI_AGENT)
    @with_retry(operation_name='ai_agent')
    @with_circuit_breaker('gemini_api')
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Predict bottlenecks using ML and AI with enhanced error handling"""
        try:
            if not data:
                raise ValueError("No data provided for bottleneck prediction")
                
            if data.get("type") == "bottleneck_prediction":
                project_id = data.get("project_data", {}).get("project_id")
                logger.info(f"Starting bottleneck prediction for project {project_id}")
                
                # Check cache first
                cache_key = f"{project_id}_{hash(str(data))}"
                if self._is_cache_valid(cache_key):
                    logger.debug(f"Using cached prediction for project {project_id}")
                    return self.prediction_cache[cache_key]
                
                predictions = await self._predict_bottlenecks(data)
                
                # Validate predictions
                if not predictions or not isinstance(predictions, dict):
                    raise AIAgentError("Invalid prediction result format", self.name)
                
                result = {
                    "status": "success",
                    "predictions": predictions,
                    "agent": self.name,
                    "timestamp": datetime.utcnow().isoformat(),
                    "cached": False
                }
                
                # Cache the result
                self.prediction_cache[cache_key] = result.copy()
                self.prediction_cache[cache_key]['cached'] = True
                self.prediction_cache[cache_key]['cache_time'] = datetime.utcnow()
                
                logger.info(f"Bottleneck prediction completed for project {project_id}")
                return result
            else:
                logger.warning(f"BottleneckPredictionAgent received invalid data type: {data.get('type')}")
                return {"status": "error", "message": "Invalid data type", "agent": self.name}
                
        except Exception as e:
            logger.error(f"BottleneckPredictionAgent processing failed: {str(e)}", exc_info=True)
            raise AIAgentError(f"Bottleneck prediction failed: {str(e)}", self.name)
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached prediction is still valid"""
        if cache_key not in self.prediction_cache:
            return False
        
        cache_time = self.prediction_cache[cache_key].get('cache_time')
        if not cache_time:
            return False
        
        return (datetime.utcnow() - cache_time).total_seconds() < self.cache_ttl
    
    async def _predict_bottlenecks(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Predict bottlenecks using ML and Gemini AI with enhanced error handling"""
        try:
            project_data = data.get("project_data", {})
            if not project_data:
                raise ValueError("No project data provided for prediction")
            
            # Generate ML-based predictions
            logger.debug("Generating ML-based predictions")
            ml_predictions = self._generate_ml_predictions(project_data)
            
            # Use Gemini for advanced analysis
            logger.debug("Requesting Gemini AI analysis")
            ai_analysis = await self._generate_ai_analysis(project_data)
            
            # Generate comprehensive recommendations
            recommendations = self._generate_recommendations(ml_predictions, ai_analysis)
            
            # Calculate confidence score
            confidence_score = self._calculate_prediction_confidence(ml_predictions, project_data)
            
            return {
                "bottleneck_probability": ml_predictions["probability"],
                "high_risk_tasks": ml_predictions["high_risk_tasks"],
                "ai_insights": ai_analysis,
                "recommendations": recommendations,
                "confidence_score": confidence_score,
                "prediction_factors": ml_predictions.get("factors", {}),
                "analysis_timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in bottleneck prediction: {str(e)}", exc_info=True)
            # Return fallback prediction
            return {
                "bottleneck_probability": 0.5,
                "high_risk_tasks": [],
                "ai_insights": f"Prediction analysis failed: {str(e)}",
                "recommendations": ["Monitor project closely due to analysis issues"],
                "confidence_score": 0.1,
                "error": "prediction_analysis_failed"
            }
    
    def _generate_ml_predictions(self, project_data: Dict) -> Dict[str, Any]:
        """Generate enhanced ML-based bottleneck predictions"""
        try:
            # For MVP, use enhanced rule-based system (can be enhanced with trained ML model)
            tasks = project_data.get("tasks", [])
            dependencies = project_data.get("dependencies", {})
            team_members = project_data.get("team_members", [])
            
            if not isinstance(tasks, list):
                tasks = []
            
            high_risk_tasks = []
            total_risk_score = 0
            risk_factors = {}
            
            # Team workload analysis
            workload_distribution = self._analyze_workload_distribution(tasks, team_members)
            
            for task in tasks:
                if not isinstance(task, dict):
                    continue
                    
                risk_score = 0
                task_factors = []
                task_id = task.get("id")
                
                # Dependency risk
                if task_id in dependencies and isinstance(dependencies[task_id], list):
                    dependency_count = len(dependencies[task_id])
                    dependency_risk = min(dependency_count * 0.15, 0.6)
                    risk_score += dependency_risk
                    if dependency_risk > 0.3:
                        task_factors.append(f"High dependencies ({dependency_count})")
                
                # Deadline risk
                deadline = task.get("deadline") or task.get("due_date")
                if deadline:
                    try:
                        deadline_dt = datetime.fromisoformat(deadline) if isinstance(deadline, str) else deadline
                        days_until_deadline = (deadline_dt - datetime.utcnow()).days
                        
                        if days_until_deadline < 0:
                            risk_score += 0.8
                            task_factors.append("Overdue")
                        elif days_until_deadline < 2:
                            risk_score += 0.6
                            task_factors.append("Due very soon")
                        elif days_until_deadline < 7:
                            risk_score += 0.3
                            task_factors.append("Due soon")
                    except:
                        pass
                
                # Resource allocation risk
                assigned_to = task.get("assigned_to")
                if assigned_to:
                    if isinstance(assigned_to, list) and len(assigned_to) > 3:
                        risk_score += 0.25
                        task_factors.append("Too many assignees")
                    elif not assigned_to or (isinstance(assigned_to, list) and len(assigned_to) == 0):
                        risk_score += 0.4
                        task_factors.append("No assignee")
                else:
                    risk_score += 0.4
                    task_factors.append("No assignee")
                
                # Priority-based risk
                priority = task.get("priority", "medium").lower()
                if priority == "critical":
                    risk_score += 0.3
                    task_factors.append("Critical priority")
                elif priority == "high":
                    risk_score += 0.2
                    task_factors.append("High priority")
                
                # Status-based risk
                status = task.get("status", "").lower()
                if status == "blocked":
                    risk_score += 0.7
                    task_factors.append("Currently blocked")
                elif status == "pending" and deadline:
                    risk_score += 0.2
                    task_factors.append("Not started")
                
                # Workload risk
                if assigned_to and workload_distribution.get(assigned_to, 0) > 5:
                    risk_score += 0.2
                    task_factors.append("Assignee overloaded")
                
                if risk_score > 0.5:
                    high_risk_tasks.append({
                        "task_id": task_id,
                        "task_name": task.get("name") or task.get("title", "Unknown"),
                        "risk_score": min(risk_score, 1.0),
                        "risk_factors": task_factors,
                        "priority": priority,
                        "status": status
                    })
                
                total_risk_score += risk_score
            
            # Calculate overall probability
            if tasks:
                base_probability = total_risk_score / len(tasks)
                
                # Adjust based on project factors
                completion_rate = project_data.get("completion_rate", 0)
                if completion_rate < 0.3:
                    base_probability += 0.2
                elif completion_rate > 0.8:
                    base_probability -= 0.1
                
                probability = min(max(base_probability, 0), 1.0)
            else:
                probability = 0.5  # Unknown state
            
            # Identify system-wide risk factors
            risk_factors = self._identify_system_risk_factors(project_data, workload_distribution)
            
            return {
                "probability": probability,
                "high_risk_tasks": sorted(high_risk_tasks, key=lambda x: x["risk_score"], reverse=True),
                "factors": risk_factors,
                "workload_analysis": workload_distribution,
                "total_tasks_analyzed": len(tasks),
                "high_risk_task_count": len(high_risk_tasks)
            }
            
        except Exception as e:
            logger.error(f"Error in ML predictions: {str(e)}", exc_info=True)
            return {
                "probability": 0.5,
                "high_risk_tasks": [],
                "error": "ml_prediction_failed"
            }
    
    def _analyze_workload_distribution(self, tasks: List[Dict], team_members: List[Dict]) -> Dict[str, int]:
        """Analyze workload distribution across team members"""
        try:
            workload = {}
            
            for task in tasks:
                if not isinstance(task, dict):
                    continue
                    
                assigned_to = task.get("assigned_to")
                if assigned_to:
                    if isinstance(assigned_to, list):
                        for assignee in assigned_to:
                            workload[assignee] = workload.get(assignee, 0) + 1
                    else:
                        workload[assigned_to] = workload.get(assigned_to, 0) + 1
            
            return workload
        except Exception as e:
            logger.error(f"Error analyzing workload: {str(e)}")
            return {}
    
    def _identify_system_risk_factors(self, project_data: Dict, workload_distribution: Dict) -> Dict[str, Any]:
        """Identify system-wide risk factors"""
        try:
            factors = {
                "team_risks": [],
                "timeline_risks": [],
                "resource_risks": [],
                "dependency_risks": []
            }
            
            # Team risks
            team_members = project_data.get("team_members", [])
            if len(team_members) == 0:
                factors["team_risks"].append("No team members assigned")
            elif len(team_members) == 1:
                factors["team_risks"].append("Single point of failure - only one team member")
            
            # Workload risks
            if workload_distribution:
                max_workload = max(workload_distribution.values()) if workload_distribution.values() else 0
                avg_workload = sum(workload_distribution.values()) / len(workload_distribution) if workload_distribution else 0
                
                if max_workload > avg_workload * 2:
                    factors["resource_risks"].append("Uneven workload distribution")
                if max_workload > 8:
                    factors["resource_risks"].append("Team member(s) heavily overloaded")
            
            # Timeline risks
            completion_rate = project_data.get("completion_rate", 0)
            if completion_rate < 0.2:
                factors["timeline_risks"].append("Very low completion rate")
            elif completion_rate < 0.5:
                factors["timeline_risks"].append("Below average completion rate")
            
            # Dependency risks
            dependencies = project_data.get("dependencies", {})
            task_count = project_data.get("task_count", 0)
            if isinstance(dependencies, dict) and task_count > 0:
                dependency_ratio = len(dependencies) / task_count
                if dependency_ratio > 0.6:
                    factors["dependency_risks"].append("High dependency complexity")
            
            return factors
        except Exception as e:
            logger.error(f"Error identifying system risk factors: {str(e)}")
            return {"error": "risk_factor_analysis_failed"}
    
    def _calculate_prediction_confidence(self, ml_predictions: Dict, project_data: Dict) -> float:
        """Calculate confidence score for predictions"""
        try:
            confidence = 0.7  # Base confidence
            
            # Adjust based on data quality
            task_count = len(project_data.get("tasks", []))
            if task_count == 0:
                confidence -= 0.4
            elif task_count < 3:
                confidence -= 0.2
            elif task_count > 10:
                confidence += 0.1
            
            # Adjust based on data completeness
            if project_data.get("team_members"):
                confidence += 0.1
            if project_data.get("dependencies"):
                confidence += 0.1
            
            # Adjust based on prediction consistency
            if ml_predictions.get("error"):
                confidence -= 0.3
            
            return min(max(confidence, 0.1), 1.0)
        except:
            return 0.5
    
    async def _generate_ai_analysis(self, project_data: Dict) -> str:
        """Use Gemini AI for advanced project analysis with enhanced error handling"""
        try:
            # Prepare comprehensive project summary
            tasks = project_data.get('tasks', [])
            completion_rate = project_data.get('completion_rate', 0)
            dependencies = project_data.get('dependencies', {})
            team_members = project_data.get('team_members', [])
            risk_factors = project_data.get('risk_factors', [])
            
            # Calculate additional metrics
            overdue_tasks = 0
            blocked_tasks = 0
            high_priority_tasks = 0
            
            for task in tasks:
                if isinstance(task, dict):
                    if task.get('status', '').lower() == 'blocked':
                        blocked_tasks += 1
                    if task.get('priority', '').lower() in ['high', 'critical']:
                        high_priority_tasks += 1
                    if task.get('deadline'):
                        try:
                            deadline = datetime.fromisoformat(task['deadline'])
                            if deadline < datetime.utcnow() and task.get('status') != 'completed':
                                overdue_tasks += 1
                        except:
                            pass
            
            prompt = f"""
            As an AI project management consultant, analyze this project for bottlenecks and provide actionable insights:
            
            PROJECT OVERVIEW:
            - Project: {project_data.get('name', 'Unnamed Project')}
            - Total Tasks: {len(tasks)}
            - Completion Rate: {completion_rate:.1%}
            - Team Size: {len(team_members)}
            - Dependencies: {len(dependencies)}
            
            RISK INDICATORS:
            - Risk Factors: {', '.join(risk_factors) if risk_factors else 'None identified'}
            - Overdue Tasks: {overdue_tasks}
            - Blocked Tasks: {blocked_tasks}
            - High Priority Tasks: {high_priority_tasks}
            
            ANALYSIS REQUEST:
            Provide a concise analysis focusing on:
            1. Primary bottleneck risks and their likelihood
            2. Resource allocation and workload issues
            3. Timeline and deadline concerns
            4. Team coordination challenges
            5. Specific actionable recommendations
            
            Format your response as clear, prioritized insights. Keep under 250 words and focus on actionable recommendations.
            """
            
            logger.debug("Requesting Gemini analysis")
            response = await asyncio.wait_for(
                asyncio.create_task(self._call_gemini_api(prompt)),
                timeout=15.0
            )
            
            if response and len(response.strip()) > 10:
                logger.debug("Received successful Gemini analysis")
                return response.strip()
            else:
                logger.warning("Gemini returned empty or invalid response")
                return self._generate_fallback_analysis(project_data)
                
        except asyncio.TimeoutError:
            logger.warning("Gemini API request timed out")
            return self._generate_fallback_analysis(project_data)
        except Exception as e:
            logger.error(f"Gemini AI analysis failed: {str(e)}", exc_info=True)
            return self._generate_fallback_analysis(project_data)
    
    async def _call_gemini_api(self, prompt: str) -> str:
        """Make actual API call to Gemini"""
        try:
            response = self.gemini_model.generate_content(prompt)
            return response.text if response else ""
        except Exception as e:
            logger.error(f"Gemini API call failed: {str(e)}")
            raise
    
    def _generate_fallback_analysis(self, project_data: Dict) -> str:
        """Generate fallback analysis when AI is unavailable"""
        try:
            analysis_parts = []
            
            completion_rate = project_data.get('completion_rate', 0)
            task_count = len(project_data.get('tasks', []))
            team_size = len(project_data.get('team_members', []))
            risk_factors = project_data.get('risk_factors', [])
            
            # Completion rate analysis
            if completion_rate < 0.3:
                analysis_parts.append("🔴 CRITICAL: Very low completion rate suggests significant project delays or scope issues.")
            elif completion_rate < 0.6:
                analysis_parts.append("🟡 WARNING: Below-average completion rate indicates potential bottlenecks.")
            else:
                analysis_parts.append("🟢 POSITIVE: Good completion rate indicates healthy project progress.")
            
            # Team analysis
            if team_size == 0:
                analysis_parts.append("🔴 CRITICAL: No team members assigned - immediate attention required.")
            elif team_size == 1 and task_count > 5:
                analysis_parts.append("🟡 WARNING: Single team member may become bottleneck for larger project.")
            
            # Risk factor analysis
            if 'high_dependency_complexity' in risk_factors:
                analysis_parts.append("🟡 DEPENDENCY RISK: Complex task dependencies may cause cascade delays.")
            
            if 'overdue_tasks' in risk_factors:
                analysis_parts.append("🔴 TIMELINE RISK: Overdue tasks detected - require immediate attention.")
            
            # Recommendations
            recommendations = []
            if completion_rate < 0.5:
                recommendations.append("Conduct team standup to identify blockers")
            if team_size <= 2 and task_count > 10:
                recommendations.append("Consider additional team members or task prioritization")
            if len(project_data.get('dependencies', {})) > task_count * 0.5:
                recommendations.append("Review and simplify task dependencies where possible")
            
            if recommendations:
                analysis_parts.append(f"\nRECOMMENDATIONS: {'; '.join(recommendations)}")
            
            return "\n".join(analysis_parts) or "Project analysis completed. Monitor key metrics regularly."
            
        except Exception as e:
            logger.error(f"Error generating fallback analysis: {str(e)}")
            return "Unable to generate project analysis at this time. Please review project metrics manually."
    
    def _generate_recommendations(self, ml_predictions: Dict, ai_analysis: str) -> List[str]:
        """Generate comprehensive actionable recommendations"""
        try:
            recommendations = []
            probability = ml_predictions.get("probability", 0)
            high_risk_tasks = ml_predictions.get("high_risk_tasks", [])
            factors = ml_predictions.get("factors", {})
            
            # Priority-based recommendations
            if probability > 0.8:
                recommendations.append("🔴 URGENT: Very high bottleneck risk - immediate intervention required")
                recommendations.append("Schedule emergency project review meeting within 24 hours")
            elif probability > 0.6:
                recommendations.append("🟡 HIGH PRIORITY: Significant bottleneck risk - take corrective action")
                recommendations.append("Review project timeline and resource allocation")
            elif probability > 0.4:
                recommendations.append("🟡 MODERATE: Monitor closely and prepare contingency plans")
            
            # Task-specific recommendations
            if len(high_risk_tasks) > 0:
                if len(high_risk_tasks) > 5:
                    recommendations.append(f"Critical: {len(high_risk_tasks)} high-risk tasks need immediate attention")
                else:
                    task_names = [task.get('task_name', 'Unknown') for task in high_risk_tasks[:3]]
                    recommendations.append(f"Focus on high-risk tasks: {', '.join(task_names)}")
                
                # Check for specific risk patterns
                overdue_tasks = [t for t in high_risk_tasks if 'Overdue' in t.get('risk_factors', [])]
                if overdue_tasks:
                    recommendations.append(f"Address {len(overdue_tasks)} overdue task(s) immediately")
                
                blocked_tasks = [t for t in high_risk_tasks if 'Currently blocked' in t.get('risk_factors', [])]
                if blocked_tasks:
                    recommendations.append(f"Unblock {len(blocked_tasks)} blocked task(s) to prevent cascade delays")
            
            # Team and resource recommendations
            team_risks = factors.get("team_risks", [])
            if "No team members assigned" in team_risks:
                recommendations.append("CRITICAL: Assign team members to project immediately")
            elif "Single point of failure" in team_risks:
                recommendations.append("Consider adding backup team member to reduce single-point-of-failure risk")
            
            resource_risks = factors.get("resource_risks", [])
            if "Team member(s) heavily overloaded" in resource_risks:
                recommendations.append("Redistribute workload or add resources to prevent team burnout")
            elif "Uneven workload distribution" in resource_risks:
                recommendations.append("Balance task assignment across team members")
            
            # Timeline recommendations
            timeline_risks = factors.get("timeline_risks", [])
            if timeline_risks:
                if "Very low completion rate" in timeline_risks:
                    recommendations.append("Conduct project health check - consider scope adjustment")
                else:
                    recommendations.append("Review project timeline and adjust milestones if needed")
            
            # Dependency recommendations
            dependency_risks = factors.get("dependency_risks", [])
            if "High dependency complexity" in dependency_risks:
                recommendations.append("Simplify task dependencies where possible to reduce coordination overhead")
                recommendations.append("Create dependency mapping to identify critical path")
            
            # General best practices
            if probability > 0.3:
                recommendations.extend([
                    "Increase daily standup frequency to catch issues early",
                    "Consider breaking large tasks into smaller, manageable pieces",
                    "Prepare contingency plans for identified risk scenarios"
                ])
            
            # Ensure we have at least some recommendations
            if not recommendations:
                recommendations = [
                    "Continue monitoring project health metrics",
                    "Maintain regular team communication",
                    "Review and update task priorities regularly"
                ]
            
            return recommendations[:10]  # Limit to top 10 recommendations
            
        except Exception as e:
            logger.error(f"Error generating recommendations: {str(e)}", exc_info=True)
            return [
                "Monitor project progress closely",
                "Maintain regular team communication",
                "Address any blockers as they arise"
            ]

class OptimizationSuggestionAgent(SaaSAgent):
    """Enhanced agent for suggesting task scheduling and resource optimizations"""
    
    def __init__(self):
        super().__init__("OptimizationSuggestionAgent", ["optimization", "scheduling", "resource_allocation"])
        self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
        self.optimization_cache = {}
        self.cache_ttl = 600  # 10 minutes
    
    @handle_errors(severity=ErrorSeverity.MEDIUM, category=ErrorCategory.AI_AGENT)
    @with_retry(operation_name='ai_agent')
    @with_circuit_breaker('gemini_api')
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate optimization suggestions with enhanced error handling"""
        try:
            if not data:
                raise ValueError("No data provided for optimization")
                
            if data.get("type") == "optimization_request":
                project_id = data.get("project_data", {}).get("project_id")
                logger.info(f"Generating optimization suggestions for project {project_id}")
                
                # Check cache
                cache_key = f"{project_id}_{hash(str(data))}"
                if self._is_cache_valid(cache_key):
                    logger.debug(f"Using cached optimization for project {project_id}")
                    return self.optimization_cache[cache_key]
                
                suggestions = await self._generate_optimizations(data)
                
                if not suggestions or not isinstance(suggestions, dict):
                    raise AIAgentError("Invalid optimization result format", self.name)
                
                result = {
                    "status": "success",
                    "suggestions": suggestions,
                    "agent": self.name,
                    "timestamp": datetime.utcnow().isoformat(),
                    "cached": False
                }
                
                # Cache the result
                self.optimization_cache[cache_key] = result.copy()
                self.optimization_cache[cache_key]['cached'] = True
                self.optimization_cache[cache_key]['cache_time'] = datetime.utcnow()
                
                logger.info(f"Optimization suggestions generated for project {project_id}")
                return result
            else:
                logger.warning(f"OptimizationSuggestionAgent received invalid data type: {data.get('type')}")
                return {"status": "error", "message": "Invalid data type", "agent": self.name}
                
        except Exception as e:
            logger.error(f"OptimizationSuggestionAgent processing failed: {str(e)}", exc_info=True)
            raise AIAgentError(f"Optimization generation failed: {str(e)}", self.name)
    
    def _is_cache_valid(self, cache_key: str) -> bool:
        """Check if cached optimization is still valid"""
        if cache_key not in self.optimization_cache:
            return False
        
        cache_time = self.optimization_cache[cache_key].get('cache_time')
        if not cache_time:
            return False
        
        return (datetime.utcnow() - cache_time).total_seconds() < self.cache_ttl
    
    async def _generate_optimizations(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive optimization suggestions"""
        project_data = data.get("project_data", {})
        bottleneck_data = data.get("bottleneck_predictions", {})
        
        # Task scheduling optimization
        task_optimizations = self._optimize_task_scheduling(project_data, bottleneck_data)
        
        # Resource allocation optimization
        resource_optimizations = self._optimize_resource_allocation(project_data)
        
        # AI-powered strategic suggestions
        ai_suggestions = await self._generate_ai_suggestions(project_data, bottleneck_data)
        
        return {
            "task_scheduling": task_optimizations,
            "resource_allocation": resource_optimizations,
            "ai_suggestions": ai_suggestions,
            "impact_score": self._calculate_impact_score(task_optimizations, resource_optimizations)
        }
    
    def _optimize_task_scheduling(self, project_data: Dict, bottleneck_data: Dict) -> Dict[str, Any]:
        """Optimize task scheduling based on dependencies and risks"""
        tasks = project_data.get("tasks", [])
        high_risk_tasks = bottleneck_data.get("high_risk_tasks", [])
        
        optimizations = {
            "priority_tasks": [],
            "parallel_opportunities": [],
            "timeline_adjustments": []
        }
        
        # Prioritize high-risk tasks
        for risk_task in high_risk_tasks:
            optimizations["priority_tasks"].append({
                "task_id": risk_task["task_id"],
                "reason": "High bottleneck risk",
                "suggested_action": "Move to top priority"
            })
        
        # Identify parallel execution opportunities
        independent_tasks = [task for task in tasks if not self._has_dependencies(task, project_data.get("dependencies", {}))]
        if len(independent_tasks) > 1:
            optimizations["parallel_opportunities"] = independent_tasks[:3]  # Top 3
        
        return optimizations
    
    def _optimize_resource_allocation(self, project_data: Dict) -> Dict[str, Any]:
        """Optimize resource allocation across tasks"""
        team_members = project_data.get("team_members", [])
        tasks = project_data.get("tasks", [])
        
        # Calculate current workload distribution
        workload = {member["id"]: 0 for member in team_members}
        for task in tasks:
            if task.get("assigned_to"):
                for assignee in task["assigned_to"]:
                    workload[assignee] = workload.get(assignee, 0) + 1
        
        # Identify overallocation and underutilization
        avg_workload = sum(workload.values()) / len(workload) if workload else 0
        
        return {
            "workload_distribution": workload,
            "rebalancing_suggestions": [
                {
                    "from": k,
                    "to": min(workload, key=workload.get),
                    "reason": "Workload balancing"
                } for k, v in workload.items() if v > avg_workload * 1.5
            ]
        }
    
    async def _generate_ai_suggestions(self, project_data: Dict, bottleneck_data: Dict) -> str:
        """Generate AI-powered optimization suggestions"""
        prompt = f"""
        Based on this project analysis, provide optimization suggestions:
        
        Project Data:
        - Total Tasks: {len(project_data.get('tasks', []))}
        - Completion Rate: {project_data.get('completion_rate', 0):.2%}
        - High Risk Tasks: {len(bottleneck_data.get('high_risk_tasks', []))}
        - Bottleneck Probability: {bottleneck_data.get('bottleneck_probability', 0):.2%}
        
        Provide 3-5 specific, actionable optimization suggestions for:
        1. Task sequencing
        2. Resource reallocation
        3. Timeline optimization
        4. Risk mitigation
        
        Keep suggestions concise and implementable.
        """
        
        try:
            response = self.gemini_model.generate_content(prompt)
            return response.text
        except Exception as e:
            return f"AI suggestions unavailable: {str(e)}"
    
    def _has_dependencies(self, task: Dict, dependencies: Dict) -> bool:
        """Check if task has dependencies"""
        return task.get("id") in dependencies
    
    def _calculate_impact_score(self, task_opts: Dict, resource_opts: Dict) -> float:
        """Calculate optimization impact score"""
        score = 0.0
        score += len(task_opts.get("priority_tasks", [])) * 0.3
        score += len(task_opts.get("parallel_opportunities", [])) * 0.2
        score += len(resource_opts.get("rebalancing_suggestions", [])) * 0.4
        return min(score, 1.0)

class GamificationAgent(SaaSAgent):
    """Agent for managing gamification elements"""
    
    def __init__(self):
        super().__init__("GamificationAgent", ["gamification", "achievements", "scoring"])
        self.point_system = {
            "task_completed": 10,
            "early_completion": 15,
            "dependency_resolved": 5,
            "bottleneck_avoided": 20,
            "collaboration_bonus": 8
        }
        
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process gamification events and updates"""
        if data.get("type") == "gamification_update":
            return await self._update_gamification(data)
        elif data.get("type") == "leaderboard_request":
            return await self._generate_leaderboard(data)
        return {"status": "error", "message": "Invalid data type", "agent": self.name}
    
    async def _update_gamification(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Update points, badges, and achievements"""
        user_id = data.get("user_id")
        event = data.get("event")
        project_id = data.get("project_id")
        
        points_earned = self.point_system.get(event, 0)
        badges_earned = self._check_badge_eligibility(data)
        achievements = self._check_achievements(data)
        
        return {
            "status": "success",
            "user_id": user_id,
            "points_earned": points_earned,
            "badges_earned": badges_earned,
            "achievements": achievements,
            "agent": self.name
        }
    
    def _check_badge_eligibility(self, data: Dict) -> List[Dict]:
        """Check if user earned any badges"""
        badges = []
        event = data.get("event")
        
        if event == "task_completed":
            badges.append({
                "badge_id": "task_master",
                "name": "Task Master",
                "description": "Completed a task successfully"
            })
        elif event == "early_completion":
            badges.append({
                "badge_id": "speed_demon",
                "name": "Speed Demon",
                "description": "Completed task ahead of schedule"
            })
        elif event == "bottleneck_avoided":
            badges.append({
                "badge_id": "crisis_averted",
                "name": "Crisis Averted",
                "description": "Successfully avoided a predicted bottleneck"
            })
            
        return badges
    
    def _check_achievements(self, data: Dict) -> List[Dict]:
        """Check for milestone achievements"""
        # This would typically check against a database of user progress
        # For MVP, return example achievements
        return [
            {
                "achievement_id": "project_hero",
                "name": "Project Hero",
                "progress": 0.7,
                "description": "Complete 10 high-priority tasks",
                "unlocked": False
            }
        ]
    
    async def _generate_leaderboard(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate project leaderboard"""
        project_id = data.get("project_id")
        
        # Mock leaderboard data for MVP
        leaderboard = [
            {"user_id": "user1", "name": "Alice", "points": 245, "rank": 1},
            {"user_id": "user2", "name": "Bob", "points": 230, "rank": 2},
            {"user_id": "user3", "name": "Charlie", "points": 200, "rank": 3}
        ]
        
        return {
            "status": "success",
            "leaderboard": leaderboard,
            "total_participants": len(leaderboard),
            "agent": self.name
        }

class UserInterfaceAgent(SaaSAgent):
    """Agent for handling dynamic UI and real-time updates"""
    
    def __init__(self):
        super().__init__("UserInterfaceAgent", ["ui_updates", "real_time", "notifications"])
        self.active_connections = set()
        
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Process UI updates and notifications"""
        if data.get("type") == "ui_update":
            return await self._broadcast_update(data)
        elif data.get("type") == "notification":
            return await self._send_notification(data)
        return {"status": "error", "message": "Invalid data type", "agent": self.name}
    
    async def _broadcast_update(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Broadcast real-time updates to connected clients"""
        update = {
            "type": "real_time_update",
            "data": data.get("update_data"),
            "timestamp": datetime.now().isoformat(),
            "project_id": data.get("project_id")
        }
        
        # In a real implementation, this would use WebSocket connections
        # For MVP, we'll simulate the broadcast
        return {
            "status": "success",
            "update_sent": True,
            "connections_notified": len(self.active_connections),
            "agent": self.name
        }
    
    async def _send_notification(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Send targeted notifications to users"""
        notification = {
            "user_id": data.get("user_id"),
            "message": data.get("message"),
            "type": data.get("notification_type", "info"),
            "timestamp": datetime.now().isoformat()
        }
        
        return {
            "status": "success",
            "notification_sent": True,
            "notification": notification,
            "agent": self.name
        }

class ProjectManagementOrchestrator:
    """Enhanced main orchestrator with comprehensive monitoring and error handling"""
    
    def __init__(self):
        self.agents = {
            "data_ingestion": DataIngestionAgent(),
            "bottleneck_prediction": BottleneckPredictionAgent(),
            "optimization": OptimizationSuggestionAgent(),
            "gamification": GamificationAgent(),
            "ui": UserInterfaceAgent()
        }
        self.project_data_cache = {}
        self.error_handler = get_error_handler()
        self.orchestration_stats = {
            'total_requests': 0,
            'successful_requests': 0,
            'failed_requests': 0,
            'last_request_time': None
        }
        
        logger.info(f"Initialized ProjectManagementOrchestrator with {len(self.agents)} agents")
    
    def get_orchestrator_health(self) -> Dict[str, Any]:
        """Get overall orchestrator health status"""
        agent_health = {}
        overall_status = 'healthy'
        
        for name, agent in self.agents.items():
            health = agent.get_health_status()
            agent_health[name] = health
            
            if health['status'] == 'critical':
                overall_status = 'critical'
            elif health['status'] == 'degraded' and overall_status != 'critical':
                overall_status = 'degraded'
        
        success_rate = (
            self.orchestration_stats['successful_requests'] / 
            max(self.orchestration_stats['total_requests'], 1)
        )
        
        return {
            'overall_status': overall_status,
            'agents': agent_health,
            'orchestration_stats': self.orchestration_stats,
            'success_rate': success_rate,
            'cache_size': len(self.project_data_cache),
            'timestamp': datetime.utcnow().isoformat()
        }
        
    @handle_errors(severity=ErrorSeverity.HIGH, category=ErrorCategory.AI_AGENT)
    async def process_project_update(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a complete project update through all agents with comprehensive error handling"""
        self.orchestration_stats['total_requests'] += 1
        self.orchestration_stats['last_request_time'] = datetime.utcnow()
        
        project_id = project_data.get("project_id")
        
        try:
            logger.info(f"Starting project update orchestration for project {project_id}")
            
            if not project_id:
                raise ValueError("Project ID is required for processing")
            
            results = {}
            errors = []
            
            # Step 1: Data Ingestion (critical step)
            logger.debug(f"Step 1: Data Ingestion for project {project_id}")
            try:
                ingestion_result = await self.agents["data_ingestion"].safe_process({
                    "type": "project_data",
                    **project_data
                })
                
                if ingestion_result["status"] != "success":
                    raise AIAgentError(f"Data ingestion failed: {ingestion_result.get('message', 'Unknown error')}", "DataIngestionAgent")
                
                processed_data = ingestion_result["processed_data"]
                results["data_processing"] = ingestion_result
                
            except Exception as e:
                logger.error(f"Critical error in data ingestion for project {project_id}: {str(e)}")
                self.orchestration_stats['failed_requests'] += 1
                return {
                    "status": "error",
                    "project_id": project_id,
                    "error": "Data ingestion failed - cannot proceed",
                    "details": str(e)
                }
            
            # Step 2: Bottleneck Prediction (important but not critical)
            logger.debug(f"Step 2: Bottleneck Prediction for project {project_id}")
            try:
                prediction_result = await self.agents["bottleneck_prediction"].safe_process({
                    "type": "bottleneck_prediction",
                    "project_data": processed_data
                })
                results["bottleneck_predictions"] = prediction_result
                
                if prediction_result["status"] == "error":
                    errors.append(f"Bottleneck prediction: {prediction_result.get('message')}")
                    
            except Exception as e:
                logger.warning(f"Bottleneck prediction failed for project {project_id}: {str(e)}")
                errors.append(f"Bottleneck prediction failed: {str(e)}")
                results["bottleneck_predictions"] = {
                    "status": "error",
                    "message": "Bottleneck prediction unavailable",
                    "agent": "BottleneckPredictionAgent"
                }
            
            # Step 3: Optimization Suggestions (important but not critical)
            logger.debug(f"Step 3: Optimization Suggestions for project {project_id}")
            try:
                optimization_result = await self.agents["optimization"].safe_process({
                    "type": "optimization_request",
                    "project_data": processed_data,
                    "bottleneck_predictions": results.get("bottleneck_predictions", {}).get("predictions", {})
                })
                results["optimizations"] = optimization_result
                
                if optimization_result["status"] == "error":
                    errors.append(f"Optimization: {optimization_result.get('message')}")
                    
            except Exception as e:
                logger.warning(f"Optimization generation failed for project {project_id}: {str(e)}")
                errors.append(f"Optimization generation failed: {str(e)}")
                results["optimizations"] = {
                    "status": "error",
                    "message": "Optimization suggestions unavailable",
                    "agent": "OptimizationSuggestionAgent"
                }
            
            # Step 4: Gamification Updates (non-critical)
            logger.debug(f"Step 4: Gamification Updates for project {project_id}")
            gamification_results = []
            try:
                tasks = processed_data.get("tasks", [])
                for task in tasks:
                    if isinstance(task, dict) and task.get("status") == "completed":
                        assigned_to = task.get("assigned_to")
                        if assigned_to:
                            try:
                                gamification_result = await self.agents["gamification"].safe_process({
                                    "type": "gamification_update",
                                    "user_id": assigned_to if isinstance(assigned_to, str) else assigned_to[0],
                                    "event": "task_completed",
                                    "project_id": project_id
                                })
                                gamification_results.append(gamification_result)
                            except Exception as e:
                                logger.debug(f"Gamification update failed for task {task.get('id')}: {str(e)}")
                                
                results["gamification"] = gamification_results
                
            except Exception as e:
                logger.warning(f"Gamification processing failed for project {project_id}: {str(e)}")
                errors.append(f"Gamification updates failed: {str(e)}")
                results["gamification"] = []
            
            # Step 5: UI Updates (non-critical)
            logger.debug(f"Step 5: UI Updates for project {project_id}")
            try:
                ui_result = await self.agents["ui"].safe_process({
                    "type": "ui_update",
                    "project_id": project_id,
                    "update_data": {
                        "predictions": results.get("bottleneck_predictions"),
                        "optimizations": results.get("optimizations"),
                        "gamification": results.get("gamification", [])
                    }
                })
                results["ui_updates"] = ui_result
                
                if ui_result["status"] == "error":
                    errors.append(f"UI updates: {ui_result.get('message')}")
                    
            except Exception as e:
                logger.warning(f"UI updates failed for project {project_id}: {str(e)}")
                errors.append(f"UI updates failed: {str(e)}")
                results["ui_updates"] = {
                    "status": "error",
                    "message": "UI updates unavailable",
                    "agent": "UserInterfaceAgent"
                }
            
            # Cache results
            try:
                self.project_data_cache[project_id] = {
                    "processed_data": processed_data,
                    "predictions": results.get("bottleneck_predictions"),
                    "optimizations": results.get("optimizations"),
                    "gamification": results.get("gamification", []),
                    "timestamp": datetime.utcnow().isoformat(),
                    "errors": errors
                }
            except Exception as e:
                logger.warning(f"Failed to cache results for project {project_id}: {str(e)}")
            
            # Determine overall status
            if not errors:
                status = "success"
                self.orchestration_stats['successful_requests'] += 1
            elif len(errors) < 3:  # Some errors but core functionality works
                status = "partial_success"
                self.orchestration_stats['successful_requests'] += 1
            else:
                status = "degraded"
                self.orchestration_stats['failed_requests'] += 1
            
            logger.info(f"Project update orchestration completed for project {project_id} with status: {status}")
            
            return {
                "status": status,
                "project_id": project_id,
                "results": results,
                "errors": errors if errors else None,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Critical orchestration error for project {project_id}: {str(e)}", exc_info=True)
            self.orchestration_stats['failed_requests'] += 1
            
            context = ErrorContext(
                project_id=project_id,
                additional_data={
                    'orchestrator_stats': self.orchestration_stats,
                    'agent_count': len(self.agents)
                }
            )
            
            await self.error_handler.handle_error(
                exception=e,
                context=context,
                severity=ErrorSeverity.CRITICAL,
                category=ErrorCategory.AI_AGENT,
                title="Orchestration Critical Failure"
            )
            
            return {
                "status": "error",
                "project_id": project_id,
                "error": "Critical orchestration failure",
                "details": str(e),
                "timestamp": datetime.utcnow().isoformat()
            }
    
    @handle_errors(severity=ErrorSeverity.MEDIUM, category=ErrorCategory.AI_AGENT)
    async def get_project_insights(self, project_id: str) -> Dict[str, Any]:
        """Get comprehensive project insights with enhanced error handling"""
        try:
            logger.info(f"Retrieving project insights for project {project_id}")
            
            if not project_id:
                raise ValueError("Project ID is required")
            
            if project_id not in self.project_data_cache:
                logger.warning(f"Project {project_id} not found in cache")
                return {
                    "status": "error", 
                    "message": "Project not found in cache - try running analysis first",
                    "project_id": project_id
                }
            
            cached_data = self.project_data_cache[project_id]
            insights = {}
            
            # Calculate project health with error handling
            try:
                insights["project_health"] = self._calculate_project_health(cached_data)
            except Exception as e:
                logger.warning(f"Failed to calculate project health for {project_id}: {str(e)}")
                insights["project_health"] = {"error": "health_calculation_failed"}
            
            # Add cached predictions and optimizations
            insights["predictions"] = cached_data.get("predictions", {})
            insights["optimizations"] = cached_data.get("optimizations", {})
            insights["gamification"] = cached_data.get("gamification", [])
            
            # Generate leaderboard with error handling
            try:
                leaderboard_result = await self.agents["gamification"].safe_process({
                    "type": "leaderboard_request",
                    "project_id": project_id
                })
                
                if leaderboard_result.get("status") == "success":
                    insights["leaderboard"] = leaderboard_result.get("leaderboard", [])
                else:
                    insights["leaderboard"] = []
                    
            except Exception as e:
                logger.warning(f"Failed to generate leaderboard for {project_id}: {str(e)}")
                insights["leaderboard"] = []
            
            # Add metadata
            insights["last_updated"] = cached_data.get("timestamp")
            insights["cache_age_minutes"] = self._calculate_cache_age(cached_data.get("timestamp"))
            insights["errors"] = cached_data.get("errors", [])
            
            logger.debug(f"Successfully retrieved insights for project {project_id}")
            
            return {
                "status": "success",
                "project_id": project_id,
                "insights": insights,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to get project insights for {project_id}: {str(e)}", exc_info=True)
            
            context = ErrorContext(
                project_id=project_id,
                additional_data={'function': 'get_project_insights'}
            )
            
            await self.error_handler.handle_error(
                exception=e,
                context=context,
                severity=ErrorSeverity.MEDIUM,
                category=ErrorCategory.AI_AGENT,
                title="Project insights retrieval failed"
            )
            
            return {
                "status": "error",
                "project_id": project_id,
                "message": f"Failed to get project insights: {str(e)}",
                "timestamp": datetime.utcnow().isoformat()
            }
    
    def _calculate_cache_age(self, timestamp_str: str) -> float:
        """Calculate cache age in minutes"""
        try:
            if not timestamp_str:
                return 0
            timestamp = datetime.fromisoformat(timestamp_str)
            return (datetime.utcnow() - timestamp).total_seconds() / 60
        except:
            return 0
    
    def _calculate_project_health(self, project_data: Dict) -> Dict[str, Any]:
        """Calculate comprehensive project health score with detailed analysis"""
        try:
            processed_data = project_data.get("processed_data", {})
            predictions = project_data.get("predictions", {})
            
            # Initialize health components
            health_components = {
                "completion_health": 0.0,
                "risk_health": 0.0,
                "team_health": 0.0,
                "timeline_health": 0.0,
                "quality_health": 0.0
            }
            
            # 1. Completion health (25% weight)
            completion_rate = processed_data.get("completion_rate", 0)
            if completion_rate >= 0.8:
                health_components["completion_health"] = 1.0
            elif completion_rate >= 0.6:
                health_components["completion_health"] = 0.8
            elif completion_rate >= 0.4:
                health_components["completion_health"] = 0.6
            elif completion_rate >= 0.2:
                health_components["completion_health"] = 0.4
            else:
                health_components["completion_health"] = 0.2
            
            # 2. Risk health (30% weight)
            bottleneck_prob = 0
            if predictions.get("status") == "success":
                prediction_data = predictions.get("predictions", {})
                bottleneck_prob = prediction_data.get("bottleneck_probability", 0)
            
            health_components["risk_health"] = max(0, 1 - bottleneck_prob)
            
            # Adjust for risk factors
            risk_factors = processed_data.get("risk_factors", [])
            risk_penalty = min(len(risk_factors) * 0.1, 0.3)
            health_components["risk_health"] = max(0, health_components["risk_health"] - risk_penalty)
            
            # 3. Team health (20% weight)
            team_members = processed_data.get("team_members", [])
            tasks = processed_data.get("tasks", [])
            
            if len(team_members) == 0:
                health_components["team_health"] = 0.1
            elif len(team_members) == 1 and len(tasks) > 5:
                health_components["team_health"] = 0.4
            else:
                # Calculate task assignment ratio
                assigned_tasks = sum(1 for task in tasks if isinstance(task, dict) and task.get("assigned_to"))
                assignment_ratio = assigned_tasks / max(len(tasks), 1)
                health_components["team_health"] = assignment_ratio
            
            # 4. Timeline health (15% weight)
            current_time = datetime.utcnow()
            overdue_count = 0
            upcoming_deadline_count = 0
            
            for task in tasks:
                if isinstance(task, dict):
                    deadline = task.get("deadline") or task.get("due_date")
                    if deadline:
                        try:
                            deadline_dt = datetime.fromisoformat(deadline) if isinstance(deadline, str) else deadline
                            if deadline_dt < current_time and task.get("status") != "completed":
                                overdue_count += 1
                            elif (deadline_dt - current_time).days <= 3 and task.get("status") != "completed":
                                upcoming_deadline_count += 1
                        except:
                            pass
            
            if overdue_count > 0:
                timeline_penalty = min(overdue_count * 0.2, 0.6)
                health_components["timeline_health"] = max(0, 1 - timeline_penalty)
            elif upcoming_deadline_count > len(tasks) * 0.5:
                health_components["timeline_health"] = 0.6
            else:
                health_components["timeline_health"] = 1.0
            
            # 5. Quality health (10% weight) - based on data completeness
            health_indicators = processed_data.get("health_indicators", {})
            if isinstance(health_indicators, dict) and not health_indicators.get("error"):
                data_quality = health_indicators.get("data_quality_score", 0.5)
                health_components["quality_health"] = data_quality
            else:
                health_components["quality_health"] = 0.5
            
            # Calculate weighted overall score
            weights = {
                "completion_health": 0.25,
                "risk_health": 0.30,
                "team_health": 0.20,
                "timeline_health": 0.15,
                "quality_health": 0.10
            }
            
            overall_score = sum(
                health_components[component] * weights[component]
                for component in health_components
            )
            
            # Determine status
            if overall_score >= 0.85:
                status = "excellent"
                status_color = "green"
            elif overall_score >= 0.70:
                status = "good"
                status_color = "blue"
            elif overall_score >= 0.50:
                status = "at_risk"
                status_color = "orange"
            elif overall_score >= 0.30:
                status = "poor"
                status_color = "red"
            else:
                status = "critical"
                status_color = "darkred"
            
            # Generate health insights
            insights = []
            if completion_rate < 0.5:
                insights.append("Low completion rate requires attention")
            if bottleneck_prob > 0.6:
                insights.append("High bottleneck risk detected")
            if len(team_members) <= 1 and len(tasks) > 5:
                insights.append("Team may be understaffed")
            if overdue_count > 0:
                insights.append(f"{overdue_count} task(s) are overdue")
            if not insights:
                insights.append("Project health metrics are within acceptable ranges")
            
            return {
                "score": round(overall_score, 3),
                "status": status,
                "status_color": status_color,
                "components": {
                    component: round(score, 3) 
                    for component, score in health_components.items()
                },
                "factors": {
                    "completion_rate": completion_rate,
                    "bottleneck_risk": bottleneck_prob,
                    "risk_factors_count": len(risk_factors),
                    "team_size": len(team_members),
                    "total_tasks": len(tasks),
                    "overdue_tasks": overdue_count,
                    "upcoming_deadlines": upcoming_deadline_count
                },
                "insights": insights,
                "calculation_timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error calculating project health: {str(e)}", exc_info=True)
            return {
                "score": 0.5,
                "status": "unknown",
                "status_color": "gray",
                "error": "health_calculation_failed",
                "message": str(e)
            }

# Example usage and testing
async def main():
    """Test the enhanced multi-agent system"""
    try:
        logger.info("Starting multi-agent system test")
        orchestrator = ProjectManagementOrchestrator()
        
        # Sample project data
        sample_project = {
            "project_id": "proj_001",
            "name": "Website Redesign",
            "description": "Complete redesign of company website",
            "status": "active",
            "tasks": [
                {
                    "id": "task_001",
                    "name": "Design Mockups",
                    "title": "Design Mockups",
                    "status": "completed",
                    "priority": "high",
                    "assigned_to": "user1",
                    "deadline": (datetime.utcnow() + timedelta(days=5)).isoformat(),
                    "estimated_hours": 16,
                    "actual_hours": 14
                },
                {
                    "id": "task_002",
                    "name": "Frontend Development",
                    "title": "Frontend Development",
                    "status": "in_progress",
                    "priority": "high",
                    "assigned_to": "user2",
                    "deadline": (datetime.utcnow() + timedelta(days=2)).isoformat(),
                    "estimated_hours": 24,
                    "actual_hours": 12
                },
                {
                    "id": "task_003",
                    "name": "Backend Integration",
                    "title": "Backend Integration",
                    "status": "pending",
                    "priority": "critical",
                    "assigned_to": "user3",
                    "deadline": (datetime.utcnow() + timedelta(days=1)).isoformat(),
                    "estimated_hours": 20
                },
                {
                    "id": "task_004",
                    "name": "Testing & QA",
                    "title": "Testing & QA",
                    "status": "pending",
                    "priority": "medium",
                    "assigned_to": "user1",
                    "deadline": (datetime.utcnow() - timedelta(days=1)).isoformat(),  # Overdue task
                    "estimated_hours": 12
                }
            ],
            "dependencies": {
                "task_002": ["task_001"],
                "task_003": ["task_002"],
                "task_004": ["task_003"]
            },
            "team_members": [
                {"id": "user1", "name": "Alice", "role": "designer"},
                {"id": "user2", "name": "Bob", "role": "frontend_dev"},
                {"id": "user3", "name": "Charlie", "role": "backend_dev"}
            ]
        }
        
        print("\n" + "=" * 80)
        print("Testing Enhanced AI-Powered Project Management Multi-Agent System")
        print("=" * 80)
        
        # Test orchestrator health
        print("\n1. Orchestrator Health Check:")
        health = orchestrator.get_orchestrator_health()
        print(json.dumps(health, indent=2, default=str))
        
        # Process project update
        print("\n2. Processing Project Update:")
        result = await orchestrator.process_project_update(sample_project)
        print(f"Status: {result['status']}")
        print(f"Project ID: {result['project_id']}")
        
        if result.get('errors'):
            print(f"Errors encountered: {len(result['errors'])}")
            for error in result['errors']:
                print(f"  - {error}")
        
        # Show results summary
        if result.get('results'):
            results = result['results']
            print("\nResults Summary:")
            for component, data in results.items():
                if isinstance(data, dict):
                    status = data.get('status', 'unknown')
                    print(f"  {component}: {status}")
        
        # Get project insights
        print("\n3. Retrieving Project Insights:")
        insights = await orchestrator.get_project_insights("proj_001")
        
        if insights['status'] == 'success':
            insight_data = insights['insights']
            
            # Project health
            health = insight_data.get('project_health', {})
            if 'score' in health:
                print(f"Project Health Score: {health['score']:.2f} ({health.get('status', 'unknown')})")
                
                if 'insights' in health:
                    print("Health Insights:")
                    for insight in health['insights']:
                        print(f"  • {insight}")
            
            # Predictions
            predictions = insight_data.get('predictions', {})
            if predictions.get('status') == 'success':
                pred_data = predictions.get('predictions', {})
                bottleneck_prob = pred_data.get('bottleneck_probability', 0)
                print(f"Bottleneck Probability: {bottleneck_prob:.1%}")
                
                high_risk_tasks = pred_data.get('high_risk_tasks', [])
                if high_risk_tasks:
                    print(f"High Risk Tasks ({len(high_risk_tasks)}):")
                    for task in high_risk_tasks[:3]:  # Show top 3
                        print(f"  • {task['task_name']} (Risk: {task['risk_score']:.2f})")
        
        print("\n4. Final Orchestrator Statistics:")
        final_health = orchestrator.get_orchestrator_health()
        stats = final_health['orchestration_stats']
        print(f"Total Requests: {stats['total_requests']}")
        print(f"Successful: {stats['successful_requests']}")
        print(f"Failed: {stats['failed_requests']}")
        print(f"Success Rate: {final_health['success_rate']:.1%}")
        
        print("\n" + "=" * 80)
        print("Multi-Agent System Test Completed Successfully!")
        print("=" * 80)
        
    except Exception as e:
        logger.error(f"Test failed with error: {str(e)}", exc_info=True)
        print(f"\nTest failed: {str(e)}")

if __name__ == "__main__":
    # Configure logging for testing
    logging.basicConfig(level=logging.INFO)
    
    # Run the enhanced test
    asyncio.run(main())