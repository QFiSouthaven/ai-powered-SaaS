# Database models and configuration for AI-Powered Project Management SaaS
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, JSON, ForeignKey, Boolean, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
from datetime import datetime
import uuid

DATABASE_URL = "postgresql://user:password@localhost/projectmanagement"
# For development, use SQLite
DATABASE_URL = "sqlite:///./projectmanagement.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    points = Column(Integer, default=0)
    level = Column(Integer, default=1)
    badges = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    projects = relationship("ProjectMember", back_populates="user")
    tasks = relationship("Task", back_populates="assignee")
    achievements = relationship("UserAchievement", back_populates="user")

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    description = Column(Text)
    status = Column(String, default="active")  # active, completed, paused, cancelled
    start_date = Column(DateTime, default=datetime.utcnow)
    end_date = Column(DateTime)
    deadline = Column(DateTime)
    created_by = Column(String, ForeignKey("users.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Project health metrics
    completion_rate = Column(Float, default=0.0)
    health_score = Column(Float, default=1.0)
    bottleneck_risk = Column(Float, default=0.0)
    
    # Gamification
    total_points = Column(Integer, default=0)
    
    # Relationships
    members = relationship("ProjectMember", back_populates="project")
    tasks = relationship("Task", back_populates="project")
    predictions = relationship("BottleneckPrediction", back_populates="project")

class ProjectMember(Base):
    __tablename__ = "project_members"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"))
    user_id = Column(String, ForeignKey("users.id"))
    role = Column(String, default="member")  # owner, admin, member
    joined_at = Column(DateTime, default=datetime.utcnow)
    points_earned = Column(Integer, default=0)
    
    # Relationships
    project = relationship("Project", back_populates="members")
    user = relationship("User", back_populates="projects")

class Task(Base):
    __tablename__ = "tasks"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"))
    title = Column(String, nullable=False)
    description = Column(Text)
    status = Column(String, default="pending")  # pending, in_progress, completed, blocked
    priority = Column(String, default="medium")  # low, medium, high, critical
    assigned_to = Column(String, ForeignKey("users.id"))
    created_by = Column(String, ForeignKey("users.id"))
    
    # Time tracking
    estimated_hours = Column(Float)
    actual_hours = Column(Float)
    start_date = Column(DateTime)
    due_date = Column(DateTime)
    completed_at = Column(DateTime)
    
    # Dependencies and relationships
    dependencies = Column(JSON, default=list)  # List of task IDs this task depends on
    blocks = Column(JSON, default=list)  # List of task IDs this task blocks
    
    # AI predictions and scores
    risk_score = Column(Float, default=0.0)
    bottleneck_probability = Column(Float, default=0.0)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project = relationship("Project", back_populates="tasks")
    assignee = relationship("User", back_populates="tasks", foreign_keys=[assigned_to])

class BottleneckPrediction(Base):
    __tablename__ = "bottleneck_predictions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"))
    task_id = Column(String, ForeignKey("tasks.id"))
    
    # Prediction data
    probability = Column(Float, nullable=False)
    risk_factors = Column(JSON, default=list)
    predicted_delay_days = Column(Float)
    confidence_score = Column(Float)
    
    # AI insights
    ai_analysis = Column(Text)
    recommendations = Column(JSON, default=list)
    
    # Metadata
    model_version = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_resolved = Column(Boolean, default=False)
    
    # Relationships
    project = relationship("Project", back_populates="predictions")

class Achievement(Base):
    __tablename__ = "achievements"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, unique=True, nullable=False)
    description = Column(Text)
    icon = Column(String)
    points_reward = Column(Integer, default=0)
    requirements = Column(JSON)  # Conditions to unlock achievement
    category = Column(String)  # task_completion, collaboration, speed, etc.
    rarity = Column(String, default="common")  # common, rare, epic, legendary
    created_at = Column(DateTime, default=datetime.utcnow)

class UserAchievement(Base):
    __tablename__ = "user_achievements"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"))
    achievement_id = Column(String, ForeignKey("achievements.id"))
    project_id = Column(String, ForeignKey("projects.id"), nullable=True)
    unlocked_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement")

class OptimizationSuggestion(Base):
    __tablename__ = "optimization_suggestions"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(String, ForeignKey("projects.id"))
    task_id = Column(String, ForeignKey("tasks.id"), nullable=True)
    
    # Suggestion details
    type = Column(String)  # task_reorder, resource_reallocation, timeline_adjustment, etc.
    title = Column(String, nullable=False)
    description = Column(Text)
    impact_score = Column(Float)
    effort_required = Column(String)  # low, medium, high
    
    # Implementation
    is_implemented = Column(Boolean, default=False)
    implemented_at = Column(DateTime)
    result_impact = Column(Float)  # Actual impact after implementation
    
    # Metadata
    generated_by = Column(String)  # Which agent generated this
    created_at = Column(DateTime, default=datetime.utcnow)

class GameEvent(Base):
    __tablename__ = "game_events"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(String, ForeignKey("users.id"))
    project_id = Column(String, ForeignKey("projects.id"))
    event_type = Column(String)  # task_completed, early_completion, bottleneck_avoided, etc.
    points_earned = Column(Integer, default=0)
    badge_earned = Column(String)
    description = Column(String)
    timestamp = Column(DateTime, default=datetime.utcnow)

# Create all tables
def create_tables():
    Base.metadata.create_all(bind=engine)

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Initialize default achievements
def initialize_achievements(db):
    """Initialize default achievements if they don't exist"""
    default_achievements = [
        {
            "name": "First Steps",
            "description": "Complete your first task",
            "icon": "🎯",
            "points_reward": 10,
            "requirements": {"tasks_completed": 1},
            "category": "task_completion",
            "rarity": "common"
        },
        {
            "name": "Speed Demon",
            "description": "Complete a task ahead of schedule",
            "icon": "⚡",
            "points_reward": 20,
            "requirements": {"early_completions": 1},
            "category": "speed",
            "rarity": "common"
        },
        {
            "name": "Task Master",
            "description": "Complete 10 tasks",
            "icon": "🏆",
            "points_reward": 50,
            "requirements": {"tasks_completed": 10},
            "category": "task_completion",
            "rarity": "rare"
        },
        {
            "name": "Crisis Averted",
            "description": "Successfully avoid a predicted bottleneck",
            "icon": "🛡️",
            "points_reward": 25,
            "requirements": {"bottlenecks_avoided": 1},
            "category": "risk_management",
            "rarity": "rare"
        },
        {
            "name": "Team Player",
            "description": "Help complete 5 collaborative tasks",
            "icon": "🤝",
            "points_reward": 30,
            "requirements": {"collaborative_tasks": 5},
            "category": "collaboration",
            "rarity": "rare"
        },
        {
            "name": "Project Hero",
            "description": "Lead a project to 100% completion",
            "icon": "🌟",
            "points_reward": 100,
            "requirements": {"projects_completed": 1, "role": "owner"},
            "category": "leadership",
            "rarity": "epic"
        },
        {
            "name": "Legendary Manager",
            "description": "Complete 5 projects with perfect health scores",
            "icon": "👑",
            "points_reward": 500,
            "requirements": {"perfect_projects": 5},
            "category": "management",
            "rarity": "legendary"
        }
    ]
    
    for achievement_data in default_achievements:
        existing = db.query(Achievement).filter(Achievement.name == achievement_data["name"]).first()
        if not existing:
            achievement = Achievement(**achievement_data)
            db.add(achievement)
    
    db.commit()

if __name__ == "__main__":
    create_tables()
    print("Database tables created successfully!")