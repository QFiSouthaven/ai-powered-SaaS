import React, { useState, useEffect } from 'react'
import {
  Box,
  Card,
  CardContent,
  Typography,
  Grid,
  Chip,
  LinearProgress,
  Avatar,
  List,
  ListItem,
  ListItemText,
  ListItemAvatar,
  IconButton,
  Tooltip,
  Button,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
} from '@mui/material'
import {
  Psychology,
  Memory,
  Speed,
  CheckCircle,
  Warning,
  Error,
  Refresh,
  ExpandMore,
  Timeline,
  TrendingUp,
  TrendingDown,
  Visibility,
  Settings,
  PlayArrow,
  Pause,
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
  RadialBarChart,
  RadialBar,
} from 'recharts'

const AIAgentMonitor = () => {
  const [agentData, setAgentData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [selectedAgent, setSelectedAgent] = useState(null)
  const [detailsOpen, setDetailsOpen] = useState(false)
  const [lastUpdate, setLastUpdate] = useState(null)

  // Mock agent data - in real implementation, this would come from the orchestrator health API
  const mockAgentData = {
    overall_status: 'healthy',
    agents: {
      DataIngestionAgent: {
        agent_name: 'DataIngestionAgent',
        agent_id: 'agent_001',
        status: 'healthy',
        active: true,
        execution_count: 145,
        success_count: 142,
        error_count: 3,
        success_rate: 0.979,
        last_execution: new Date(Date.now() - 120000).toISOString(), // 2 minutes ago
        capabilities: ['data_collection', 'data_processing', 'validation'],
        avg_response_time: 250,
        cache_size: 12
      },
      BottleneckPredictionAgent: {
        agent_name: 'BottleneckPredictionAgent',
        agent_id: 'agent_002',
        status: 'degraded',
        active: true,
        execution_count: 87,
        success_count: 78,
        error_count: 9,
        success_rate: 0.897,
        last_execution: new Date(Date.now() - 300000).toISOString(), // 5 minutes ago
        capabilities: ['ml_prediction', 'bottleneck_analysis', 'risk_assessment'],
        avg_response_time: 1200,
        cache_size: 8
      },
      OptimizationSuggestionAgent: {
        agent_name: 'OptimizationSuggestionAgent',
        agent_id: 'agent_003',
        status: 'healthy',
        active: true,
        execution_count: 63,
        success_count: 61,
        error_count: 2,
        success_rate: 0.968,
        last_execution: new Date(Date.now() - 180000).toISOString(), // 3 minutes ago
        capabilities: ['optimization', 'scheduling', 'resource_allocation'],
        avg_response_time: 800,
        cache_size: 5
      },
      GamificationAgent: {
        agent_name: 'GamificationAgent',
        agent_id: 'agent_004',
        status: 'healthy',
        active: true,
        execution_count: 234,
        success_count: 234,
        error_count: 0,
        success_rate: 1.0,
        last_execution: new Date(Date.now() - 60000).toISOString(), // 1 minute ago
        capabilities: ['gamification', 'achievements', 'scoring'],
        avg_response_time: 150,
        cache_size: 0
      },
      UserInterfaceAgent: {
        agent_name: 'UserInterfaceAgent',
        agent_id: 'agent_005',
        status: 'healthy',
        active: true,
        execution_count: 189,
        success_count: 186,
        error_count: 3,
        success_rate: 0.984,
        last_execution: new Date(Date.now() - 90000).toISOString(), // 1.5 minutes ago
        capabilities: ['ui_updates', 'real_time', 'notifications'],
        avg_response_time: 100,
        cache_size: 0
      }
    },
    orchestration_stats: {
      total_requests: 98,
      successful_requests: 94,
      failed_requests: 4,
      success_rate: 0.959
    },
    cache_size: 25
  }

  const fetchAgentData = async () => {
    try {
      setLoading(true)
      setError(null)

      // In real implementation, fetch from API endpoint
      // const response = await fetch('/monitoring/agents')
      // const data = await response.json()
      
      // For now, use mock data
      await new Promise(resolve => setTimeout(resolve, 1000)) // Simulate API delay
      setAgentData(mockAgentData)
      setLastUpdate(new Date())
    } catch (err) {
      console.error('Failed to fetch agent data:', err)
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchAgentData()
    
    // Auto-refresh every 30 seconds
    const interval = setInterval(fetchAgentData, 30000)
    
    return () => clearInterval(interval)
  }, [])

  const getStatusColor = (status) => {
    switch (status?.toLowerCase()) {
      case 'healthy':
        return 'success'
      case 'degraded':
        return 'warning'
      case 'critical':
        return 'error'
      default:
        return 'default'
    }
  }

  const getStatusIcon = (status) => {
    switch (status?.toLowerCase()) {
      case 'healthy':
        return <CheckCircle color="success" />
      case 'degraded':
        return <Warning color="warning" />
      case 'critical':
        return <Error color="error" />
      default:
        return <Psychology />
    }
  }

  const getAgentIcon = (agentName) => {
    switch (agentName) {
      case 'DataIngestionAgent':
        return '📊'
      case 'BottleneckPredictionAgent':
        return '🔮'
      case 'OptimizationSuggestionAgent':
        return '⚡'
      case 'GamificationAgent':
        return '🏆'
      case 'UserInterfaceAgent':
        return '💻'
      default:
        return '🤖'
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

  const renderAgentCard = (agent) => {
    const successRate = agent.success_rate * 100

    return (
      <motion.div
        key={agent.agent_id}
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        whileHover={{ scale: 1.02 }}
      >
        <Card 
          sx={{ 
            height: '100%',
            cursor: 'pointer',
            border: agent.status === 'critical' ? '2px solid #f44336' : 
                   agent.status === 'degraded' ? '2px solid #ff9800' : 'none'
          }}
          onClick={() => {
            setSelectedAgent(agent)
            setDetailsOpen(true)
          }}
        >
          <CardContent>
            {/* Agent Header */}
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 2 }}>
              <Avatar sx={{ bgcolor: 'primary.light', mr: 2 }}>
                {getAgentIcon(agent.agent_name)}
              </Avatar>
              <Box sx={{ flexGrow: 1 }}>
                <Typography variant="h6" noWrap>
                  {agent.agent_name.replace('Agent', '')}
                </Typography>
                <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                  {getStatusIcon(agent.status)}
                  <Chip
                    label={agent.status}
                    size="small"
                    color={getStatusColor(agent.status)}
                  />
                  {!agent.active && (
                    <Chip label="Inactive" size="small" color="error" />
                  )}
                </Box>
              </Box>
            </Box>

            {/* Performance Metrics */}
            <Box sx={{ mb: 2 }}>
              <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                <Typography variant="body2">Success Rate</Typography>
                <Typography variant="body2" fontWeight={600}>
                  {successRate.toFixed(1)}%
                </Typography>
              </Box>
              <LinearProgress
                variant="determinate"
                value={successRate}
                color={successRate > 95 ? 'success' : successRate > 85 ? 'warning' : 'error'}
                sx={{ height: 8, borderRadius: 4 }}
              />
            </Box>

            {/* Execution Stats */}
            <Grid container spacing={2} sx={{ mb: 2 }}>
              <Grid item xs={6}>
                <Typography variant="caption" color="text.secondary">
                  Executions
                </Typography>
                <Typography variant="h6">
                  {agent.execution_count}
                </Typography>
              </Grid>
              <Grid item xs={6}>
                <Typography variant="caption" color="text.secondary">
                  Errors
                </Typography>
                <Typography variant="h6" color={agent.error_count > 5 ? 'error.main' : 'text.primary'}>
                  {agent.error_count}
                </Typography>
              </Grid>
            </Grid>

            {/* Response Time */}
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
              <Speed fontSize="small" sx={{ mr: 1 }} />
              <Typography variant="body2">
                Avg Response: {agent.avg_response_time}ms
              </Typography>
            </Box>

            {/* Last Execution */}
            <Box sx={{ display: 'flex', alignItems: 'center', mb: 1 }}>
              <Timeline fontSize="small" sx={{ mr: 1 }} />
              <Typography variant="body2" color="text.secondary">
                Last run: {formatTimeAgo(agent.last_execution)}
              </Typography>
            </Box>

            {/* Cache Info */}
            {agent.cache_size > 0 && (
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Memory fontSize="small" sx={{ mr: 1 }} />
                <Typography variant="body2" color="text.secondary">
                  Cache: {agent.cache_size} items
                </Typography>
              </Box>
            )}
          </CardContent>
        </Card>
      </motion.div>
    )
  }

  const renderAgentDetails = () => {
    if (!selectedAgent) return null

    const performanceData = [
      { name: 'Success Rate', value: selectedAgent.success_rate * 100, color: '#4caf50' },
      { name: 'Error Rate', value: (1 - selectedAgent.success_rate) * 100, color: '#f44336' }
    ]

    return (
      <Dialog
        open={detailsOpen}
        onClose={() => setDetailsOpen(false)}
        maxWidth="md"
        fullWidth
      >
        <DialogTitle>
          <Box sx={{ display: 'flex', alignItems: 'center' }}>
            <Avatar sx={{ bgcolor: 'primary.light', mr: 2 }}>
              {getAgentIcon(selectedAgent.agent_name)}
            </Avatar>
            {selectedAgent.agent_name} Details
          </Box>
        </DialogTitle>
        <DialogContent>
          <Grid container spacing={3}>
            {/* Basic Info */}
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Agent Information
              </Typography>
              <List dense>
                <ListItem>
                  <ListItemText
                    primary="Agent ID"
                    secondary={selectedAgent.agent_id}
                  />
                </ListItem>
                <ListItem>
                  <ListItemText
                    primary="Status"
                    secondary={
                      <Chip
                        label={selectedAgent.status}
                        size="small"
                        color={getStatusColor(selectedAgent.status)}
                      />
                    }
                  />
                </ListItem>
                <ListItem>
                  <ListItemText
                    primary="Active"
                    secondary={selectedAgent.active ? 'Yes' : 'No'}
                  />
                </ListItem>
                <ListItem>
                  <ListItemText
                    primary="Last Execution"
                    secondary={formatTimeAgo(selectedAgent.last_execution)}
                  />
                </ListItem>
              </List>
            </Grid>

            {/* Performance Metrics */}
            <Grid item xs={12} md={6}>
              <Typography variant="h6" gutterBottom>
                Performance Metrics
              </Typography>
              <Box sx={{ height: 200 }}>
                <ResponsiveContainer width="100%" height="100%">
                  <RadialBarChart data={performanceData} innerRadius="30%" outerRadius="80%">
                    <RadialBar dataKey="value" cornerRadius={10} fill={(entry) => entry.color} />
                    <ChartTooltip />
                  </RadialBarChart>
                </ResponsiveContainer>
              </Box>
            </Grid>

            {/* Execution Statistics */}
            <Grid item xs={12}>
              <Typography variant="h6" gutterBottom>
                Execution Statistics
              </Typography>
              <TableContainer component={Paper} variant="outlined">
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>Metric</TableCell>
                      <TableCell align="right">Value</TableCell>
                      <TableCell>Description</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    <TableRow>
                      <TableCell>Total Executions</TableCell>
                      <TableCell align="right">{selectedAgent.execution_count}</TableCell>
                      <TableCell>Total number of times agent was invoked</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Successful Executions</TableCell>
                      <TableCell align="right">{selectedAgent.success_count}</TableCell>
                      <TableCell>Number of successful completions</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Failed Executions</TableCell>
                      <TableCell align="right">{selectedAgent.error_count}</TableCell>
                      <TableCell>Number of executions that resulted in errors</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Success Rate</TableCell>
                      <TableCell align="right">{(selectedAgent.success_rate * 100).toFixed(1)}%</TableCell>
                      <TableCell>Percentage of successful executions</TableCell>
                    </TableRow>
                    <TableRow>
                      <TableCell>Average Response Time</TableCell>
                      <TableCell align="right">{selectedAgent.avg_response_time}ms</TableCell>
                      <TableCell>Average time to complete processing</TableCell>
                    </TableRow>
                  </TableBody>
                </Table>
              </TableContainer>
            </Grid>

            {/* Capabilities */}
            <Grid item xs={12}>
              <Typography variant="h6" gutterBottom>
                Agent Capabilities
              </Typography>
              <Box sx={{ display: 'flex', flexWrap: 'wrap', gap: 1 }}>
                {selectedAgent.capabilities?.map((capability, index) => (
                  <Chip
                    key={index}
                    label={capability}
                    variant="outlined"
                    size="small"
                  />
                ))}
              </Box>
            </Grid>
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setDetailsOpen(false)}>
            Close
          </Button>
          <Button variant="contained" startIcon={<Refresh />}>
            Refresh Agent
          </Button>
        </DialogActions>
      </Dialog>
    )
  }

  if (loading && !agentData) {
    return (
      <Card>
        <CardContent sx={{ textAlign: 'center', py: 4 }}>
          <Psychology sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
          <Typography variant="body2">Loading AI agent data...</Typography>
        </CardContent>
      </Card>
    )
  }

  if (error) {
    return (
      <Card>
        <CardContent>
          <Box sx={{ textAlign: 'center', py: 4 }}>
            <Error sx={{ fontSize: 48, color: 'error.main', mb: 2 }} />
            <Typography variant="h6" color="error.main">
              Failed to load AI agent data
            </Typography>
            <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
              {error}
            </Typography>
            <Button onClick={fetchAgentData} variant="contained">
              Retry
            </Button>
          </Box>
        </CardContent>
      </Card>
    )
  }

  const agents = Object.values(agentData?.agents || {})
  const healthyAgents = agents.filter(a => a.status === 'healthy').length
  const totalExecutions = agents.reduce((sum, a) => sum + a.execution_count, 0)
  const totalErrors = agents.reduce((sum, a) => sum + a.error_count, 0)
  const overallSuccessRate = totalExecutions > 0 ? ((totalExecutions - totalErrors) / totalExecutions) * 100 : 100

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
              <Psychology sx={{ mr: 1, fontSize: 28 }} />
              <Typography variant="h5" fontWeight={600}>
                AI Agent Monitor
              </Typography>
              <Chip
                label={agentData?.overall_status || 'Unknown'}
                color={getStatusColor(agentData?.overall_status)}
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
                <IconButton onClick={fetchAgentData} disabled={loading}>
                  <Refresh />
                </IconButton>
              </Tooltip>
            </Box>
          </Box>

          {/* Overview Stats */}
          <Grid container spacing={2} sx={{ mb: 3 }}>
            <Grid item xs={6} sm={3}>
              <Card variant="outlined">
                <CardContent sx={{ textAlign: 'center', py: 2 }}>
                  <Typography variant="h4" color="primary">
                    {agents.length}
                  </Typography>
                  <Typography variant="caption">Total Agents</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Card variant="outlined">
                <CardContent sx={{ textAlign: 'center', py: 2 }}>
                  <Typography variant="h4" color="success.main">
                    {healthyAgents}
                  </Typography>
                  <Typography variant="caption">Healthy</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Card variant="outlined">
                <CardContent sx={{ textAlign: 'center', py: 2 }}>
                  <Typography variant="h4" color="info.main">
                    {overallSuccessRate.toFixed(1)}%
                  </Typography>
                  <Typography variant="caption">Success Rate</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={6} sm={3}>
              <Card variant="outlined">
                <CardContent sx={{ textAlign: 'center', py: 2 }}>
                  <Typography variant="h4" color="text.primary">
                    {totalExecutions}
                  </Typography>
                  <Typography variant="caption">Total Executions</Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          {/* Orchestration Stats */}
          {agentData?.orchestration_stats && (
            <Accordion sx={{ mb: 3 }}>
              <AccordionSummary expandIcon={<ExpandMore />}>
                <Typography variant="h6">Orchestration Statistics</Typography>
              </AccordionSummary>
              <AccordionDetails>
                <Grid container spacing={2}>
                  <Grid item xs={12} sm={6} md={3}>
                    <Box sx={{ textAlign: 'center' }}>
                      <Typography variant="h5">
                        {agentData.orchestration_stats.total_requests}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Total Requests
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    <Box sx={{ textAlign: 'center' }}>
                      <Typography variant="h5" color="success.main">
                        {agentData.orchestration_stats.successful_requests}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Successful
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    <Box sx={{ textAlign: 'center' }}>
                      <Typography variant="h5" color="error.main">
                        {agentData.orchestration_stats.failed_requests}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Failed
                      </Typography>
                    </Box>
                  </Grid>
                  <Grid item xs={12} sm={6} md={3}>
                    <Box sx={{ textAlign: 'center' }}>
                      <Typography variant="h5" color="primary.main">
                        {(agentData.orchestration_stats.success_rate * 100).toFixed(1)}%
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Success Rate
                      </Typography>
                    </Box>
                  </Grid>
                </Grid>
              </AccordionDetails>
            </Accordion>
          )}

          {/* Agent Cards Grid */}
          <Typography variant="h6" gutterBottom>
            Agent Status
          </Typography>
          <Grid container spacing={2}>
            <AnimatePresence>
              {agents.map((agent) => (
                <Grid item xs={12} sm={6} md={4} key={agent.agent_id}>
                  {renderAgentCard(agent)}
                </Grid>
              ))}
            </AnimatePresence>
          </Grid>

          {agents.length === 0 && (
            <Box sx={{ textAlign: 'center', py: 4 }}>
              <Psychology sx={{ fontSize: 48, color: 'text.secondary', mb: 2 }} />
              <Typography variant="h6" color="text.secondary">
                No agents found
              </Typography>
              <Typography variant="body2" color="text.secondary">
                The orchestrator may not be running or agents are not initialized
              </Typography>
            </Box>
          )}
        </CardContent>
      </Card>

      {/* Agent Details Dialog */}
      {renderAgentDetails()}
    </motion.div>
  )
}

export default AIAgentMonitor