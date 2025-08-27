import React, { useState } from 'react'
import {
  Card,
  CardContent,
  Typography,
  Box,
  Chip,
  Button,
  Alert,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  LinearProgress,
  IconButton,
} from '@mui/material'
import {
  Psychology,
  ExpandMore,
  Warning,
  TrendingUp,
  Lightbulb,
  Speed,
  Refresh,
  AutoFixHigh,
  Analytics,
  SmartToy,
} from '@mui/icons-material'
import { useSelector, useDispatch } from 'react-redux'
import { motion, AnimatePresence } from 'framer-motion'

const AIInsightsPanel = () => {
  const dispatch = useDispatch()
  const { isConnected, predictions, suggestions, realtimeUpdates } = useSelector((state) => state.ai)
  const { projects } = useSelector((state) => state.projects)
  const [expandedPanel, setExpandedPanel] = useState('predictions')

  const handlePanelChange = (panel) => (event, isExpanded) => {
    setExpandedPanel(isExpanded ? panel : false)
  }

  // Mock AI insights for demonstration
  const mockInsights = {
    predictions: [
      {
        id: 1,
        type: 'bottleneck_risk',
        project: 'Website Redesign',
        task: 'Frontend Development',
        probability: 0.75,
        impact: 'high',
        message: 'High probability of bottleneck due to dependency chain and resource constraints',
        suggestions: ['Reallocate senior developer', 'Break down into smaller tasks', 'Consider parallel development']
      },
      {
        id: 2,
        type: 'deadline_risk',
        project: 'Mobile App',
        task: 'Backend API',
        probability: 0.45,
        impact: 'medium',
        message: 'Moderate risk of deadline slip due to external API integration delays',
        suggestions: ['Prepare fallback integration plan', 'Schedule buffer time']
      }
    ],
    optimizations: [
      {
        id: 1,
        type: 'resource_reallocation',
        title: 'Optimize Team Distribution',
        description: 'Rebalance workload across team members for 23% efficiency gain',
        impact_score: 0.85,
        effort: 'low',
        actions: ['Move 2 tasks from Alice to Bob', 'Reassign UI design tasks to Charlie']
      },
      {
        id: 2,
        type: 'timeline_adjustment',
        title: 'Parallel Task Execution',
        description: 'Identify 5 tasks that can run in parallel, reducing timeline by 8 days',
        impact_score: 0.72,
        effort: 'medium',
        actions: ['Update dependency mapping', 'Coordinate team schedules']
      }
    ],
    insights: [
      'Your team completes tasks 15% faster on Tuesdays and Wednesdays',
      'Projects with daily standups show 28% lower bottleneck risk',
      'Tasks estimated under 4 hours have 95% on-time completion rate'
    ]
  }

  const getPriorityColor = (probability) => {
    if (probability > 0.7) return 'error'
    if (probability > 0.5) return 'warning'
    return 'info'
  }

  const getImpactIcon = (impact) => {
    switch (impact) {
      case 'high': return <Warning color="error" />
      case 'medium': return <TrendingUp color="warning" />
      case 'low': return <Lightbulb color="info" />
      default: return <Analytics />
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.6 }}
    >
      <Card>
        <CardContent>
          <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 3 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
              <SmartToy color="primary" />
              <Typography variant="h6">
                AI Command Intelligence
              </Typography>
              <Chip 
                label={isConnected ? "Active" : "Offline"}
                color={isConnected ? "success" : "error"}
                size="small"
                icon={<Psychology />}
              />
            </Box>
            
            <Box sx={{ display: 'flex', gap: 1 }}>
              <IconButton size="small" onClick={() => {}}>
                <Refresh />
              </IconButton>
              <Button
                variant="outlined"
                size="small"
                startIcon={<AutoFixHigh />}
                sx={{ borderRadius: 3 }}
              >
                Auto-optimize
              </Button>
            </Box>
          </Box>

          {/* Connection Status */}
          {!isConnected && (
            <Alert severity="warning" sx={{ mb: 3 }}>
              AI agents are offline. Predictions and real-time optimizations are unavailable.
            </Alert>
          )}

          {/* Recent Real-time Updates */}
          {realtimeUpdates.length > 0 && (
            <Box sx={{ mb: 3 }}>
              <Typography variant="subtitle2" color="primary" sx={{ mb: 1 }}>
                Live Intelligence Feed
              </Typography>
              <Box sx={{ maxHeight: 100, overflow: 'auto' }}>
                <AnimatePresence>
                  {realtimeUpdates.slice(0, 3).map((update) => (
                    <motion.div
                      key={update.id}
                      initial={{ opacity: 0, x: -20 }}
                      animate={{ opacity: 1, x: 0 }}
                      exit={{ opacity: 0, x: 20 }}
                      transition={{ duration: 0.3 }}
                    >
                      <Alert 
                        severity="info" 
                        sx={{ 
                          mb: 1, 
                          py: 0,
                          '& .MuiAlert-message': { fontSize: '0.85rem' }
                        }}
                      >
                        {update.type}: {JSON.stringify(update.data).substring(0, 50)}...
                      </Alert>
                    </motion.div>
                  ))}
                </AnimatePresence>
              </Box>
            </Box>
          )}

          {/* AI Predictions */}
          <Accordion 
            expanded={expandedPanel === 'predictions'} 
            onChange={handlePanelChange('predictions')}
            sx={{ mb: 2, bgcolor: 'transparent', boxShadow: 'none', border: '1px solid rgba(255,255,255,0.1)' }}
          >
            <AccordionSummary expandIcon={<ExpandMore />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, width: '100%' }}>
                <Warning color="warning" />
                <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                  Risk Predictions
                </Typography>
                <Chip 
                  label={`${mockInsights.predictions.length} alerts`}
                  size="small"
                  color="warning"
                />
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <List dense>
                {mockInsights.predictions.map((prediction) => (
                  <motion.div
                    key={prediction.id}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3 }}
                  >
                    <ListItem sx={{ bgcolor: 'rgba(255, 152, 0, 0.05)', borderRadius: 2, mb: 1 }}>
                      <ListItemIcon>
                        {getImpactIcon(prediction.impact)}
                      </ListItemIcon>
                      <ListItemText
                        primary={
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                            <Typography variant="subtitle2">
                              {prediction.project} - {prediction.task}
                            </Typography>
                            <Chip 
                              label={`${Math.round(prediction.probability * 100)}% risk`}
                              size="small"
                              color={getPriorityColor(prediction.probability)}
                            />
                          </Box>
                        }
                        secondary={
                          <Box>
                            <Typography variant="body2" sx={{ mb: 1 }}>
                              {prediction.message}
                            </Typography>
                            <Typography variant="caption" color="primary">
                              Suggestions: {prediction.suggestions.join(' • ')}
                            </Typography>
                          </Box>
                        }
                      />
                    </ListItem>
                  </motion.div>
                ))}
              </List>
            </AccordionDetails>
          </Accordion>

          {/* Optimization Suggestions */}
          <Accordion 
            expanded={expandedPanel === 'optimizations'} 
            onChange={handlePanelChange('optimizations')}
            sx={{ mb: 2, bgcolor: 'transparent', boxShadow: 'none', border: '1px solid rgba(255,255,255,0.1)' }}
          >
            <AccordionSummary expandIcon={<ExpandMore />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, width: '100%' }}>
                <AutoFixHigh color="primary" />
                <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                  Optimization Opportunities
                </Typography>
                <Chip 
                  label={`${mockInsights.optimizations.length} suggestions`}
                  size="small"
                  color="primary"
                />
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <List dense>
                {mockInsights.optimizations.map((optimization) => (
                  <motion.div
                    key={optimization.id}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3 }}
                  >
                    <ListItem sx={{ bgcolor: 'rgba(102, 126, 234, 0.05)', borderRadius: 2, mb: 1 }}>
                      <ListItemIcon>
                        <Speed color="primary" />
                      </ListItemIcon>
                      <ListItemText
                        primary={
                          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                            <Typography variant="subtitle2">
                              {optimization.title}
                            </Typography>
                            <Chip 
                              label={`${Math.round(optimization.impact_score * 100)}% impact`}
                              size="small"
                              color="success"
                            />
                            <Chip 
                              label={`${optimization.effort} effort`}
                              size="small"
                              variant="outlined"
                            />
                          </Box>
                        }
                        secondary={
                          <Box>
                            <Typography variant="body2" sx={{ mb: 1 }}>
                              {optimization.description}
                            </Typography>
                            <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 1 }}>
                              <Typography variant="caption">Impact:</Typography>
                              <LinearProgress
                                variant="determinate"
                                value={optimization.impact_score * 100}
                                sx={{ flex: 1, height: 4, borderRadius: 2 }}
                                color="success"
                              />
                            </Box>
                            <Typography variant="caption" color="text.secondary">
                              Actions: {optimization.actions.join(' • ')}
                            </Typography>
                          </Box>
                        }
                      />
                    </ListItem>
                  </motion.div>
                ))}
              </List>
            </AccordionDetails>
          </Accordion>

          {/* AI Insights */}
          <Accordion 
            expanded={expandedPanel === 'insights'} 
            onChange={handlePanelChange('insights')}
            sx={{ bgcolor: 'transparent', boxShadow: 'none', border: '1px solid rgba(255,255,255,0.1)' }}
          >
            <AccordionSummary expandIcon={<ExpandMore />}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 2 }}>
                <Analytics color="secondary" />
                <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                  Strategic Insights
                </Typography>
                <Chip 
                  label="Learning"
                  size="small"
                  color="secondary"
                />
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <List dense>
                {mockInsights.insights.map((insight, index) => (
                  <motion.div
                    key={index}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ duration: 0.3, delay: index * 0.1 }}
                  >
                    <ListItem>
                      <ListItemIcon>
                        <Lightbulb color="secondary" />
                      </ListItemIcon>
                      <ListItemText
                        primary={insight}
                        primaryTypographyProps={{
                          variant: 'body2',
                          color: 'text.primary'
                        }}
                      />
                    </ListItem>
                  </motion.div>
                ))}
              </List>
            </AccordionDetails>
          </Accordion>
        </CardContent>
      </Card>
    </motion.div>
  )
}

export default AIInsightsPanel