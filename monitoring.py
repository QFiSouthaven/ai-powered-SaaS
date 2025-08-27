# Advanced Monitoring and Health Check System for AI-Powered Project Management SaaS
import asyncio
import json
import time
import logging
import traceback
import psutil
import aiofiles
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from pathlib import Path
import statistics
from collections import deque, defaultdict

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HealthStatus(Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    CRITICAL = "critical"
    UNKNOWN = "unknown"

class AlertSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"
    EMERGENCY = "emergency"

@dataclass
class HealthCheck:
    """Represents a single health check result"""
    name: str
    status: HealthStatus
    message: str
    timestamp: datetime
    response_time_ms: float
    metadata: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        result = asdict(self)
        result['timestamp'] = self.timestamp.isoformat()
        result['status'] = self.status.value
        return result

@dataclass
class SystemMetrics:
    """System performance metrics"""
    cpu_percent: float
    memory_percent: float
    memory_available_gb: float
    disk_usage_percent: float
    disk_free_gb: float
    network_io_mb: Dict[str, float]
    process_count: int
    uptime_seconds: float
    timestamp: datetime
    
    def to_dict(self) -> Dict[str, Any]:
        result = asdict(self)
        result['timestamp'] = self.timestamp.isoformat()
        return result

@dataclass
class Alert:
    """Represents a system alert"""
    id: str
    severity: AlertSeverity
    title: str
    description: str
    source: str
    timestamp: datetime
    resolved: bool = False
    resolved_at: Optional[datetime] = None
    metadata: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        result = asdict(self)
        result['timestamp'] = self.timestamp.isoformat()
        result['severity'] = self.severity.value
        if self.resolved_at:
            result['resolved_at'] = self.resolved_at.isoformat()
        return result

class HealthCheckRegistry:
    """Registry for health check functions"""
    
    def __init__(self):
        self.checks: Dict[str, Callable] = {}
        self.check_intervals: Dict[str, int] = {}  # in seconds
        self.check_timeouts: Dict[str, float] = {}  # in seconds
    
    def register(self, name: str, check_func: Callable, interval: int = 30, timeout: float = 10.0):
        """Register a health check function"""
        self.checks[name] = check_func
        self.check_intervals[name] = interval
        self.check_timeouts[name] = timeout
        logger.info(f"Registered health check: {name} (interval: {interval}s, timeout: {timeout}s)")
    
    async def run_check(self, name: str) -> HealthCheck:
        """Run a single health check with timeout and error handling"""
        if name not in self.checks:
            return HealthCheck(
                name=name,
                status=HealthStatus.UNKNOWN,
                message=f"Health check '{name}' not found",
                timestamp=datetime.utcnow(),
                response_time_ms=0
            )
        
        start_time = time.time()
        try:
            # Run check with timeout
            timeout = self.check_timeouts.get(name, 10.0)
            result = await asyncio.wait_for(
                self.checks[name](),
                timeout=timeout
            )
            
            response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
            
            if isinstance(result, HealthCheck):
                result.response_time_ms = response_time
                result.timestamp = datetime.utcnow()
                return result
            elif isinstance(result, dict):
                return HealthCheck(
                    name=name,
                    status=HealthStatus.HEALTHY,
                    message=result.get('message', 'Check passed'),
                    timestamp=datetime.utcnow(),
                    response_time_ms=response_time,
                    metadata=result.get('metadata')
                )
            else:
                return HealthCheck(
                    name=name,
                    status=HealthStatus.HEALTHY,
                    message=str(result) if result else "Check passed",
                    timestamp=datetime.utcnow(),
                    response_time_ms=response_time
                )
                
        except asyncio.TimeoutError:
            response_time = (time.time() - start_time) * 1000
            logger.warning(f"Health check '{name}' timed out after {timeout}s")
            return HealthCheck(
                name=name,
                status=HealthStatus.CRITICAL,
                message=f"Check timed out after {timeout} seconds",
                timestamp=datetime.utcnow(),
                response_time_ms=response_time
            )
        except Exception as e:
            response_time = (time.time() - start_time) * 1000
            logger.error(f"Health check '{name}' failed: {str(e)}", exc_info=True)
            return HealthCheck(
                name=name,
                status=HealthStatus.CRITICAL,
                message=f"Check failed: {str(e)}",
                timestamp=datetime.utcnow(),
                response_time_ms=response_time,
                metadata={'error_type': type(e).__name__, 'traceback': traceback.format_exc()}
            )

class MetricsCollector:
    """Collects system and application metrics"""
    
    def __init__(self, history_size: int = 1000):
        self.history_size = history_size
        self.metrics_history: deque = deque(maxlen=history_size)
        self.start_time = time.time()
    
    async def collect_system_metrics(self) -> SystemMetrics:
        """Collect current system metrics"""
        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Memory usage
            memory = psutil.virtual_memory()
            memory_percent = memory.percent
            memory_available_gb = memory.available / (1024**3)
            
            # Disk usage
            disk = psutil.disk_usage('/')
            disk_usage_percent = disk.percent
            disk_free_gb = disk.free / (1024**3)
            
            # Network I/O
            network = psutil.net_io_counters()
            network_io_mb = {
                'bytes_sent': network.bytes_sent / (1024**2),
                'bytes_recv': network.bytes_recv / (1024**2)
            }
            
            # Process count
            process_count = len(psutil.pids())
            
            # Uptime
            uptime_seconds = time.time() - self.start_time
            
            metrics = SystemMetrics(
                cpu_percent=cpu_percent,
                memory_percent=memory_percent,
                memory_available_gb=memory_available_gb,
                disk_usage_percent=disk_usage_percent,
                disk_free_gb=disk_free_gb,
                network_io_mb=network_io_mb,
                process_count=process_count,
                uptime_seconds=uptime_seconds,
                timestamp=datetime.utcnow()
            )
            
            # Store in history
            self.metrics_history.append(metrics)
            
            return metrics
            
        except Exception as e:
            logger.error(f"Failed to collect system metrics: {str(e)}", exc_info=True)
            raise

    def get_metrics_summary(self, minutes: int = 15) -> Dict[str, Any]:
        """Get metrics summary for the last N minutes"""
        if not self.metrics_history:
            return {}
        
        cutoff_time = datetime.utcnow() - timedelta(minutes=minutes)
        recent_metrics = [
            m for m in self.metrics_history 
            if m.timestamp >= cutoff_time
        ]
        
        if not recent_metrics:
            return {}
        
        # Calculate statistics
        cpu_values = [m.cpu_percent for m in recent_metrics]
        memory_values = [m.memory_percent for m in recent_metrics]
        disk_values = [m.disk_usage_percent for m in recent_metrics]
        
        return {
            'time_range_minutes': minutes,
            'sample_count': len(recent_metrics),
            'cpu': {
                'current': recent_metrics[-1].cpu_percent,
                'average': statistics.mean(cpu_values),
                'max': max(cpu_values),
                'min': min(cpu_values)
            },
            'memory': {
                'current': recent_metrics[-1].memory_percent,
                'average': statistics.mean(memory_values),
                'max': max(memory_values),
                'min': min(memory_values),
                'available_gb': recent_metrics[-1].memory_available_gb
            },
            'disk': {
                'current': recent_metrics[-1].disk_usage_percent,
                'average': statistics.mean(disk_values),
                'max': max(disk_values),
                'min': min(disk_values),
                'free_gb': recent_metrics[-1].disk_free_gb
            },
            'uptime_hours': recent_metrics[-1].uptime_seconds / 3600
        }

class AlertManager:
    """Manages system alerts and notifications"""
    
    def __init__(self, max_alerts: int = 1000):
        self.max_alerts = max_alerts
        self.alerts: List[Alert] = []
        self.alert_handlers: List[Callable] = []
        self.alert_counts: Dict[str, int] = defaultdict(int)
    
    def add_alert_handler(self, handler: Callable):
        """Add an alert handler function"""
        self.alert_handlers.append(handler)
    
    async def create_alert(self, severity: AlertSeverity, title: str, description: str, 
                          source: str, metadata: Dict[str, Any] = None) -> str:
        """Create a new alert"""
        alert_id = f"{source}_{int(time.time() * 1000)}"
        
        alert = Alert(
            id=alert_id,
            severity=severity,
            title=title,
            description=description,
            source=source,
            timestamp=datetime.utcnow(),
            metadata=metadata or {}
        )
        
        # Add to alerts list
        self.alerts.append(alert)
        
        # Maintain max alerts limit
        if len(self.alerts) > self.max_alerts:
            self.alerts = self.alerts[-self.max_alerts:]
        
        # Update counts
        self.alert_counts[severity.value] += 1
        
        # Notify handlers
        for handler in self.alert_handlers:
            try:
                await handler(alert)
            except Exception as e:
                logger.error(f"Alert handler failed: {str(e)}", exc_info=True)
        
        logger.info(f"Created alert: {alert_id} - {title} ({severity.value})")
        return alert_id
    
    async def resolve_alert(self, alert_id: str) -> bool:
        """Resolve an alert"""
        for alert in self.alerts:
            if alert.id == alert_id and not alert.resolved:
                alert.resolved = True
                alert.resolved_at = datetime.utcnow()
                logger.info(f"Resolved alert: {alert_id}")
                return True
        return False
    
    def get_active_alerts(self, severity: Optional[AlertSeverity] = None) -> List[Alert]:
        """Get active (unresolved) alerts"""
        active = [a for a in self.alerts if not a.resolved]
        if severity:
            active = [a for a in active if a.severity == severity]
        return sorted(active, key=lambda x: x.timestamp, reverse=True)
    
    def get_alert_stats(self) -> Dict[str, Any]:
        """Get alert statistics"""
        active_alerts = self.get_active_alerts()
        
        return {
            'total_alerts': len(self.alerts),
            'active_alerts': len(active_alerts),
            'resolved_alerts': len(self.alerts) - len(active_alerts),
            'alerts_by_severity': dict(self.alert_counts),
            'critical_alerts': len([a for a in active_alerts if a.severity == AlertSeverity.CRITICAL]),
            'warning_alerts': len([a for a in active_alerts if a.severity == AlertSeverity.WARNING])
        }

class HealthMonitor:
    """Main health monitoring system"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.registry = HealthCheckRegistry()
        self.metrics_collector = MetricsCollector()
        self.alert_manager = AlertManager()
        
        # Health check results storage
        self.latest_results: Dict[str, HealthCheck] = {}
        self.results_history: Dict[str, deque] = defaultdict(lambda: deque(maxlen=100))
        
        # Monitoring state
        self.running = False
        self.tasks: List[asyncio.Task] = []
        
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Setup default alert handler
        self.alert_manager.add_alert_handler(self._default_alert_handler)
    
    def _load_config(self, config_path: Optional[str]) -> Dict[str, Any]:
        """Load monitoring configuration"""
        default_config = {
            'health_check_interval': 30,
            'metrics_collection_interval': 60,
            'alert_thresholds': {
                'cpu_percent': 85.0,
                'memory_percent': 90.0,
                'disk_usage_percent': 95.0,
                'response_time_ms': 5000,
                'error_rate_percent': 10.0
            },
            'log_file_path': './monitoring.log',
            'enable_file_logging': True
        }
        
        if config_path and Path(config_path).exists():
            try:
                with open(config_path, 'r') as f:
                    user_config = json.load(f)
                    default_config.update(user_config)
            except Exception as e:
                logger.warning(f"Failed to load config from {config_path}: {str(e)}")
        
        return default_config
    
    async def _default_alert_handler(self, alert: Alert):
        """Default alert handler - logs alerts"""
        logger.warning(f"ALERT [{alert.severity.value.upper()}] {alert.title}: {alert.description}")
        
        # Write to file if enabled
        if self.config.get('enable_file_logging', True):
            log_file = self.config.get('log_file_path', './monitoring.log')
            try:
                async with aiofiles.open(log_file, 'a') as f:
                    await f.write(f"{datetime.utcnow().isoformat()} - ALERT [{alert.severity.value.upper()}] {alert.title}: {alert.description}\n")
            except Exception as e:
                logger.error(f"Failed to write alert to log file: {str(e)}")
    
    async def start_monitoring(self):
        """Start the monitoring system"""
        if self.running:
            logger.warning("Health monitoring is already running")
            return
        
        self.running = True
        logger.info("Starting health monitoring system")
        
        # Start health check tasks
        for check_name in self.registry.checks:
            interval = self.registry.check_intervals[check_name]
            task = asyncio.create_task(self._health_check_loop(check_name, interval))
            self.tasks.append(task)
        
        # Start metrics collection
        metrics_task = asyncio.create_task(self._metrics_collection_loop())
        self.tasks.append(metrics_task)
        
        # Start alert monitoring
        alert_task = asyncio.create_task(self._alert_monitoring_loop())
        self.tasks.append(alert_task)
        
        logger.info(f"Started {len(self.tasks)} monitoring tasks")
    
    async def stop_monitoring(self):
        """Stop the monitoring system"""
        if not self.running:
            return
        
        logger.info("Stopping health monitoring system")
        self.running = False
        
        # Cancel all tasks
        for task in self.tasks:
            if not task.done():
                task.cancel()
        
        # Wait for tasks to complete
        if self.tasks:
            await asyncio.gather(*self.tasks, return_exceptions=True)
        
        self.tasks.clear()
        logger.info("Health monitoring stopped")
    
    async def _health_check_loop(self, check_name: str, interval: int):
        """Run a health check in a loop"""
        while self.running:
            try:
                result = await self.registry.run_check(check_name)
                
                # Store results
                self.latest_results[check_name] = result
                self.results_history[check_name].append(result)
                
                # Check for alerts
                await self._check_for_alerts(result)
                
                logger.debug(f"Health check '{check_name}': {result.status.value} ({result.response_time_ms:.2f}ms)")
                
            except Exception as e:
                logger.error(f"Health check loop error for '{check_name}': {str(e)}", exc_info=True)
            
            # Wait for next interval
            await asyncio.sleep(interval)
    
    async def _metrics_collection_loop(self):
        """Collect metrics in a loop"""
        interval = self.config.get('metrics_collection_interval', 60)
        
        while self.running:
            try:
                metrics = await self.metrics_collector.collect_system_metrics()
                
                # Check for metric-based alerts
                await self._check_metrics_alerts(metrics)
                
                logger.debug(f"Collected metrics - CPU: {metrics.cpu_percent:.1f}%, Memory: {metrics.memory_percent:.1f}%")
                
            except Exception as e:
                logger.error(f"Metrics collection error: {str(e)}", exc_info=True)
            
            await asyncio.sleep(interval)
    
    async def _alert_monitoring_loop(self):
        """Monitor and manage alerts"""
        while self.running:
            try:
                # Auto-resolve old alerts (example: resolve info alerts older than 1 hour)
                cutoff_time = datetime.utcnow() - timedelta(hours=1)
                for alert in self.alert_manager.get_active_alerts():
                    if alert.severity == AlertSeverity.INFO and alert.timestamp < cutoff_time:
                        await self.alert_manager.resolve_alert(alert.id)
                
            except Exception as e:
                logger.error(f"Alert monitoring error: {str(e)}", exc_info=True)
            
            await asyncio.sleep(300)  # Check every 5 minutes
    
    async def _check_for_alerts(self, result: HealthCheck):
        """Check if a health check result should trigger alerts"""
        thresholds = self.config.get('alert_thresholds', {})
        
        # Response time alerts
        if result.response_time_ms > thresholds.get('response_time_ms', 5000):
            await self.alert_manager.create_alert(
                severity=AlertSeverity.WARNING,
                title=f"Slow Response: {result.name}",
                description=f"Health check response time ({result.response_time_ms:.2f}ms) exceeded threshold",
                source=result.name,
                metadata={'response_time_ms': result.response_time_ms}
            )
        
        # Status alerts
        if result.status == HealthStatus.CRITICAL:
            await self.alert_manager.create_alert(
                severity=AlertSeverity.CRITICAL,
                title=f"Health Check Failed: {result.name}",
                description=result.message,
                source=result.name,
                metadata=result.metadata
            )
        elif result.status == HealthStatus.DEGRADED:
            await self.alert_manager.create_alert(
                severity=AlertSeverity.WARNING,
                title=f"Health Check Degraded: {result.name}",
                description=result.message,
                source=result.name,
                metadata=result.metadata
            )
    
    async def _check_metrics_alerts(self, metrics: SystemMetrics):
        """Check system metrics for alert conditions"""
        thresholds = self.config.get('alert_thresholds', {})
        
        # CPU usage alert
        if metrics.cpu_percent > thresholds.get('cpu_percent', 85.0):
            await self.alert_manager.create_alert(
                severity=AlertSeverity.WARNING if metrics.cpu_percent < 95 else AlertSeverity.CRITICAL,
                title="High CPU Usage",
                description=f"CPU usage at {metrics.cpu_percent:.1f}%",
                source="system_metrics",
                metadata={'cpu_percent': metrics.cpu_percent}
            )
        
        # Memory usage alert
        if metrics.memory_percent > thresholds.get('memory_percent', 90.0):
            await self.alert_manager.create_alert(
                severity=AlertSeverity.WARNING if metrics.memory_percent < 95 else AlertSeverity.CRITICAL,
                title="High Memory Usage",
                description=f"Memory usage at {metrics.memory_percent:.1f}% ({metrics.memory_available_gb:.2f}GB available)",
                source="system_metrics",
                metadata={'memory_percent': metrics.memory_percent, 'available_gb': metrics.memory_available_gb}
            )
        
        # Disk usage alert
        if metrics.disk_usage_percent > thresholds.get('disk_usage_percent', 95.0):
            await self.alert_manager.create_alert(
                severity=AlertSeverity.CRITICAL,
                title="Low Disk Space",
                description=f"Disk usage at {metrics.disk_usage_percent:.1f}% ({metrics.disk_free_gb:.2f}GB free)",
                source="system_metrics",
                metadata={'disk_usage_percent': metrics.disk_usage_percent, 'free_gb': metrics.disk_free_gb}
            )
    
    def get_health_summary(self) -> Dict[str, Any]:
        """Get overall health summary"""
        if not self.latest_results:
            return {
                'status': HealthStatus.UNKNOWN.value,
                'message': 'No health check results available',
                'checks': [],
                'timestamp': datetime.utcnow().isoformat()
            }
        
        # Determine overall status
        statuses = [result.status for result in self.latest_results.values()]
        
        if any(status == HealthStatus.CRITICAL for status in statuses):
            overall_status = HealthStatus.CRITICAL
        elif any(status == HealthStatus.DEGRADED for status in statuses):
            overall_status = HealthStatus.DEGRADED
        else:
            overall_status = HealthStatus.HEALTHY
        
        # Get system metrics summary
        metrics_summary = self.metrics_collector.get_metrics_summary()
        
        # Get alert stats
        alert_stats = self.alert_manager.get_alert_stats()
        
        return {
            'status': overall_status.value,
            'message': f"System status is {overall_status.value}",
            'checks': [result.to_dict() for result in self.latest_results.values()],
            'metrics': metrics_summary,
            'alerts': alert_stats,
            'timestamp': datetime.utcnow().isoformat(),
            'uptime_seconds': time.time() - self.metrics_collector.start_time
        }

# Global health monitor instance
health_monitor = HealthMonitor()

def get_health_monitor() -> HealthMonitor:
    """Get the global health monitor instance"""
    return health_monitor

# Utility functions for easy health check registration
def register_health_check(name: str, interval: int = 30, timeout: float = 10.0):
    """Decorator for registering health check functions"""
    def decorator(func):
        health_monitor.registry.register(name, func, interval, timeout)
        return func
    return decorator

# Example health checks
@register_health_check("database_connection", interval=30, timeout=5.0)
async def check_database_connection():
    """Check database connectivity"""
    try:
        from database import get_db
        db = next(get_db())
        # Simple query to test connection
        db.execute("SELECT 1")
        db.close()
        return HealthCheck(
            name="database_connection",
            status=HealthStatus.HEALTHY,
            message="Database connection successful",
            timestamp=datetime.utcnow(),
            response_time_ms=0
        )
    except Exception as e:
        return HealthCheck(
            name="database_connection",
            status=HealthStatus.CRITICAL,
            message=f"Database connection failed: {str(e)}",
            timestamp=datetime.utcnow(),
            response_time_ms=0
        )

@register_health_check("ai_agents_status", interval=60, timeout=10.0)
async def check_ai_agents():
    """Check AI agents health"""
    try:
        from saas_agents import ProjectManagementOrchestrator
        orchestrator = ProjectManagementOrchestrator()
        
        # Test basic orchestrator functionality
        test_data = {
            "project_id": "health_check_test",
            "name": "Health Check Test",
            "tasks": [],
            "dependencies": {},
            "team_members": []
        }
        
        result = await orchestrator.process_project_update(test_data)
        
        if result.get("status") == "success":
            return HealthCheck(
                name="ai_agents_status",
                status=HealthStatus.HEALTHY,
                message="AI agents are functioning properly",
                timestamp=datetime.utcnow(),
                response_time_ms=0,
                metadata={"test_result": "passed"}
            )
        else:
            return HealthCheck(
                name="ai_agents_status",
                status=HealthStatus.DEGRADED,
                message="AI agents returned unexpected result",
                timestamp=datetime.utcnow(),
                response_time_ms=0,
                metadata={"test_result": result}
            )
            
    except Exception as e:
        return HealthCheck(
            name="ai_agents_status",
            status=HealthStatus.CRITICAL,
            message=f"AI agents check failed: {str(e)}",
            timestamp=datetime.utcnow(),
            response_time_ms=0,
            metadata={"error": str(e)}
        )

@register_health_check("gemini_api_connection", interval=120, timeout=15.0)
async def check_gemini_api():
    """Check Gemini API connectivity"""
    try:
        import google.generativeai as genai
        from config import GOOGLE_API_KEY
        
        if not GOOGLE_API_KEY:
            return HealthCheck(
                name="gemini_api_connection",
                status=HealthStatus.CRITICAL,
                message="Gemini API key not configured",
                timestamp=datetime.utcnow(),
                response_time_ms=0
            )
        
        genai.configure(api_key=GOOGLE_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Simple test query
        response = model.generate_content("Health check test - respond with 'OK'")
        
        if response and response.text:
            return HealthCheck(
                name="gemini_api_connection",
                status=HealthStatus.HEALTHY,
                message="Gemini API connection successful",
                timestamp=datetime.utcnow(),
                response_time_ms=0,
                metadata={"response_length": len(response.text)}
            )
        else:
            return HealthCheck(
                name="gemini_api_connection",
                status=HealthStatus.DEGRADED,
                message="Gemini API responded but with unexpected content",
                timestamp=datetime.utcnow(),
                response_time_ms=0
            )
            
    except Exception as e:
        return HealthCheck(
            name="gemini_api_connection",
            status=HealthStatus.CRITICAL,
            message=f"Gemini API check failed: {str(e)}",
            timestamp=datetime.utcnow(),
            response_time_ms=0,
            metadata={"error": str(e)}
        )

if __name__ == "__main__":
    # Test the monitoring system
    async def test_monitoring():
        monitor = get_health_monitor()
        await monitor.start_monitoring()
        
        # Wait for a few health checks
        await asyncio.sleep(10)
        
        # Print health summary
        summary = monitor.get_health_summary()
        print(json.dumps(summary, indent=2))
        
        await monitor.stop_monitoring()
    
    asyncio.run(test_monitoring())