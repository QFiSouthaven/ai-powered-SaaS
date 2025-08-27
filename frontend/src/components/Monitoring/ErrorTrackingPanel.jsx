import React, { useState, useEffect } from 'react'
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  IconButton,
  Collapse,
  Alert,
  Button,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  TextField,
  Tooltip,
  Badge,
  Divider,
} from '@mui/material'
import {
  ExpandMore,
  ExpandLess,
  Refresh,
  Error,
  Warning,
  Info,
  BugReport,
  Timeline,
  TrendingUp,
  TrendingDown,
  Code,
  Person,
  Schedule,
  FilterList,
} from '@mui/icons-material'
import { motion, AnimatePresence } from 'framer-motion'
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip as ChartTooltip,
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
} from 'recharts'

const ErrorTrackingPanel = () => {
  const [errorData, setErrorData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [expandedErrors, setExpandedErrors] = useState(new Set())
  const [timeRange, setTimeRange] = useState(24)
  const [severityFilter, setSeverityFilter] = useState('all')
  const [categoryFilter, setCategoryFilter] = useState('all')
  const [lastUpdate, setLastUpdate] = useState(null)

  const fetchErrorData = async () => {
    try {
      setLoading(true)
      setError(null)

      const response = await fetch('/monitoring/errors')
      if (!response.ok) {
        throw new Error(`Failed to fetch error data: ${response.status}`)
      }

      const data = await response.json()
      setErrorData(data)
      setLastUpdate(new Date())
    } catch (err) {
      console.error('Failed to fetch error data:', err)
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchErrorData()
    
    // Auto-refresh every 60 seconds
    const interval = setInterval(fetchErrorData, 60000)
    
    return () => clearInterval(interval)
  }, [])

  const handleToggleError = (errorId) => {
    const newExpanded = new Set(expandedErrors)
    if (newExpanded.has(errorId)) {
      newExpanded.delete(errorId)
    } else {
      newExpanded.add(errorId)
    }
    setExpandedErrors(newExpanded)
  }

  const getSeverityColor = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'critical':
        return 'error'
      case 'high':
        return 'error'
      case 'medium':
        return 'warning'
      case 'low':
        return 'info'
      default:
        return 'default'
    }
  }

  const getSeverityIcon = (severity) => {
    switch (severity?.toLowerCase()) {
      case 'critical':
      case 'high':
        return <Error color="error" />
      case 'medium':
        return <Warning color="warning" />
      case 'low':
        return <Info color="info" />
      default:
        return <BugReport />
    }
  }

  const getCategoryIcon = (category) => {
    switch (category?.toLowerCase()) {
      case 'ai_agent':
        return '🤖'
      case 'database':
        return '💾'
      case 'api':
        return '🌐'
      case 'system':
        return '⚙️'
      case 'authentication':
        return '🔒'
      case 'validation':
        return '✅'
      default:
        return '🐛'
    }
  }

  const formatTimeAgo = (timestamp) => {
    const now = new Date()
    const time = new Date(timestamp)
    const diff = now - time
    
    const minutes = Math.floor(diff / 60000)
    const hours = Math.floor(diff / 3600000)
    const days = Math.floor(diff / 86400000)
    
    if (days > 0) return `${days}d ago`
    if (hours > 0) return `${hours}h ago`
    if (minutes > 0) return `${minutes}m ago`
    return 'Just now'
  }

  const renderErrorRow = (errorLog, index) => {
    const isExpanded = expandedErrors.has(errorLog.error_id)
    
    return (
      <React.Fragment key={errorLog.error_id}>
        <TableRow
          hover
          sx={{ cursor: 'pointer', '& > *': { borderBottom: 'unset' } }}
          onClick={() => handleToggleError(errorLog.error_id)}
        >
          <TableCell>
            <IconButton size="small">
              {isExpanded ? <ExpandLess /> : <ExpandMore />}
            </IconButton>
          </TableCell>
          <TableCell>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              {getSeverityIcon(errorLog.severity)}
              <Chip
                label={errorLog.severity}
                size="small"
                color={getSeverityColor(errorLog.severity)}
              />
            </Box>
          </TableCell>
          <TableCell>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <span>{getCategoryIcon(errorLog.category)}</span>
              <Typography variant="body2">{errorLog.category}</Typography>
            </Box>
          </TableCell>
          <TableCell>
            <Typography variant="body2" sx={{ fontWeight: 500 }}>
              {errorLog.title}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              {errorLog.exception_type}
            </Typography>
          </TableCell>
          <TableCell>
            <Typography variant="caption" color="text.secondary">
              {formatTimeAgo(errorLog.timestamp)}
            </Typography>
          </TableCell>
          <TableCell>
            {errorLog.context?.user_id && (
              <Tooltip title={`User: ${errorLog.context.user_id}`}>
                <Person fontSize="small" />
              </Tooltip>
            )}
            {errorLog.retry_count > 0 && (
              <Tooltip title={`${errorLog.retry_count} retries`}>
                <Badge badgeContent={errorLog.retry_count} color="warning">
                  <Refresh fontSize="small" />
                </Badge>
              </Tooltip>
            )}
          </TableCell>
        </TableRow>
        <TableRow>
          <TableCell style={{ paddingBottom: 0, paddingTop: 0 }} colSpan={6}>
            <Collapse in={isExpanded} timeout="auto" unmountOnExit>
              <Box sx={{ margin: 2 }}>
                <Typography variant="h6" gutterBottom>
                  Error Details
                </Typography>
                <Grid container spacing={2}>
                  <Grid item xs={12} md={6}>
                    <Typography variant="subtitle2" gutterBottom>
                      Description
                    </Typography>
                    <Typography variant="body2" sx={{ mb: 2 }}>
                      {errorLog.description}
                    </Typography>
                    
                    <Typography variant="subtitle2" gutterBottom>
                      Exception Message
                    </Typography>
                    <Paper variant="outlined" sx={{ p: 1, bgcolor: 'grey.50', mb: 2 }}>
                      <Typography variant="body2" sx={{ fontFamily: 'monospace' }}>
                        {errorLog.exception_message}
                      </Typography>
                    </Paper>
                    
                    {errorLog.context && (
                      <>
                        <Typography variant="subtitle2" gutterBottom>
                          Context
                        </Typography>
                        <Paper variant="outlined" sx={{ p: 1, bgcolor: 'grey.50', mb: 2 }}>
                          <pre style={{ margin: 0, fontSize: '12px', overflow: 'auto' }}>
                            {JSON.stringify(errorLog.context, null, 2)}
                          </pre>
                        </Paper>
                      </>
                    )}
                  </Grid>
                  <Grid item xs={12} md={6}>
                    <Typography variant="subtitle2" gutterBottom>
                      Stack Trace
                    </Typography>
                    <Paper
                      variant="outlined"
                      sx={{
                        p: 1,
                        bgcolor: 'grey.50',
                        maxHeight: 300,
                        overflow: 'auto',
                        fontFamily: 'monospace',
                        fontSize: '11px',
                        lineHeight: 1.4,
                      }}
                    >
                      <pre style={{ margin: 0 }}>{errorLog.stack_trace}</pre>
                    </Paper>
                  </Grid>
                </Grid>
              </Box>
            </Collapse>
          </TableCell>
        </TableRow>
      </React.Fragment>
    )
  }

  if (loading && !errorData) {
    return (
      <Card>
        <CardContent sx={{ textAlign: 'center', py: 4 }}>
          <BugReport sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
          <Typography variant="body2">Loading error tracking data...</Typography>
        </CardContent>
      </Card>
    )
  }

  if (error) {
    return (
      <Card>
        <CardContent>
          <Alert severity="error">
            <Typography variant="subtitle2">Failed to load error data</Typography>
            <Typography variant="body2">{error}</Typography>
            <Button onClick={fetchErrorData} sx={{ mt: 1 }}>
              Retry
            </Button>
          </Alert>
        </CardContent>
      </Card>
    )
  }

  const stats = errorData?.statistics || {}
  
  // Prepare chart data
  const severityData = Object.entries(stats.severity_distribution || {}).map(([key, value]) => ({
    name: key,
    value,
    color: getSeverityColor(key) === 'error' ? '#f44336' : getSeverityColor(key) === 'warning' ? '#ff9800' : '#2196f3'
  }))

  const categoryData = Object.entries(stats.category_distribution || {}).map(([key, value]) => ({
    name: key,
    value
  }))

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
              <BugReport sx={{ mr: 1, fontSize: 28 }} />
              <Typography variant="h5" fontWeight={600}>
                Error Tracking
              </Typography>
              {stats.critical_errors > 0 && (
                <Chip
                  label={`${stats.critical_errors} Critical`}
                  color="error"
                  sx={{ ml: 2 }}
                />
              )}
            </Box>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              {lastUpdate && (
                <Typography variant="caption" color="text.secondary">
                  Updated: {lastUpdate.toLocaleTimeString()}
                </Typography>
              )}
              <Tooltip title="Refresh">
                <IconButton onClick={fetchErrorData} disabled={loading}>
                  <Refresh />
                </IconButton>
              </Tooltip>
            </Box>
          </Box>

          {/* Statistics Overview */}
          <Grid container spacing={2} sx={{ mb: 3 }}>
            <Grid item xs={6} sm={3}>
              <Card variant="outlined">
                <CardContent sx={{ textAlign: 'center', py: 2 }}>
                  <Typography variant="h4" color="text.primary">
                    {stats.total_errors || 0}
                  </Typography>
                  <Typography variant="caption">Total Errors</Typography>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', mt: 1 }}>
                    <Timeline fontSize="small" />
                    <Typography variant="caption" sx={{ ml: 0.5 }}>
                      {stats.error_rate_per_hour?.toFixed(1) || 0}/hr
                    </Typography>
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Card variant="outlined">
                <CardContent sx={{ textAlign: 'center', py: 2 }}>
                  <Typography variant="h4" color="error.main">
                    {stats.critical_errors || 0}
                  </Typography>
                  <Typography variant="caption">Critical Errors</Typography>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', mt: 1 }}>
                    <Error fontSize="small" color="error" />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Card variant="outlined">
                <CardContent sx={{ textAlign: 'center', py: 2 }}>
                  <Typography variant="h4" color="warning.main">
                    {stats.unresolved_errors || 0}
                  </Typography>
                  <Typography variant="caption">Unresolved</Typography>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', mt: 1 }}>
                    <Warning fontSize="small" color="warning" />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Card variant="outlined">
                <CardContent sx={{ textAlign: 'center', py: 2 }}>
                  <Typography variant="h4" color="info.main">
                    {stats.time_period_hours || 24}h
                  </Typography>
                  <Typography variant="caption">Time Period</Typography>
                  <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'center', mt: 1 }}>
                    <Schedule fontSize="small" color="info" />
                  </Box>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Charts */}
          <Grid container spacing={3} sx={{ mb: 3 }}>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Errors by Severity
              </Typography>
              <Box sx={{ height: 200 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={severityData}
                      cx="50%"
                      cy="50%"
                      innerRadius={40}
                      outerRadius={80}
                      dataKey="value"
                      label={({ name, value }) => `${name}: ${value}`}
                    >
                      {severityData.map((entry, index) => (
                        <Cell key={`cell-${index}`} fill={entry.color} />
                      ))}
                    </Pie>
                    <ChartTooltip />
                  </PieChart>
                </ResponsiveContainer>
              </Box>
            </Grid>
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Errors by Category
              </Typography>
              <Box sx={{ height: 200 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={categoryData} margin={{ left: 20, right: 20 }}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <ChartTooltip />
                    <Bar dataKey="value" fill="#2196f3" />
                  </BarChart>
                </ResponsiveContainer>
              </Box>
            </Grid>
          </Grid>

          {/* Filters */}
          <Box sx={{ display: 'flex', gap: 2, mb: 3, alignItems: 'center' }}>
            <FilterList />
            <FormControl size="small" sx={{ minWidth: 120 }}>
              <InputLabel>Severity</InputLabel>
              <Select
                value={severityFilter}
                label="Severity"
                onChange={(e) => setSeverityFilter(e.target.value)}
              >
                <MenuItem value="all">All</MenuItem>
                <MenuItem value="critical">Critical</MenuItem>
                <MenuItem value="high">High</MenuItem>
                <MenuItem value="medium">Medium</MenuItem>
                <MenuItem value="low">Low</MenuItem>
              </Select>
            </FormControl>
            <FormControl size="small" sx={{ minWidth: 120 }}>
              <InputLabel>Category</InputLabel>
              <Select
                value={categoryFilter}
                label="Category"
                onChange={(e) => setCategoryFilter(e.target.value)}
              >
                <MenuItem value="all">All</MenuItem>
                <MenuItem value="ai_agent">AI Agent</MenuItem>
                <MenuItem value="database">Database</MenuItem>
                <MenuItem value="api">API</MenuItem>
                <MenuItem value="system">System</MenuItem>
                <MenuItem value="authentication">Auth</MenuItem>
                <MenuItem value="validation">Validation</MenuItem>
              </Select>
            </FormControl>
          </Box>

          {/* Recent Errors Table */}
          <Typography variant="h6" gutterBottom>
            Recent Errors
          </Typography>
          <TableContainer component={Paper} variant="outlined">
            <Table size="small">
              <TableHead>
                <TableRow>
                  <TableCell width={50}></TableCell>
                  <TableCell>Severity</TableCell>
                  <TableCell>Category</TableCell>
                  <TableCell>Error</TableCell>
                  <TableCell>Time</TableCell>
                  <TableCell>Info</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {/* Mock recent errors - in real implementation, fetch from API */}
                {[
                  {
                    error_id: '1',
                    severity: 'critical',
                    category: 'ai_agent',
                    title: 'Gemini API connection timeout',
                    exception_type: 'TimeoutError',
                    description: 'AI agent failed to connect to Gemini API',
                    exception_message: 'Request timeout after 15 seconds',
                    stack_trace: 'Traceback (most recent call last):\n  File "agent.py", line 42, in generate\n    response = await client.generate_content(prompt)\n  TimeoutError: Request timeout',
                    timestamp: new Date(Date.now() - 300000).toISOString(), // 5 minutes ago
                    context: { user_id: 'user123', project_id: 'proj_001' },
                    retry_count: 2
                  },
                  {
                    error_id: '2',
                    severity: 'medium',
                    category: 'database',
                    title: 'Database connection pool exhausted',
                    exception_type: 'ConnectionError',
                    description: 'Unable to acquire database connection',
                    exception_message: 'Connection pool exhausted',
                    stack_trace: 'Traceback (most recent call last):\n  File "db.py", line 15, in get_connection\n    conn = pool.get_connection()\n  ConnectionError: Pool exhausted',
                    timestamp: new Date(Date.now() - 900000).toISOString(), // 15 minutes ago
                    context: { endpoint: '/projects/', method: 'GET' },
                    retry_count: 1
                  }
                ].map((errorLog, index) => renderErrorRow(errorLog, index))}
              </TableBody>
            </Table>
          </TableContainer>

          {errorData?.statistics?.total_errors === 0 && (
            <Box sx={{ textAlign: 'center', py: 4 }}>
              <BugReport sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
              <Typography variant="h6" color="text.secondary">
                No errors in the selected time period
              </Typography>
              <Typography variant="body2" color="text.secondary">
                Your system is running smoothly!
              </Typography>
            </Box>
          )}
        </CardContent>
      </Card>
    </motion.div>
  )
}

export default ErrorTrackingPanel