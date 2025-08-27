import React, { useState, useEffect } from 'react'
import {
  Box,
  Container,
  Typography,
  Grid,
  Card,
  CardContent,
  Tabs,
  Tab,
  Alert,
  Chip,
  Button,
  IconButton,
  Tooltip,
  Fade,
  Backdrop,
  SpeedDial,
  SpeedDialAction,
  SpeedDialIcon,
} from '@mui/material'
import {
  MonitorHeart,
  BugReport,
  Psychology,
  Refresh,
  Settings,
  Download,
  Notifications,
  Dashboard,
} from '@mui/icons-material'
import { motion, AnimatePresence } from 'framer-motion'
import { useSelector, useDispatch } from 'react-redux'

import SystemHealthPanel from '../../components/Monitoring/SystemHealthPanel'
import ErrorTrackingPanel from '../../components/Monitoring/ErrorTrackingPanel'
import AIAgentMonitor from '../../components/Monitoring/AIAgentMonitor'

const MonitoringDashboard = () => {
  const [activeTab, setActiveTab] = useState(0)
  const [overallStatus, setOverallStatus] = useState('unknown')
  const [notifications, setNotifications] = useState([])
  const [autoRefresh, setAutoRefresh] = useState(true)
  const [refreshInterval, setRefreshInterval] = useState(30000) // 30 seconds
  
  const dispatch = useDispatch()
  const { user } = useSelector((state) => state.app)

  // Fetch overall monitoring status
  const fetchMonitoringStatus = async () => {
    try {
      const response = await fetch('/monitoring/status')
      if (response.ok) {
        const data = await response.json()
        setOverallStatus(data.overall_status)
        
        // Check for critical alerts
        if (data.errors?.critical_errors > 0 || data.health?.status === 'critical') {
          setNotifications(prev => [
            ...prev.filter(n => n.id !== 'critical_alert'),
            {
              id: 'critical_alert',
              type: 'error',
              message: `Critical system issues detected: ${data.errors?.critical_errors || 0} critical errors`,
              timestamp: new Date()
            }
          ])
        }
      }
    } catch (error) {
      console.error('Failed to fetch monitoring status:', error)
      setOverallStatus('error')
    }
  }

  useEffect(() => {
    fetchMonitoringStatus()
    
    if (autoRefresh) {
      const interval = setInterval(fetchMonitoringStatus, refreshInterval)
      return () => clearInterval(interval)
    }
  }, [autoRefresh, refreshInterval])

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

  const getStatusMessage = (status) => {
    switch (status?.toLowerCase()) {
      case 'healthy':
        return 'All systems operational'
      case 'degraded':
        return 'Some systems experiencing issues'
      case 'critical':
        return 'Critical system issues detected'
      default:
        return 'System status unknown'
    }
  }

  const handleTabChange = (event, newValue) => {
    setActiveTab(newValue)
  }

  const handleRefreshAll = () => {
    fetchMonitoringStatus()
    // Trigger refresh for all child components
    window.dispatchEvent(new CustomEvent('monitoring-refresh'))
  }

  const handleExportReport = async () => {
    try {
      // In real implementation, this would generate and download a monitoring report
      const reportData = {
        timestamp: new Date().toISOString(),
        status: overallStatus,
        user: user?.username,
        // Additional report data would be gathered here
      }
      
      const blob = new Blob([JSON.stringify(reportData, null, 2)], { 
        type: 'application/json' 
      })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `monitoring-report-${new Date().toISOString().split('T')[0]}.json`
      a.click()
      URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Failed to export report:', error)
    }
  }

  const speedDialActions = [
    {
      icon: <Refresh />,
      name: 'Refresh All',
      onClick: handleRefreshAll
    },
    {
      icon: <Download />,
      name: 'Export Report',
      onClick: handleExportReport
    },
    {
      icon: <Settings />,
      name: 'Settings',
      onClick: () => console.log('Settings clicked')
    },
  ]

  const tabContent = [
    {
      label: 'System Health',
      icon: <MonitorHeart />,
      component: <SystemHealthPanel onRefresh={handleRefreshAll} />
    },
    {
      label: 'Error Tracking',
      icon: <BugReport />,
      component: <ErrorTrackingPanel />
    },
    {
      label: 'AI Agents',
      icon: <Psychology />,
      component: <AIAgentMonitor />
    }
  ]

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
    >
      <Container maxWidth="xl" sx={{ py: 3 }}>
        {/* Header */}
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
        >
          <Box sx={{ mb: 4 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
              <Box sx={{ display: 'flex', alignItems: 'center' }}>
                <Dashboard sx={{ mr: 2, fontSize: 32, color: 'primary.main' }} />
                <Typography variant="h1" sx={{ fontSize: '2.5rem', fontWeight: 700 }}>
                  System Monitoring
                </Typography>
                <Chip
                  label={overallStatus.toUpperCase()}
                  color={getStatusColor(overallStatus)}
                  sx={{ ml: 3, fontSize: '0.875rem', fontWeight: 600 }}
                />
              </Box>
              
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                {autoRefresh && (
                  <Chip
                    icon={<Refresh />}
                    label="Auto-refresh ON"
                    size="small"
                    color="info"
                    variant="outlined"
                  />
                )}
                <Tooltip title="Refresh all data">
                  <IconButton onClick={handleRefreshAll} color="primary">
                    <Refresh />
                  </IconButton>
                </Tooltip>
              </Box>
            </Box>
            
            <Typography variant="h6" color="text.secondary" sx={{ mb: 3 }}>
              {getStatusMessage(overallStatus)} • Real-time monitoring and error tracking for your AI-powered project management system
            </Typography>
          </Box>
        </motion.div>

        {/* Notifications */}
        <AnimatePresence>
          {notifications.map((notification) => (
            <motion.div
              key={notification.id}
              initial={{ opacity: 0, y: -10, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: -10, scale: 0.95 }}
              transition={{ duration: 0.3 }}
            >
              <Alert 
                severity={notification.type} 
                sx={{ mb: 2 }}
                onClose={() => setNotifications(prev => prev.filter(n => n.id !== notification.id))}
              >
                <Typography variant="body2">
                  {notification.message}
                </Typography>
              </Alert>
            </motion.div>
          ))}
        </AnimatePresence>

        {/* Status Overview Cards */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.2 }}
        >
          <Grid container spacing={3} sx={{ mb: 4 }}>
            <Grid item xs={12} sm={6} md={3}>
              <Card
                sx={{
                  background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                  color: 'white',
                }}
              >
                <CardContent sx={{ textAlign: 'center' }}>
                  <MonitorHeart sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="h6">System Health</Typography>
                  <Typography variant="body2" sx={{ opacity: 0.8 }}>
                    Monitor all system components
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card
                sx={{
                  background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
                  color: 'white',
                }}
              >
                <CardContent sx={{ textAlign: 'center' }}>
                  <BugReport sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="h6">Error Tracking</Typography>
                  <Typography variant="body2" sx={{ opacity: 0.8 }}>
                    Track and analyze errors
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card
                sx={{
                  background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
                  color: 'white',
                }}
              >
                <CardContent sx={{ textAlign: 'center' }}>
                  <Psychology sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="h6">AI Agents</Typography>
                  <Typography variant="body2" sx={{ opacity: 0.8 }}>
                    Monitor AI agent performance
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <Card
                sx={{
                  background: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
                  color: 'white',
                }}
              >
                <CardContent sx={{ textAlign: 'center' }}>
                  <Notifications sx={{ fontSize: 40, mb: 1 }} />
                  <Typography variant="h6">Alerts</Typography>
                  <Typography variant="body2" sx={{ opacity: 0.8 }}>
                    {notifications.length} active notifications
                  </Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>
        </motion.div>

        {/* Main Content Tabs */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.4 }}
        >
          <Card>
            <Box sx={{ borderBottom: 1, borderColor: 'divider' }}>
              <Tabs
                value={activeTab}
                onChange={handleTabChange}
                variant="fullWidth"
                sx={{ 
                  '& .MuiTab-root': { 
                    fontSize: '1rem',
                    fontWeight: 600,
                    minHeight: 64,
                  }
                }}
              >
                {tabContent.map((tab, index) => (
                  <Tab
                    key={index}
                    icon={tab.icon}
                    label={tab.label}
                    iconPosition="start"
                  />
                ))}
              </Tabs>
            </Box>
            
            <Box sx={{ p: 0 }}>
              <AnimatePresence mode="wait">
                <motion.div
                  key={activeTab}
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: -20 }}
                  transition={{ duration: 0.3 }}
                >
                  <Fade in timeout={300}>
                    <Box sx={{ p: 3 }}>
                      {tabContent[activeTab].component}
                    </Box>
                  </Fade>
                </motion.div>
              </AnimatePresence>
            </Box>
          </Card>
        </motion.div>

        {/* Floating Action Button */}
        <SpeedDial
          ariaLabel="Monitoring actions"
          sx={{ position: 'fixed', bottom: 32, right: 32 }}
          icon={<SpeedDialIcon />}
        >
          {speedDialActions.map((action) => (
            <SpeedDialAction
              key={action.name}
              icon={action.icon}
              tooltipTitle={action.name}
              onClick={action.onClick}
            />
          ))}
        </SpeedDial>
      </Container>
    </motion.div>
  )
}

export default MonitoringDashboard