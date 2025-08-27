import React, { useEffect, useState } from 'react'
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  Button,
  Chip,
  LinearProgress,
  Avatar,
  IconButton,
  Fab,
  Dialog,
} from '@mui/material'
import {
  Add,
  TrendingUp,
  Warning,
  Psychology,
  Speed,
  EmojiEvents,
  Timeline,
  Groups,
  PlayArrow,
  Refresh,
} from '@mui/icons-material'
import { useSelector, useDispatch } from 'react-redux'
import { motion } from 'framer-motion'
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

import { fetchProjects } from '../../store/slices/projectsSlice'
import { fetchUserAchievements } from '../../store/slices/gamificationSlice'
import ProjectCreationDialog from '../Projects/ProjectCreationDialog'
import AIInsightsPanel from '../AI/AIInsightsPanel'
import GameifiedStats from '../Gamification/GameifiedStats'

const Dashboard = () => {
  const dispatch = useDispatch()
  const { projects, isLoading } = useSelector((state) => state.projects)
  const { user } = useSelector((state) => state.app)
  const { userPoints, userLevel, achievements, recentGains } = useSelector((state) => state.gamification)
  const { isConnected, realtimeUpdates } = useSelector((state) => state.ai)

  const [createProjectOpen, setCreateProjectOpen] = useState(false)

  useEffect(() => {
    dispatch(fetchProjects())
    if (user) {
      dispatch(fetchUserAchievements(user.id))
    }
  }, [dispatch, user])

  // Calculate dashboard stats
  const stats = {
    totalProjects: projects.length,
    activeProjects: projects.filter(p => p.status === 'active').length,
    completedProjects: projects.filter(p => p.status === 'completed').length,
    averageHealth: projects.length > 0 
      ? (projects.reduce((sum, p) => sum + p.health_score, 0) / projects.length * 100)
      : 0,
    totalPoints: userPoints,
    level: userLevel,
    riskyProjects: projects.filter(p => p.bottleneck_risk > 0.6).length,
  }

  // Project health distribution data
  const healthData = [
    { name: 'Excellent', value: projects.filter(p => p.health_score > 0.8).length, color: '#4caf50' },
    { name: 'Good', value: projects.filter(p => p.health_score > 0.6 && p.health_score <= 0.8).length, color: '#2196f3' },
    { name: 'At Risk', value: projects.filter(p => p.health_score > 0.4 && p.health_score <= 0.6).length, color: '#ff9800' },
    { name: 'Critical', value: projects.filter(p => p.health_score <= 0.4).length, color: '#f44336' },
  ]

  // Recent activity data for chart
  const activityData = recentGains.slice(0, 7).reverse().map((gain, index) => ({
    day: `Day ${index + 1}`,
    points: gain.points,
    activities: 1,
  }))

  return (
    <Box>
      {/* Header */}
      <motion.div
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5 }}
      >
        <Box sx={{ mb: 4 }}>
          <Typography variant="h1" sx={{ mb: 1 }}>
            Mission Control
          </Typography>
          <Typography variant="h6" color="text.secondary" sx={{ mb: 2 }}>
            Welcome back, Commander {user?.full_name}! Your AI agents are standing by.
          </Typography>
          
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, flexWrap: 'wrap' }}>
            <Chip 
              icon={<Psychology />}
              label={isConnected ? "AI Agents Online" : "AI Agents Offline"}
              color={isConnected ? "success" : "error"}
              variant="outlined"
            />
            <Chip 
              icon={<Speed />}
              label={`Level ${userLevel} Commander`}
              color="primary"
            />
            <Chip 
              icon={<EmojiEvents />}
              label={`${achievements.length} Achievements`}
              color="secondary"
            />
          </Box>
        </Box>
      </motion.div>

      {/* Stats Grid */}
      <Grid container spacing={3} sx={{ mb: 4 }}>
        <Grid item xs={12} md={3}>
          <motion.div whileHover={{ scale: 1.02 }} transition={{ type: "spring", stiffness: 300 }}>
            <Card sx={{ 
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 50%)',
              color: 'white',
              position: 'relative',
              overflow: 'hidden'
            }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Box>
                    <Typography variant="h4" sx={{ fontWeight: 700 }}>
                      {stats.activeProjects}
                    </Typography>
                    <Typography variant="body2">
                      Active Missions
                    </Typography>
                  </Box>
                  <PlayArrow sx={{ fontSize: 48, opacity: 0.7 }} />
                </Box>
                <LinearProgress 
                  variant="determinate" 
                  value={(stats.activeProjects / Math.max(stats.totalProjects, 1)) * 100} 
                  sx={{ mt: 1, bgcolor: 'rgba(255,255,255,0.3)' }}
                />
                <Box sx={{ 
                  position: 'absolute', 
                  top: -50, 
                  right: -50, 
                  width: 100, 
                  height: 100, 
                  borderRadius: '50%', 
                  bgcolor: 'rgba(255,255,255,0.1)' 
                }} />
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        <Grid item xs={12} md={3}>
          <motion.div whileHover={{ scale: 1.02 }} transition={{ type: "spring", stiffness: 300 }}>
            <Card sx={{ 
              background: 'linear-gradient(135deg, #4caf50 0%, #45a049 100%)',
              color: 'white' 
            }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Box>
                    <Typography variant="h4" sx={{ fontWeight: 700 }}>
                      {Math.round(stats.averageHealth)}%
                    </Typography>
                    <Typography variant="body2">
                      Fleet Health
                    </Typography>
                  </Box>
                  <TrendingUp sx={{ fontSize: 48, opacity: 0.7 }} />
                </Box>
                <LinearProgress 
                  variant="determinate" 
                  value={stats.averageHealth} 
                  sx={{ mt: 1, bgcolor: 'rgba(255,255,255,0.3)' }}
                />
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        <Grid item xs={12} md={3}>
          <motion.div whileHover={{ scale: 1.02 }} transition={{ type: "spring", stiffness: 300 }}>
            <Card sx={{ 
              background: 'linear-gradient(135deg, #ff9800 0%, #f57c00 100%)',
              color: 'white' 
            }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Box>
                    <Typography variant="h4" sx={{ fontWeight: 700 }}>
                      {stats.riskyProjects}
                    </Typography>
                    <Typography variant="body2">
                      Risk Alerts
                    </Typography>
                  </Box>
                  <Warning sx={{ fontSize: 48, opacity: 0.7 }} />
                </Box>
                {stats.riskyProjects > 0 && (
                  <Typography variant="caption" sx={{ mt: 1, display: 'block' }}>
                    Requires immediate attention
                  </Typography>
                )}
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        <Grid item xs={12} md={3}>
          <motion.div whileHover={{ scale: 1.02 }} transition={{ type: "spring", stiffness: 300 }}>
            <Card sx={{ 
              background: 'linear-gradient(135deg, #9c27b0 0%, #673ab7 100%)',
              color: 'white' 
            }}>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                  <Box>
                    <Typography variant="h4" sx={{ fontWeight: 700 }}>
                      {stats.totalPoints}
                    </Typography>
                    <Typography variant="body2">
                      Command Points
                    </Typography>
                  </Box>
                  <EmojiEvents sx={{ fontSize: 48, opacity: 0.7 }} />
                </Box>
                <Typography variant="caption" sx={{ mt: 1, display: 'block' }}>
                  Next level: {((userLevel * 100) - userPoints)} XP
                </Typography>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>
      </Grid>

      {/* Main Content Grid */}
      <Grid container spacing={3}>
        {/* Project Health Overview */}
        <Grid item xs={12} md={6}>
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.2 }}
          >
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
                  <Typography variant="h6">Fleet Health Distribution</Typography>
                  <IconButton size="small">
                    <Refresh />
                  </IconButton>
                </Box>
                
                <Box sx={{ height: 300 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie
                        data={healthData}
                        cx="50%"
                        cy="50%"
                        innerRadius={60}
                        outerRadius={100}
                        paddingAngle={5}
                        dataKey="value"
                      >
                        {healthData.map((entry, index) => (
                          <Cell key={`cell-${index}`} fill={entry.color} />
                        ))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </Box>
                
                <Box sx={{ display: 'flex', justifyContent: 'center', flexWrap: 'wrap', gap: 1, mt: 2 }}>
                  {healthData.map((item) => (
                    <Chip
                      key={item.name}
                      label={`${item.name}: ${item.value}`}
                      size="small"
                      sx={{ 
                        bgcolor: item.color,
                        color: 'white',
                        '& .MuiChip-label': { fontWeight: 600 }
                      }}
                    />
                  ))}
                </Box>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Activity Timeline */}
        <Grid item xs={12} md={6}>
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5, delay: 0.3 }}
          >
            <Card>
              <CardContent>
                <Typography variant="h6" sx={{ mb: 2 }}>
                  Command Activity
                </Typography>
                
                <Box sx={{ height: 300 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={activityData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
                      <XAxis dataKey="day" />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="points" fill="#667eea" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </Box>
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Active Projects */}
        <Grid item xs={12} md={8}>
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.5, delay: 0.4 }}
          >
            <Card>
              <CardContent>
                <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 2 }}>
                  <Typography variant="h6">Active Missions</Typography>
                  <Button
                    variant="contained"
                    startIcon={<Add />}
                    onClick={() => setCreateProjectOpen(true)}
                    sx={{ borderRadius: 3 }}
                  >
                    New Mission
                  </Button>
                </Box>

                {projects.length === 0 ? (
                  <Box sx={{ textAlign: 'center', py: 6 }}>
                    <Typography variant="h6" color="text.secondary" sx={{ mb: 2 }}>
                      No active missions
                    </Typography>
                    <Typography variant="body2" color="text.secondary" sx={{ mb: 3 }}>
                      Start your first project to begin your command journey
                    </Typography>
                    <Button
                      variant="contained"
                      size="large"
                      startIcon={<Add />}
                      onClick={() => setCreateProjectOpen(true)}
                    >
                      Launch First Mission
                    </Button>
                  </Box>
                ) : (
                  <Grid container spacing={2}>
                    {projects.slice(0, 4).map((project, index) => (
                      <Grid item xs={12} sm={6} key={project.id}>
                        <motion.div
                          initial={{ opacity: 0, y: 20 }}
                          animate={{ opacity: 1, y: 0 }}
                          transition={{ duration: 0.3, delay: index * 0.1 }}
                        >
                          <Card 
                            sx={{ 
                              cursor: 'pointer',
                              transition: 'transform 0.2s',
                              '&:hover': {
                                transform: 'translateY(-4px)',
                                boxShadow: '0 8px 25px rgba(102, 126, 234, 0.15)',
                              }
                            }}
                            onClick={() => window.location.href = `/projects/${project.id}`}
                          >
                            <CardContent>
                              <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
                                <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                                  {project.name}
                                </Typography>
                                <Chip 
                                  label={project.status} 
                                  size="small"
                                  color={project.status === 'active' ? 'success' : 'default'}
                                />
                              </Box>
                              
                              <Box sx={{ mb: 2 }}>
                                <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 1 }}>
                                  <Typography variant="caption">Health Score</Typography>
                                  <Typography variant="caption">
                                    {Math.round(project.health_score * 100)}%
                                  </Typography>
                                </Box>
                                <LinearProgress
                                  variant="determinate"
                                  value={project.health_score * 100}
                                  color={project.health_score > 0.7 ? 'success' : project.health_score > 0.4 ? 'warning' : 'error'}
                                  sx={{ height: 8, borderRadius: 4 }}
                                />
                              </Box>

                              <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                                <Box sx={{ display: 'flex', gap: 1 }}>
                                  <Chip 
                                    label={`${Math.round(project.completion_rate * 100)}% Complete`}
                                    size="small"
                                    variant="outlined"
                                  />
                                  {project.bottleneck_risk > 0.6 && (
                                    <Chip 
                                      label="Risk Alert"
                                      size="small"
                                      color="warning"
                                    />
                                  )}
                                </Box>
                                <Typography variant="caption" color="text.secondary">
                                  {project.total_points} XP
                                </Typography>
                              </Box>
                            </CardContent>
                          </Card>
                        </motion.div>
                      </Grid>
                    ))}
                  </Grid>
                )}
              </CardContent>
            </Card>
          </motion.div>
        </Grid>

        {/* Gamified Stats Panel */}
        <Grid item xs={12} md={4}>
          <GameifiedStats />
        </Grid>

        {/* AI Insights */}
        <Grid item xs={12}>
          <AIInsightsPanel />
        </Grid>
      </Grid>

      {/* Floating Action Button */}
      <Fab
        color="primary"
        aria-label="add"
        sx={{
          position: 'fixed',
          bottom: 32,
          right: 32,
          background: 'linear-gradient(45deg, #667eea, #764ba2)',
          '&:hover': {
            background: 'linear-gradient(45deg, #5a6fd8, #6940a0)',
          }
        }}
        onClick={() => setCreateProjectOpen(true)}
      >
        <Add />
      </Fab>

      {/* Project Creation Dialog */}
      <ProjectCreationDialog
        open={createProjectOpen}
        onClose={() => setCreateProjectOpen(false)}
      />
    </Box>
  )
}

export default Dashboard