# FastAPI backend for AI-Powered Project Management SaaS
from fastapi import FastAPI, Depends, HTTPException, WebSocket, WebSocketDisconnect, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
import asyncio
import json
import time
from datetime import datetime, timedelta
import uuid
import logging

# Import monitoring and error handling
from monitoring import get_health_monitor, HealthStatus
from error_handling import (
    get_error_handler, ErrorContext, ErrorSeverity, ErrorCategory,
    handle_errors, with_retry, with_circuit_breaker,
    handle_database_error, handle_ai_agent_error, handle_api_error,
    DatabaseConnectionError, AIAgentError, ValidationError
)

from database import get_db, User, Project, Task, ProjectMember, BottleneckPrediction, Achievement, UserAchievement, OptimizationSuggestion, GameEvent, create_tables, initialize_achievements
from saas_agents import ProjectManagementOrchestrator
from pydantic import BaseModel

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Pydantic models for API
class UserCreate(BaseModel):
    username: str
    email: str
    full_name: str
    password: str

class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    full_name: str
    points: int
    level: int
    badges: List[Dict]
    created_at: datetime

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    deadline: Optional[datetime] = None

class ProjectResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    status: str
    completion_rate: float
    health_score: float
    bottleneck_risk: float
    total_points: int
    created_at: datetime

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: str = "medium"
    assigned_to: Optional[str] = None
    estimated_hours: Optional[float] = None
    due_date: Optional[datetime] = None
    dependencies: Optional[List[str]] = []

class TaskResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    status: str
    priority: str
    assigned_to: Optional[str]
    estimated_hours: Optional[float]
    actual_hours: Optional[float]
    due_date: Optional[datetime]
    risk_score: float
    bottleneck_probability: float
    created_at: datetime

class TaskUpdate(BaseModel):
    status: Optional[str] = None
    actual_hours: Optional[float] = None
    description: Optional[str] = None

# Additional Pydantic models for monitoring
class HealthCheckResponse(BaseModel):
    status: str
    message: str
    checks: List[Dict[str, Any]]
    metrics: Dict[str, Any]
    alerts: Dict[str, Any]
    timestamp: str
    uptime_seconds: float

class ErrorResponse(BaseModel):
    error_id: str
    message: str
    details: Optional[Dict[str, Any]] = None
    timestamp: str

# Initialize FastAPI app
app = FastAPI(
    title="AI-Powered Project Management SaaS",
    description="Sophisticated project management with AI predictions and gamification",
    version="1.0.0"
)

# Initialize monitoring and error handling
health_monitor = get_health_monitor()
error_handler = get_error_handler()

# Request tracking middleware
@app.middleware("http")
async def request_tracking_middleware(request: Request, call_next):
    """Middleware for request tracking and error handling"""
    request_id = str(uuid.uuid4())
    start_time = time.time()
    
    # Add request ID to headers
    request.state.request_id = request_id
    
    try:
        response = await call_next(request)
        
        # Calculate response time
        process_time = time.time() - start_time
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Process-Time"] = str(process_time)
        
        # Log successful requests (debug level)
        logger.debug(f"Request {request_id}: {request.method} {request.url} - {response.status_code} ({process_time:.3f}s)")
        
        return response
        
    except Exception as e:
        # Handle unhandled exceptions
        process_time = time.time() - start_time
        
        # Create error context
        context = ErrorContext(
            request_id=request_id,
            endpoint=str(request.url.path),
            method=request.method,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
            additional_data={
                'process_time': process_time,
                'query_params': str(request.query_params)
            }
        )
        
        # Handle the error
        error_details = await error_handler.handle_error(
            exception=e,
            context=context,
            severity=ErrorSeverity.HIGH,
            category=ErrorCategory.API,
            title=f"Unhandled API Error: {request.method} {request.url.path}"
        )
        
        # Return error response
        return JSONResponse(
            status_code=500,
            content={
                "error_id": error_details.error_id,
                "message": "Internal server error occurred",
                "timestamp": datetime.utcnow().isoformat()
            },
            headers={
                "X-Request-ID": request_id,
                "X-Process-Time": str(process_time)
            }
        )

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual frontend domains
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()

# Initialize multi-agent orchestrator
orchestrator = ProjectManagementOrchestrator()

# WebSocket connection manager for real-time updates
class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.project_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, project_id: str = None):
        await websocket.accept()
        self.active_connections.append(websocket)
        if project_id:
            if project_id not in self.project_connections:
                self.project_connections[project_id] = []
            self.project_connections[project_id].append(websocket)

    def disconnect(self, websocket: WebSocket, project_id: str = None):
        self.active_connections.remove(websocket)
        if project_id and project_id in self.project_connections:
            if websocket in self.project_connections[project_id]:
                self.project_connections[project_id].remove(websocket)

    async def send_personal_message(self, message: str, websocket: WebSocket):
        await websocket.send_text(message)

    async def broadcast_to_project(self, message: str, project_id: str):
        if project_id in self.project_connections:
            for connection in self.project_connections[project_id]:
                try:
                    await connection.send_text(message)
                except:
                    # Remove disconnected connections
                    self.project_connections[project_id].remove(connection)

    async def broadcast(self, message: str):
        for connection in self.active_connections:
            try:
                await connection.send_text(message)
            except:
                # Remove disconnected connections
                self.active_connections.remove(connection)

manager = ConnectionManager()

# Startup event
@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    try:
        logger.info("Starting AI-Powered Project Management SaaS API...")
        
        # Initialize database
        create_tables()
        logger.info("Database tables created successfully")
        
        # Initialize achievements in database
        db = next(get_db())
        initialize_achievements(db)
        db.close()
        logger.info("Achievements initialized successfully")
        
        # Start health monitoring
        await health_monitor.start_monitoring()
        logger.info("Health monitoring started")
        
        logger.info("AI-Powered Project Management SaaS API started successfully!")
        
    except Exception as e:
        logger.critical(f"Failed to start application: {str(e)}", exc_info=True)
        raise

# Shutdown event
@app.on_event("shutdown")
async def shutdown_event():
    """Clean shutdown"""
    try:
        logger.info("Shutting down application...")
        
        # Stop health monitoring
        await health_monitor.stop_monitoring()
        logger.info("Health monitoring stopped")
        
        logger.info("Application shutdown complete")
        
    except Exception as e:
        logger.error(f"Error during shutdown: {str(e)}", exc_info=True)

# Authentication helpers (simplified for MVP)
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    # In production, implement proper JWT token validation
    # For MVP, we'll use a simple token approach
    token = credentials.credentials
    if token == "demo_token":
        # Return demo user
        user = db.query(User).filter(User.username == "demo").first()
        if not user:
            # Create demo user
            user = User(
                username="demo",
                email="demo@example.com",
                full_name="Demo User",
                hashed_password="demo_hash",
                points=100,
                level=2
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        return user
    raise HTTPException(status_code=401, detail="Invalid authentication credentials")

# API Routes

@app.get("/")
async def root():
    return {
        "message": "AI-Powered Project Management SaaS API",
        "version": "1.0.0",
        "features": [
            "Multi-agent AI system",
            "Bottleneck prediction",
            "Optimization suggestions",
            "Gamification",
            "Real-time collaboration",
            "Health monitoring",
            "Error handling"
        ]
    }

# Health Check and Monitoring Endpoints

@app.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Basic health check endpoint"""
    try:
        summary = health_monitor.get_health_summary()
        return HealthCheckResponse(**summary)
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}", exc_info=True)
        return HealthCheckResponse(
            status=HealthStatus.CRITICAL.value,
            message=f"Health check system error: {str(e)}",
            checks=[],
            metrics={},
            alerts={},
            timestamp=datetime.utcnow().isoformat(),
            uptime_seconds=0
        )

@app.get("/health/detailed")
async def detailed_health_check():
    """Detailed health check with full system information"""
    try:
        summary = health_monitor.get_health_summary()
        
        # Add additional system information
        summary['system_info'] = {
            'python_version': '3.x',  # You can get actual version
            'environment': 'production',  # Set based on your environment
            'components': {
                'database': 'operational',
                'ai_agents': 'operational',
                'gemini_api': 'operational',
                'monitoring': 'operational'
            }
        }
        
        return summary
        
    except Exception as e:
        context = ErrorContext(
            endpoint='/health/detailed',
            method='GET',
            additional_data={'error_source': 'health_check'}
        )
        
        error_details = await error_handler.handle_error(
            exception=e,
            context=context,
            severity=ErrorSeverity.HIGH,
            category=ErrorCategory.SYSTEM,
            title="Health check system failure"
        )
        
        raise HTTPException(
            status_code=503,
            detail={
                "error_id": error_details.error_id,
                "message": "Health monitoring system is unavailable",
                "timestamp": datetime.utcnow().isoformat()
            }
        )

@app.get("/health/metrics")
async def get_system_metrics():
    """Get current system metrics"""
    try:
        metrics = await health_monitor.metrics_collector.collect_system_metrics()
        metrics_summary = health_monitor.metrics_collector.get_metrics_summary()
        
        return {
            "current_metrics": metrics.to_dict(),
            "summary": metrics_summary,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        context = ErrorContext(
            endpoint='/health/metrics',
            method='GET'
        )
        
        await error_handler.handle_error(
            exception=e,
            context=context,
            severity=ErrorSeverity.MEDIUM,
            category=ErrorCategory.SYSTEM
        )
        
        raise HTTPException(status_code=500, detail="Failed to collect metrics")

@app.get("/health/alerts")
async def get_active_alerts():
    """Get active system alerts"""
    try:
        active_alerts = health_monitor.alert_manager.get_active_alerts()
        alert_stats = health_monitor.alert_manager.get_alert_stats()
        
        return {
            "active_alerts": [alert.to_dict() for alert in active_alerts],
            "statistics": alert_stats,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        context = ErrorContext(
            endpoint='/health/alerts',
            method='GET'
        )
        
        await error_handler.handle_error(
            exception=e,
            context=context,
            severity=ErrorSeverity.MEDIUM,
            category=ErrorCategory.SYSTEM
        )
        
        raise HTTPException(status_code=500, detail="Failed to get alerts")

@app.post("/health/alerts/{alert_id}/resolve")
async def resolve_alert(alert_id: str, current_user: User = Depends(get_current_user)):
    """Resolve a specific alert"""
    try:
        success = await health_monitor.alert_manager.resolve_alert(alert_id)
        
        if success:
            return {"message": f"Alert {alert_id} resolved successfully", "resolved_by": current_user.username}
        else:
            raise HTTPException(status_code=404, detail="Alert not found or already resolved")
            
    except HTTPException:
        raise
    except Exception as e:
        context = ErrorContext(
            user_id=current_user.id,
            endpoint=f'/health/alerts/{alert_id}/resolve',
            method='POST'
        )
        
        await error_handler.handle_error(
            exception=e,
            context=context,
            severity=ErrorSeverity.MEDIUM,
            category=ErrorCategory.SYSTEM
        )
        
        raise HTTPException(status_code=500, detail="Failed to resolve alert")

@app.get("/monitoring/errors")
async def get_error_statistics():
    """Get error statistics and recent errors"""
    try:
        stats = error_handler.get_error_statistics()
        return {
            "statistics": stats,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get error statistics: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail="Failed to get error statistics")

@app.get("/monitoring/status")
async def get_monitoring_status():
    """Get overall monitoring system status"""
    try:
        health_summary = health_monitor.get_health_summary()
        error_stats = error_handler.get_error_statistics()
        
        # Determine overall system status
        overall_status = "healthy"
        if health_summary['status'] == 'critical' or error_stats['critical_errors'] > 5:
            overall_status = "critical"
        elif health_summary['status'] == 'degraded' or error_stats['critical_errors'] > 0:
            overall_status = "degraded"
        
        return {
            "overall_status": overall_status,
            "health": health_summary,
            "errors": error_stats,
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Failed to get monitoring status: {str(e)}", exc_info=True)
        return {
            "overall_status": "unknown",
            "message": "Monitoring system unavailable",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

# User endpoints
@app.post("/users/", response_model=UserResponse)
@handle_errors(severity=ErrorSeverity.MEDIUM, category=ErrorCategory.API)
@with_retry(operation_name='database')
async def create_user(user: UserCreate, db: Session = Depends(get_db)):
    """Create a new user with comprehensive error handling"""
    try:
        # Validate input
        if not user.username or not user.email:
            raise ValidationError("Username and email are required")
        
        # Check if user exists
        existing = db.query(User).filter(
            (User.username == user.username) | (User.email == user.email)
        ).first()
        if existing:
            raise HTTPException(status_code=400, detail="Username or email already exists")
        
        # Create new user
        db_user = User(
            username=user.username,
            email=user.email,
            full_name=user.full_name,
            hashed_password=user.password + "_hashed"  # In production, use proper hashing
        )
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        
        logger.info(f"Created new user: {user.username} ({db_user.id})")
        return db_user
        
    except ValidationError:
        raise
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        context = ErrorContext(
            endpoint='/users/',
            method='POST',
            additional_data={'username': user.username, 'email': user.email}
        )
        await handle_database_error(e, 'create_user', context)
        raise HTTPException(status_code=500, detail="Failed to create user")

@app.get("/users/me", response_model=UserResponse)
@handle_errors(severity=ErrorSeverity.LOW, category=ErrorCategory.API)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    try:
        return current_user
    except Exception as e:
        context = ErrorContext(
            user_id=getattr(current_user, 'id', None),
            endpoint='/users/me',
            method='GET'
        )
        await handle_api_error(e, '/users/me', context)
        raise HTTPException(status_code=500, detail="Failed to get user information")

# Project endpoints
@app.post("/projects/", response_model=ProjectResponse)
@handle_errors(severity=ErrorSeverity.MEDIUM, category=ErrorCategory.API)
@with_retry(operation_name='database')
async def create_project(
    project: ProjectCreate, 
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new project with error handling"""
    try:
        # Validate input
        if not project.name or len(project.name.strip()) == 0:
            raise ValidationError("Project name is required")
        
        # Create project
        db_project = Project(
            name=project.name,
            description=project.description,
            deadline=project.deadline,
            created_by=current_user.id
        )
        db.add(db_project)
        db.commit()
        db.refresh(db_project)
        
        # Add creator as project owner
        member = ProjectMember(
            project_id=db_project.id,
            user_id=current_user.id,
            role="owner"
        )
        db.add(member)
        db.commit()
        
        logger.info(f"Created project {db_project.name} ({db_project.id}) by user {current_user.username}")
        return db_project
        
    except ValidationError:
        raise
    except Exception as e:
        db.rollback()
        context = ErrorContext(
            user_id=current_user.id,
            endpoint='/projects/',
            method='POST',
            additional_data={'project_name': project.name}
        )
        await handle_database_error(e, 'create_project', context)
        raise HTTPException(status_code=500, detail="Failed to create project")

@app.get("/projects/", response_model=List[ProjectResponse])
@handle_errors(severity=ErrorSeverity.LOW, category=ErrorCategory.API)
@with_retry(operation_name='database')
async def get_user_projects(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's projects with error handling"""
    try:
        # Get projects where user is a member
        project_ids = db.query(ProjectMember.project_id).filter(
            ProjectMember.user_id == current_user.id
        ).all()
        
        if not project_ids:
            return []
        
        projects = db.query(Project).filter(
            Project.id.in_([p.project_id for p in project_ids])
        ).all()
        
        logger.debug(f"Retrieved {len(projects)} projects for user {current_user.username}")
        return projects
        
    except Exception as e:
        context = ErrorContext(
            user_id=current_user.id,
            endpoint='/projects/',
            method='GET'
        )
        await handle_database_error(e, 'get_user_projects', context)
        raise HTTPException(status_code=500, detail="Failed to retrieve projects")

@app.get("/projects/{project_id}", response_model=ProjectResponse)
@handle_errors(severity=ErrorSeverity.LOW, category=ErrorCategory.API)
@with_retry(operation_name='database')
async def get_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific project with error handling"""
    try:
        # Validate project_id format
        if not project_id:
            raise ValidationError("Project ID is required")
        
        # Check if user is a member of this project
        member = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id
        ).first()
        
        if not member:
            raise HTTPException(status_code=403, detail="Not authorized to access this project")
        
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        return project
        
    except ValidationError:
        raise
    except HTTPException:
        raise
    except Exception as e:
        context = ErrorContext(
            user_id=current_user.id,
            project_id=project_id,
            endpoint=f'/projects/{project_id}',
            method='GET'
        )
        await handle_database_error(e, 'get_project', context)
        raise HTTPException(status_code=500, detail="Failed to retrieve project")

# Task endpoints
@app.post("/projects/{project_id}/tasks/", response_model=TaskResponse)
@handle_errors(severity=ErrorSeverity.MEDIUM, category=ErrorCategory.API)
@with_retry(operation_name='database')
async def create_task(
    project_id: str,
    task: TaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new task with comprehensive error handling"""
    try:
        # Validate input
        if not task.title or len(task.title.strip()) == 0:
            raise ValidationError("Task title is required")
        
        if task.priority not in ['low', 'medium', 'high', 'critical']:
            raise ValidationError("Invalid priority value")
        
        # Verify project access
        member = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id
        ).first()
        
        if not member:
            raise HTTPException(status_code=403, detail="Not authorized to access this project")
        
        # Create task
        db_task = Task(
            project_id=project_id,
            title=task.title,
            description=task.description,
            priority=task.priority,
            assigned_to=task.assigned_to,
            estimated_hours=task.estimated_hours,
            due_date=task.due_date,
            dependencies=task.dependencies or [],
            created_by=current_user.id
        )
        db.add(db_task)
        db.commit()
        db.refresh(db_task)
        
        logger.info(f"Created task {db_task.title} ({db_task.id}) in project {project_id}")
        
        # Trigger AI analysis with error handling
        try:
            await trigger_project_analysis(project_id, db)
        except Exception as analysis_error:
            # Log but don't fail the task creation
            logger.warning(f"AI analysis failed for project {project_id}: {str(analysis_error)}")
        
        return db_task
        
    except ValidationError:
        raise
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        context = ErrorContext(
            user_id=current_user.id,
            project_id=project_id,
            endpoint=f'/projects/{project_id}/tasks/',
            method='POST',
            additional_data={'task_title': getattr(task, 'title', 'unknown')}
        )
        await handle_database_error(e, 'create_task', context)
        raise HTTPException(status_code=500, detail="Failed to create task")

@app.get("/projects/{project_id}/tasks/", response_model=List[TaskResponse])
async def get_project_tasks(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Verify project access
    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == current_user.id
    ).first()
    
    if not member:
        raise HTTPException(status_code=403, detail="Not authorized to access this project")
    
    tasks = db.query(Task).filter(Task.project_id == project_id).all()
    return tasks

@app.patch("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    task_update: TaskUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Get task
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Verify project access
    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == task.project_id,
        ProjectMember.user_id == current_user.id
    ).first()
    
    if not member:
        raise HTTPException(status_code=403, detail="Not authorized to access this project")
    
    # Update task
    if task_update.status is not None:
        old_status = task.status
        task.status = task_update.status
        
        # Handle completion
        if task_update.status == "completed" and old_status != "completed":
            task.completed_at = datetime.utcnow()
            
            # Award points and trigger gamification
            await handle_task_completion(task, current_user.id, db)
    
    if task_update.actual_hours is not None:
        task.actual_hours = task_update.actual_hours
    
    if task_update.description is not None:
        task.description = task_update.description
    
    task.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(task)
    
    # Trigger AI analysis
    await trigger_project_analysis(task.project_id, db)
    
    return task

# AI Analysis endpoints
@app.post("/projects/{project_id}/analyze")
@handle_errors(severity=ErrorSeverity.HIGH, category=ErrorCategory.AI_AGENT)
@with_retry(operation_name='ai_agent')
@with_circuit_breaker('gemini_api')
async def analyze_project(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Trigger comprehensive AI analysis with enhanced error handling"""
    try:
        # Verify project access
        member = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id
        ).first()
        
        if not member:
            raise HTTPException(status_code=403, detail="Not authorized to access this project")
        
        # Get project data
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise HTTPException(status_code=404, detail="Project not found")
        
        # Prepare data for AI analysis
        project_data = await prepare_project_data_for_analysis(project_id, db)
        
        logger.info(f"Starting AI analysis for project {project_id} requested by {current_user.username}")
        
        # Run AI analysis
        analysis_result = await orchestrator.process_project_update(project_data)
        
        # Validate analysis result
        if not analysis_result or analysis_result.get('status') != 'success':
            raise AIAgentError("AI analysis returned invalid result", "orchestrator")
        
        # Store results in database
        await store_analysis_results(project_id, analysis_result, db)
        
        # Broadcast updates to connected clients
        try:
            await manager.broadcast_to_project(
                json.dumps({
                    "type": "analysis_complete",
                    "project_id": project_id,
                    "results": analysis_result
                }),
                project_id
            )
        except Exception as broadcast_error:
            # Log but don't fail the analysis
            logger.warning(f"Failed to broadcast analysis results: {str(broadcast_error)}")
        
        logger.info(f"AI analysis completed successfully for project {project_id}")
        return analysis_result
        
    except HTTPException:
        raise
    except AIAgentError:
        raise
    except Exception as e:
        context = ErrorContext(
            user_id=current_user.id,
            project_id=project_id,
            endpoint=f'/projects/{project_id}/analyze',
            method='POST'
        )
        await handle_ai_agent_error(e, 'project_analysis', context)
        raise HTTPException(status_code=500, detail="AI analysis failed")

@app.get("/projects/{project_id}/insights")
@handle_errors(severity=ErrorSeverity.MEDIUM, category=ErrorCategory.AI_AGENT)
@with_retry(operation_name='ai_agent')
@with_circuit_breaker('gemini_api')
async def get_project_insights(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get comprehensive project insights with error handling"""
    try:
        # Verify project access
        member = db.query(ProjectMember).filter(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == current_user.id
        ).first()
        
        if not member:
            raise HTTPException(status_code=403, detail="Not authorized to access this project")
        
        # Get insights from orchestrator
        insights = await orchestrator.get_project_insights(project_id)
        
        # Validate insights result
        if not insights or insights.get('status') == 'error':
            logger.warning(f"AI insights returned error for project {project_id}")
            insights = {
                'status': 'partial',
                'message': 'AI insights temporarily unavailable',
                'insights': {}
            }
        
        # Add database-stored information
        try:
            predictions = db.query(BottleneckPrediction).filter(
                BottleneckPrediction.project_id == project_id,
                BottleneckPrediction.is_resolved == False
            ).all()
            
            suggestions = db.query(OptimizationSuggestion).filter(
                OptimizationSuggestion.project_id == project_id,
                OptimizationSuggestion.is_implemented == False
            ).all()
            
            insights["database_predictions"] = [
                {
                    "id": p.id,
                    "task_id": p.task_id,
                    "probability": p.probability,
                    "risk_factors": p.risk_factors,
                    "recommendations": p.recommendations
                } for p in predictions
            ]
            
            insights["optimization_suggestions"] = [
                {
                    "id": s.id,
                    "type": s.type,
                    "title": s.title,
                    "description": s.description,
                    "impact_score": s.impact_score,
                    "effort_required": s.effort_required
                } for s in suggestions
            ]
            
        except Exception as db_error:
            logger.warning(f"Failed to get database insights for project {project_id}: {str(db_error)}")
            insights["database_predictions"] = []
            insights["optimization_suggestions"] = []
        
        return insights
        
    except HTTPException:
        raise
    except Exception as e:
        context = ErrorContext(
            user_id=current_user.id,
            project_id=project_id,
            endpoint=f'/projects/{project_id}/insights',
            method='GET'
        )
        await handle_ai_agent_error(e, 'get_project_insights', context)
        raise HTTPException(status_code=500, detail="Failed to get project insights")

# Gamification endpoints
@app.get("/users/{user_id}/achievements")
async def get_user_achievements(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get user's achievements"""
    if user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Can only view your own achievements")
    
    achievements = db.query(UserAchievement).filter(
        UserAchievement.user_id == user_id
    ).join(Achievement).all()
    
    return [
        {
            "id": ua.id,
            "achievement": {
                "name": ua.achievement.name,
                "description": ua.achievement.description,
                "icon": ua.achievement.icon,
                "points_reward": ua.achievement.points_reward,
                "rarity": ua.achievement.rarity
            },
            "unlocked_at": ua.unlocked_at,
            "project_id": ua.project_id
        } for ua in achievements
    ]

@app.get("/projects/{project_id}/leaderboard")
async def get_project_leaderboard(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get project leaderboard"""
    # Verify project access
    member = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id,
        ProjectMember.user_id == current_user.id
    ).first()
    
    if not member:
        raise HTTPException(status_code=403, detail="Not authorized to access this project")
    
    # Get leaderboard data
    leaderboard = db.query(ProjectMember).filter(
        ProjectMember.project_id == project_id
    ).join(User).order_by(ProjectMember.points_earned.desc()).all()
    
    return [
        {
            "rank": idx + 1,
            "user_id": member.user_id,
            "username": member.user.username,
            "full_name": member.user.full_name,
            "points_earned": member.points_earned,
            "total_points": member.user.points,
            "level": member.user.level
        } for idx, member in enumerate(leaderboard)
    ]

# WebSocket endpoint for real-time updates
@app.websocket("/ws/{project_id}")
async def websocket_endpoint(websocket: WebSocket, project_id: str):
    await manager.connect(websocket, project_id)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle incoming WebSocket messages if needed
            message_data = json.loads(data)
            
            # Echo back for demonstration
            await manager.send_personal_message(f"Message received: {data}", websocket)
    except WebSocketDisconnect:
        manager.disconnect(websocket, project_id)

# Helper functions
@with_retry(operation_name='ai_agent')
@with_circuit_breaker('gemini_api')
async def trigger_project_analysis(project_id: str, db: Session):
    """Trigger AI analysis for project updates with comprehensive error handling"""
    try:
        logger.info(f"Triggering AI analysis for project {project_id}")
        
        project_data = await prepare_project_data_for_analysis(project_id, db)
        analysis_result = await orchestrator.process_project_update(project_data)
        
        if analysis_result.get('status') == 'success':
            await store_analysis_results(project_id, analysis_result, db)
            
            # Broadcast to connected clients
            try:
                await manager.broadcast_to_project(
                    json.dumps({
                        "type": "project_update",
                        "project_id": project_id,
                        "analysis": analysis_result
                    }),
                    project_id
                )
            except Exception as broadcast_error:
                logger.warning(f"Failed to broadcast project update: {str(broadcast_error)}")
        else:
            logger.warning(f"AI analysis returned non-success status for project {project_id}: {analysis_result}")
            
    except Exception as e:
        context = ErrorContext(
            project_id=project_id,
            additional_data={'function': 'trigger_project_analysis'}
        )
        await handle_ai_agent_error(e, 'trigger_project_analysis', context)
        logger.error(f"Error in project analysis for {project_id}: {str(e)}", exc_info=True)
        raise  # Re-raise to let caller handle

@with_retry(operation_name='database')
async def prepare_project_data_for_analysis(project_id: str, db: Session) -> Dict[str, Any]:
    """Prepare project data for AI analysis with error handling"""
    try:
        project = db.query(Project).filter(Project.id == project_id).first()
        if not project:
            raise ValueError(f"Project {project_id} not found")
        
        tasks = db.query(Task).filter(Task.project_id == project_id).all()
        members = db.query(ProjectMember).filter(ProjectMember.project_id == project_id).join(User).all()
        
        # Convert to format expected by AI agents
        project_data = {
            "project_id": project_id,
            "name": project.name,
            "description": project.description,
            "status": project.status,
            "created_at": project.created_at.isoformat() if project.created_at else None,
            "deadline": project.deadline.isoformat() if project.deadline else None,
            "tasks": [
                {
                    "id": task.id,
                    "name": task.title,
                    "status": task.status,
                    "priority": task.priority,
                    "assigned_to": [task.assigned_to] if task.assigned_to else [],
                    "deadline": task.due_date.isoformat() if task.due_date else None,
                    "estimated_hours": task.estimated_hours,
                    "actual_hours": task.actual_hours,
                    "created_at": task.created_at.isoformat() if task.created_at else None
                } for task in tasks
            ],
            "dependencies": {
                task.id: task.dependencies for task in tasks if task.dependencies
            },
            "team_members": [
                {
                    "id": member.user_id,
                    "name": member.user.full_name,
                    "role": member.role,
                    "points_earned": member.points_earned
                } for member in members
            ],
            "completion_rate": project.completion_rate,
            "health_score": project.health_score,
            "bottleneck_risk": project.bottleneck_risk
        }
        
        logger.debug(f"Prepared analysis data for project {project_id}: {len(tasks)} tasks, {len(members)} members")
        return project_data
        
    except Exception as e:
        context = ErrorContext(
            project_id=project_id,
            additional_data={'function': 'prepare_project_data_for_analysis'}
        )
        await handle_database_error(e, 'prepare_project_data', context)
        raise

@with_retry(operation_name='database')
async def store_analysis_results(project_id: str, analysis_result: Dict[str, Any], db: Session):
    """Store AI analysis results in database with error handling"""
    try:
        if analysis_result.get("status") == "success":
            results = analysis_result.get("results", {})
            
            # Store bottleneck predictions
            bottleneck_data = results.get("bottleneck_predictions", {})
            if bottleneck_data.get("status") == "success":
                predictions = bottleneck_data.get("predictions", {})
                
                # Update project risk score
                project = db.query(Project).filter(Project.id == project_id).first()
                if project:
                    project.bottleneck_risk = min(max(predictions.get("bottleneck_probability", 0), 0), 1)
                    
                    # Calculate completion rate
                    tasks = db.query(Task).filter(Task.project_id == project_id).all()
                    if tasks:
                        completed = sum(1 for task in tasks if task.status == "completed")
                        project.completion_rate = completed / len(tasks)
                    else:
                        project.completion_rate = 0.0
                    
                    # Update health score (improved calculation)
                    base_health = 1.0
                    bottleneck_penalty = project.bottleneck_risk * 0.4
                    completion_bonus = project.completion_rate * 0.3
                    project.health_score = max(0, min(1, base_health - bottleneck_penalty + completion_bonus))
                    
                    project.updated_at = datetime.utcnow()
                    
                    # Store specific task predictions if available
                    high_risk_tasks = predictions.get("high_risk_tasks", [])
                    for risk_task in high_risk_tasks:
                        task_id = risk_task.get("task_id")
                        if task_id:
                            # Update task risk score
                            task = db.query(Task).filter(Task.id == task_id).first()
                            if task:
                                task.risk_score = min(max(risk_task.get("risk_score", 0), 0), 1)
                                task.bottleneck_probability = min(max(risk_task.get("risk_score", 0), 0), 1)
                    
                    db.commit()
                    logger.info(f"Stored analysis results for project {project_id} - Health: {project.health_score:.2f}, Risk: {project.bottleneck_risk:.2f}")
                else:
                    logger.warning(f"Project {project_id} not found when storing analysis results")
            
            # Store optimization suggestions if available
            optimization_data = results.get("optimizations", {})
            if optimization_data.get("status") == "success":
                suggestions = optimization_data.get("suggestions", {})
                ai_suggestions_text = suggestions.get("ai_suggestions", "")
                
                if ai_suggestions_text and len(ai_suggestions_text) > 10:  # Valid suggestion
                    # Create optimization suggestion record
                    suggestion = OptimizationSuggestion(
                        project_id=project_id,
                        type="ai_generated",
                        title="AI-Generated Optimization",
                        description=ai_suggestions_text[:500],  # Limit length
                        impact_score=suggestions.get("impact_score", 0.5),
                        effort_required="medium",
                        generated_by="orchestrator"
                    )
                    db.add(suggestion)
                    db.commit()
        else:
            logger.warning(f"Analysis result status not successful for project {project_id}: {analysis_result.get('status')}")
            
    except Exception as e:
        db.rollback()
        context = ErrorContext(
            project_id=project_id,
            additional_data={
                'function': 'store_analysis_results',
                'analysis_status': analysis_result.get('status') if analysis_result else 'unknown'
            }
        )
        await handle_database_error(e, 'store_analysis_results', context)
        raise

async def handle_task_completion(task: Task, user_id: str, db: Session):
    """Handle task completion - award points and check achievements"""
    points_earned = 10  # Base points for task completion
    
    # Bonus points for early completion
    if task.due_date and task.completed_at and task.completed_at < task.due_date:
        points_earned += 5
    
    # Update user points
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.points += points_earned
        
        # Update project member points
        member = db.query(ProjectMember).filter(
            ProjectMember.project_id == task.project_id,
            ProjectMember.user_id == user_id
        ).first()
        if member:
            member.points_earned += points_earned
        
        # Record game event
        event = GameEvent(
            user_id=user_id,
            project_id=task.project_id,
            event_type="task_completed",
            points_earned=points_earned,
            description=f"Completed task: {task.title}"
        )
        db.add(event)
        
        # Check for achievements
        await check_and_award_achievements(user_id, task.project_id, "task_completed", db)
        
        db.commit()

async def check_and_award_achievements(user_id: str, project_id: str, event_type: str, db: Session):
    """Check and award achievements based on user actions"""
    # Get user's current stats
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return
    
    # Count completed tasks
    completed_tasks = db.query(Task).filter(
        Task.assigned_to == user_id,
        Task.status == "completed"
    ).count()
    
    # Check achievements
    achievements_to_award = []
    
    if completed_tasks == 1:
        achievements_to_award.append("First Steps")
    elif completed_tasks == 10:
        achievements_to_award.append("Task Master")
    
    # Award achievements
    for achievement_name in achievements_to_award:
        achievement = db.query(Achievement).filter(Achievement.name == achievement_name).first()
        if achievement:
            # Check if user already has this achievement
            existing = db.query(UserAchievement).filter(
                UserAchievement.user_id == user_id,
                UserAchievement.achievement_id == achievement.id
            ).first()
            
            if not existing:
                user_achievement = UserAchievement(
                    user_id=user_id,
                    achievement_id=achievement.id,
                    project_id=project_id
                )
                db.add(user_achievement)
                
                # Award points
                user.points += achievement.points_reward
                
                # Record game event
                event = GameEvent(
                    user_id=user_id,
                    project_id=project_id,
                    event_type="achievement_unlocked",
                    points_earned=achievement.points_reward,
                    description=f"Unlocked achievement: {achievement.name}"
                )
                db.add(event)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)