import React from 'react'
import {
  Card,
  CardContent,
  Typography,
  Box,
  LinearProgress,
  Chip,
  Avatar,
  List,
  ListItem,
  ListItemAvatar,
  ListItemText,
  Divider,
} from '@mui/material'
import {
  EmojiEvents,
  TrendingUp,
  Speed,
  Star,
  Military,
  LocalFireDepartment,
} from '@mui/icons-material'
import { useSelector } from 'react-redux'
import { motion, AnimatePresence } from 'framer-motion'

const GameifiedStats = () => {
  const { userPoints, userLevel, recentGains, streakCount } = useSelector((state) => state.gamification)
  const { user } = useSelector((state) => state.app)

  // Calculate progress to next level
  const currentLevelPoints = (userLevel - 1) * 100
  const nextLevelPoints = userLevel * 100
  const progressToNext = ((userPoints - currentLevelPoints) / (nextLevelPoints - currentLevelPoints)) * 100

  // Sample achievements/badges
  const recentBadges = [
    { icon: '🎯', name: 'Task Master', description: 'Completed 10 tasks', rarity: 'common' },
    { icon: '⚡', name: 'Speed Demon', description: 'Early completion streak', rarity: 'rare' },
    { icon: '🏆', name: 'Team Leader', description: 'Led successful project', rarity: 'epic' },
  ]

  const getRarityColor = (rarity) => {
    switch (rarity) {
      case 'common': return '#4caf50'
      case 'rare': return '#2196f3'
      case 'epic': return '#9c27b0'
      case 'legendary': return '#ff9800'
      default: return '#757575'
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.5 }}
    >
      <Card>
        <CardContent>
          <Typography variant="h6" sx={{ mb: 3, display: 'flex', alignItems: 'center', gap: 1 }}>
            <EmojiEvents color="primary" />
            Command Profile
          </Typography>

          {/* Level Progress */}
          <Box sx={{ mb: 4 }}>
            <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 1 }}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                <Military color="primary" />
                <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                  Level {userLevel} Commander
                </Typography>
              </Box>
              <Chip 
                label={`${userPoints} XP`}
                color="primary"
                size="small"
                sx={{ fontWeight: 'bold' }}
              />
            </Box>
            
            <LinearProgress
              variant="determinate"
              value={progressToNext}
              sx={{
                height: 12,
                borderRadius: 6,
                bgcolor: 'rgba(102, 126, 234, 0.1)',
                '& .MuiLinearProgress-bar': {
                  background: 'linear-gradient(45deg, #667eea, #764ba2)',
                  borderRadius: 6,
                },
              }}
            />
            
            <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
              {nextLevelPoints - userPoints} XP to Level {userLevel + 1}
            </Typography>
          </Box>

          {/* Stats Grid */}
          <Box sx={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 2, mb: 4 }}>
            <motion.div whileHover={{ scale: 1.05 }}>
              <Box sx={{ 
                p: 2, 
                bgcolor: 'rgba(76, 175, 80, 0.1)', 
                borderRadius: 2,
                border: '1px solid rgba(76, 175, 80, 0.2)',
                textAlign: 'center'
              }}>
                <TrendingUp sx={{ color: 'success.main', mb: 1 }} />
                <Typography variant="h6" sx={{ fontWeight: 700, color: 'success.main' }}>
                  {streakCount || 3}
                </Typography>
                <Typography variant="caption">
                  Day Streak
                </Typography>
              </Box>
            </motion.div>

            <motion.div whileHover={{ scale: 1.05 }}>
              <Box sx={{ 
                p: 2, 
                bgcolor: 'rgba(255, 152, 0, 0.1)', 
                borderRadius: 2,
                border: '1px solid rgba(255, 152, 0, 0.2)',
                textAlign: 'center'
              }}>
                <LocalFireDepartment sx={{ color: 'warning.main', mb: 1 }} />
                <Typography variant="h6" sx={{ fontWeight: 700, color: 'warning.main' }}>
                  {Math.floor(userPoints / 10)}
                </Typography>
                <Typography variant="caption">
                  Completed
                </Typography>
              </Box>
            </motion.div>
          </Box>

          <Divider sx={{ my: 3 }} />

          {/* Recent Badges */}
          <Typography variant="subtitle1" sx={{ mb: 2, fontWeight: 600 }}>
            Recent Achievements
          </Typography>
          
          <List dense sx={{ p: 0 }}>
            <AnimatePresence>
              {recentBadges.map((badge, index) => (
                <motion.div
                  key={badge.name}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  transition={{ duration: 0.3, delay: index * 0.1 }}
                >
                  <ListItem 
                    sx={{ 
                      px: 0,
                      py: 1,
                      '&:hover': {
                        bgcolor: 'rgba(255, 255, 255, 0.05)',
                        borderRadius: 1,
                      }
                    }}
                  >
                    <ListItemAvatar>
                      <Avatar 
                        sx={{ 
                          width: 32, 
                          height: 32,
                          bgcolor: getRarityColor(badge.rarity),
                          fontSize: '1rem'
                        }}
                      >
                        {badge.icon}
                      </Avatar>
                    </ListItemAvatar>
                    <ListItemText
                      primary={
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
                          <Typography variant="subtitle2">
                            {badge.name}
                          </Typography>
                          <Chip 
                            label={badge.rarity}
                            size="small"
                            sx={{ 
                              height: 18,
                              fontSize: '0.7rem',
                              bgcolor: getRarityColor(badge.rarity),
                              color: 'white',
                              textTransform: 'capitalize'
                            }}
                          />
                        </Box>
                      }
                      secondary={badge.description}
                      secondaryTypographyProps={{
                        variant: 'caption',
                        color: 'text.secondary'
                      }}
                    />
                  </ListItem>
                </motion.div>
              ))}
            </AnimatePresence>
          </List>

          <Divider sx={{ my: 3 }} />

          {/* Recent Activity */}
          <Typography variant="subtitle1" sx={{ mb: 2, fontWeight: 600 }}>
            Recent Activity
          </Typography>
          
          <List dense sx={{ p: 0 }}>
            <AnimatePresence>
              {recentGains.slice(0, 3).map((gain) => (
                <motion.div
                  key={gain.id}
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: 20 }}
                  transition={{ duration: 0.3 }}
                >
                  <ListItem sx={{ px: 0, py: 1 }}>
                    <ListItemAvatar>
                      <Avatar sx={{ width: 24, height: 24, bgcolor: 'primary.main', fontSize: '0.8rem' }}>
                        {gain.badge?.icon || '+'}
                      </Avatar>
                    </ListItemAvatar>
                    <ListItemText
                      primary={gain.reason}
                      secondary={new Date(gain.timestamp).toLocaleTimeString()}
                      primaryTypographyProps={{
                        variant: 'caption',
                        color: 'text.primary'
                      }}
                      secondaryTypographyProps={{
                        variant: 'caption',
                        color: 'text.secondary'
                      }}
                    />
                    {gain.points > 0 && (
                      <Chip 
                        label={`+${gain.points}`}
                        size="small"
                        color="success"
                        sx={{ height: 20, fontSize: '0.7rem' }}
                      />
                    )}
                  </ListItem>
                </motion.div>
              ))}
            </AnimatePresence>
          </List>
        </CardContent>
      </Card>
    </motion.div>
  )
}

export default GameifiedStats