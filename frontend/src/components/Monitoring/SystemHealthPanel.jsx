import React, { useState, useEffect } from 'react'
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Chip,
  LinearProgress,
  Alert,
  IconButton,
  Collapse,
  List,
  ListItem,
  ListItemText,
  ListItemIcon,
  Button,
  Tooltip,
  CircularProgress,
  Accordion,
  AccordionSummary,
  AccordionDetails,
} from '@mui/material'
import {
  ExpandMore,
  Refresh,
  CheckCircle,
  Warning,
  Error,
  Info,
  Memory,
  Storage,
  Speed,
  Timeline,
  HealthAndSafety,
  MonitorHeart,
  BugReport,
  Psychology,
  NetworkCheck,
} from '@mui/icons-material'
import { motion, AnimatePresence } from 'framer-motion'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip as ChartTooltip, ResponsiveContainer, AreaChart, Area } from 'recharts'

const SystemHealthPanel = ({ onRefresh }) => {
  const [healthData, setHealthData] = useState(null)
  const [metricsData, setMetricsData] = useState(null)
  const [alertsData, setAlertsData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [expanded, setExpanded] = useState(false)
  const [lastUpdate, setLastUpdate] = useState(null)

  const fetchHealthData = async () => {
    try {
      setLoading(true)
      setError(null)

      // Fetch health summary
      const healthResponse = await fetch('/health/detailed')
      if (!healthResponse.ok) {
        throw new Error(`Health check failed: ${healthResponse.status}`)
      }
      const health = await healthResponse.json()
      setHealthData(health)

      // Fetch metrics
      const metricsResponse = await fetch('/health/metrics')
      if (!metricsResponse.ok) {
        throw new Error(`Metrics fetch failed: ${metricsResponse.status}`)
      }
      const metrics = await metricsResponse.json()
      setMetricsData(metrics)

      // Fetch alerts
      const alertsResponse = await fetch('/health/alerts')
      if (!alertsResponse.ok) {
        throw new Error(`Alerts fetch failed: ${alertsResponse.status}`)
      }
      const alerts = await alertsResponse.json()
      setAlertsData(alerts)

      setLastUpdate(new Date())
    } catch (err) {
      console.error('Failed to fetch health data:', err)
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchHealthData()
    
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchHealthData, 30000)
    
    return () => clearInterval(interval)
  }, [])

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'healthy':
      case 'excellent':
        return 'success'
      case 'degraded':
      case 'warning':
        return 'warning'
      case 'critical':
      case 'error':
        return 'error'
      default:
        return 'default'
    }
  }

  const getStatusIcon = (status) => {
    switch (status?.toLowerCase()) {
      case 'healthy':
      case 'excellent':
        return <CheckCircle color="success" />
      case 'degraded':
      case 'warning':
        return <Warning color="warning" />
      case 'critical':
      case 'error':
        return <Error color="error" />
      default:
        return <Info color="info" />
    }
  }

  const formatUptime = (seconds) => {
    if (!seconds) return 'Unknown'
    
    const days = Math.floor(seconds / 86400)
    const hours = Math.floor((seconds % 86400) / 3600)
    const minutes = Math.floor((seconds % 3600) / 60)
    
    if (days > 0) return `${days}d ${hours}h ${minutes}m`
    if (hours > 0) return `${hours}h ${minutes}m`
    return `${minutes}m`
  }

  const renderMetricCard = (title, value, unit, icon, color = 'primary', threshold = null) => (
    <Card sx={{ height: '100%' }}>
      <CardContent sx={{ textAlign: 'center' }}>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', mb: 1 }}>
          {icon}
          <Typography variant="h6" sx={{ ml: 1 }}>
            {title}
          </Typography>
        </Box>
        <Typography variant="h4" color={color}>
          {value}
          <Typography component="span" variant="body2" color="text.secondary">
            {unit}
          </Typography>
        </Typography>
        {threshold && (
          <LinearProgress
            variant="determinate"
            value={Math.min((value / threshold) * 100, 100)}
            color={value > threshold * 0.8 ? 'error' : value > threshold * 0.6 ? 'warning' : 'success'}
            sx={{ mt: 1 }}
          />
        )}
      </CardContent>
    </Card>
  )

  const renderHealthCheck = (check) => (
    <ListItem key={check.name} sx={{ py: 1 }}>
      <ListItemIcon sx={{ minWidth: 36 }}>
        {getStatusIcon(check.status)}
      </ListItemIcon>
      <ListItemText
        primary={
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <Typography variant="body2" fontWeight={500}>
              {check.name}
            </Typography>
            <Chip
              label={check.status}
              size="small"
              color={getStatusColor(check.status)}
              variant="outlined"
            />
          </Box>
        }
        secondary={
          <Box>
            <Typography variant="caption" color="text.secondary">
              {check.message}
            </Typography>
            {check.response_time_ms && (
              <Typography variant="caption" color="text.secondary" sx={{ ml: 2 }}>
                ({check.response_time_ms.toFixed(1)}ms)
              </Typography>
            )}
          </Box>
        }
      />
    </ListItem>
  )

  const renderAlert = (alert) => (
    <Alert
      key={alert.id || Math.random()}
      severity={alert.severity === 'critical' ? 'error' : alert.severity}
      sx={{ mb: 1 }}
      action={
        alert.severity !== 'info' && (
          <Button size="small" onClick={() => handleResolveAlert(alert.id)}>
            Resolve
          </Button>
        )
      }
    >
      <Typography variant="subtitle2">{alert.title}</Typography>
      <Typography variant="body2">{alert.description}</Typography>
    </Alert>
  )

  const handleResolveAlert = async (alertId) => {
    try {
      const response = await fetch(`/health/alerts/${alertId}/resolve`, {
        method: 'POST',
        headers: {
          'Authorization': 'Bearer demo_token', // In production, use proper auth
        },
      })
      
      if (response.ok) {
        // Refresh alerts data
        fetchHealthData()
      }
    } catch (err) {
      console.error('Failed to resolve alert:', err)
    }
  }

  const handleRefresh = () => {
    fetchHealthData()
    if (onRefresh) {
      onRefresh()
    }
  }

  if (loading && !healthData) {
    return (
      <Card>
        <CardContent sx={{ textAlign: 'center', py: 4 }}>
          <CircularProgress />
          <Typography variant="body2" sx={{ mt: 2 }}>
            Loading system health data...
          </Typography>
        </CardContent>
      </Card>
    )
  }

  if (error) {
    return (
      <Card>
        <CardContent>
          <Alert severity="error">
            <Typography variant="subtitle2">Failed to load health data</Typography>
            <Typography variant="body2">{error}</Typography>
            <Button onClick={handleRefresh} sx={{ mt: 1 }}>
              Retry
            </Button>
          </Alert>
        </CardContent>
      </Card>
    )
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
    >
      <Card>
        <CardContent>
          {/* Header */}
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 3 }}>
            <Box sx={{ display: 'flex', alignItems: 'center' }}>
              <MonitorHeart sx={{ mr: 1, fontSize: 28 }} />
              <Typography variant="h5" fontWeight={600}>
                System Health Monitor
              </Typography>
              <Chip
                label={healthData?.status || 'Unknown'}
                color={getStatusColor(healthData?.status)}
                sx={{ ml: 2 }}
              />
            </Box>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              {lastUpdate && (
                <Typography variant="caption" color="text.secondary">
                  Updated: {lastUpdate.toLocaleTimeString()}
                </Typography>
              )}
              <Tooltip title="Refresh">
                <IconButton onClick={handleRefresh} disabled={loading}>
                  <Refresh sx={{ animation: loading ? 'spin 1s linear infinite' : 'none' }} />
                </IconButton>
              </Tooltip>
            </Box>
          </Box>

          {/* Overview Stats */}
          {healthData && (
            <Grid container spacing={2} sx={{ mb: 3 }}>
              <Grid item xs={6} sm={3}>
                <Card variant="outlined">
                  <CardContent sx={{ textAlign: 'center', py: 2 }}>
                    <HealthAndSafety color="primary" sx={{ fontSize: 32, mb: 1 }} />
                    <Typography variant="h6" color="primary">
                      {healthData.status?.toUpperCase() || 'UNKNOWN'}
                    </Typography>
                    <Typography variant="caption">Overall Status</Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={6} sm={3}>
                <Card variant="outlined">
                  <CardContent sx={{ textAlign: 'center', py: 2 }}>
                    <Timeline color="info" sx={{ fontSize: 32, mb: 1 }} />
                    <Typography variant="h6" color="info.main">
                      {formatUptime(healthData.uptime_seconds)}
                    </Typography>
                    <Typography variant="caption">Uptime</Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={6} sm={3}>
                <Card variant="outlined">
                  <CardContent sx={{ textAlign: 'center', py: 2 }}>
                    <CheckCircle color="success" sx={{ fontSize: 32, mb: 1 }} />
                    <Typography variant="h6" color="success.main">
                      {healthData.checks?.filter(c => c.status === 'healthy').length || 0}
                    </Typography>
                    <Typography variant="caption">Healthy Checks</Typography>
                  </CardContent>
                </Card>
              </Grid>
              <Grid item xs={6} sm={3}>
                <Card variant="outlined">
                  <CardContent sx={{ textAlign: 'center', py: 2 }}>
                    <BugReport color="warning" sx={{ fontSize: 32, mb: 1 }} />
                    <Typography variant="h6" color="warning.main">
                      {alertsData?.active_alerts || 0}
                    </Typography>
                    <Typography variant="caption">Active Alerts</Typography>
                  </CardContent>
                </Card>
              </Grid>
            </Grid>
          )}

          {/* System Metrics */}
          {metricsData?.current_metrics && (
            <Accordion>
              <AccordionSummary expandIcon={<ExpandMore />}>
                <Typography variant="h6">System Metrics</Typography>
              </AccordionSummary>
              <AccordionDetails>
                <Grid container spacing={2}>
                  <Grid item xs={12} sm={6} md={3}>
                    {renderMetricCard(
                      'CPU Usage',
                      metricsData.current_metrics.cpu_percent?.toFixed(1) || 0,
                      '%',
                      <Speed color="primary" />,
                      metricsData.current_metrics.cpu_percent > 80 ? 'error' : 'primary',
                      100
                    )}
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    {renderMetricCard(
                      'Memory Usage',
                      metricsData.current_metrics.memory_percent?.toFixed(1) || 0,
                      '%',
                      <Memory color="info" />,
                      metricsData.current_metrics.memory_percent > 90 ? 'error' : 'info',
                      100
                    )}
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    {renderMetricCard(
                      'Disk Usage',
                      metricsData.current_metrics.disk_usage_percent?.toFixed(1) || 0,
                      '%',
                      <Storage color="warning" />,
                      metricsData.current_metrics.disk_usage_percent > 95 ? 'error' : 'warning',
                      100
                    )}
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    {renderMetricCard(
                      'Available Memory',
                      metricsData.current_metrics.memory_available_gb?.toFixed(2) || 0,
                      'GB',
                      <Memory color="success" />,
                      'success'
                    )}
                  </Grid>
                </Grid>

                {/* Metrics Chart */}
                {metricsData?.summary && (
                  <Box sx={{ mt: 3 }}>
                    <Typography variant="h6" sx={{ mb: 2 }}>
                      Recent Performance ({metricsData.summary.time_range_minutes} minutes)
                    </Typography>
                    <Box sx={{ height: 200 }}>
                      <ResponsiveContainer width="100%" height="100%">
                        <AreaChart data={[
                          { name: 'CPU', current: metricsData.summary.cpu?.current, average: metricsData.summary.cpu?.average, max: metricsData.summary.cpu?.max },
                          { name: 'Memory', current: metricsData.summary.memory?.current, average: metricsData.summary.memory?.average, max: metricsData.summary.memory?.max },
                          { name: 'Disk', current: metricsData.summary.disk?.current, average: metricsData.summary.disk?.average, max: metricsData.summary.disk?.max },
                        ]}>
                          <CartesianGrid strokeDasharray="3 3" />
                          <XAxis dataKey="name" />
                          <YAxis />
                          <ChartTooltip />
                          <Area type="monotone" dataKey="max" stackId="1" stroke="#ff9800" fill="#ff9800" fillOpacity={0.3} name="Max" />
                          <Area type="monotone" dataKey="average" stackId="2" stroke="#2196f3" fill="#2196f3" fillOpacity={0.6} name="Average" />
                          <Area type="monotone" dataKey="current" stackId="3" stroke="#4caf50" fill="#4caf50" name="Current" />
                        </AreaChart>
                      </ResponsiveContainer>
                    </Box>
                  </Box>
                )}
              </AccordionDetails>
            </Accordion>
          )}

          {/* Health Checks */}
          {healthData?.checks && (
            <Accordion>
              <AccordionSummary expandIcon={<ExpandMore />}>
                <Typography variant="h6">Health Checks ({healthData.checks.length})</Typography>
              </AccordionSummary>
              <AccordionDetails>
                <List sx={{ width: '100%' }}>
                  <AnimatePresence>
                    {healthData.checks.map((check, index) => (
                      <motion.div
                        key={check.name}
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        exit={{ opacity: 0, x: 20 }}
                        transition={{ delay: index * 0.1 }}
                      >
                        {renderHealthCheck(check)}
                      </motion.div>
                    ))}
                  </AnimatePresence>
                </List>
              </AccordionDetails>
            </Accordion>
          )}

          {/* Active Alerts */}
          {alertsData?.active_alerts && alertsData.active_alerts.length > 0 && (
            <Accordion>
              <AccordionSummary expandIcon={<ExpandMore />}>
                <Typography variant="h6">
                  Active Alerts ({alertsData.active_alerts.length})
                </Typography>
              </AccordionSummary>
              <AccordionDetails>
                <Box>
                  <AnimatePresence>
                    {alertsData.active_alerts.map((alert, index) => (
                      <motion.div
                        key={alert.id || index}
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -10 }}
                        transition={{ delay: index * 0.1 }}
                      >
                        {renderAlert(alert)}
                      </motion.div>
                    ))}
                  </AnimatePresence>
                </Box>
              </AccordionDetails>
            </Accordion>
          )}

          {/* System Information */}
          {healthData?.system_info && (
            <Accordion>
              <AccordionSummary expandIcon={<ExpandMore />}>
                <Typography variant="h6">System Information</Typography>
              </AccordionSummary>
              <AccordionDetails>
                <Grid container spacing={2}>
                  <Grid item xs={12} sm={6}>
                    <Typography variant="subtitle2" gutterBottom>Environment</Typography>
                    <Chip label={healthData.system_info.environment} color="info" variant="outlined" />
                  </Grid>
                  <Grid item xs={12} sm={6}>
                    <Typography variant="subtitle2" gutterBottom>Python Version</Typography>
                    <Chip label={healthData.system_info.python_version} color="success" variant="outlined" />
                  </Grid>
                  <Grid item xs={12}>
                    <Typography variant="subtitle2" gutterBottom>Components Status</Typography>
                    <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                      {Object.entries(healthData.system_info.components || {}).map(([name, status]) => (
                        <Chip
                          key={name}
                          label={`${name}: ${status}`}
                          color={status === 'operational' ? 'success' : 'error'}
                          size="small"
                          variant="outlined"
                        />
                      ))}
                    </Box>
                  </Grid>
                </Grid>
              </AccordionDetails>
            </Accordion>
          )}
        </CardContent>
      </Card>
    </motion.div>
  )
}

export default SystemHealthPanel