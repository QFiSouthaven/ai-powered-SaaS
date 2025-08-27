import React from 'react'
import {
  Drawer,
  Typography,
  Box,
  List,
  ListItem,
  ListItemAvatar,
  ListItemText,
  Avatar,
  Chip,
  IconButton,
  Divider,
  Button,
} from '@mui/material'
import {
  Close,
  Notifications,
  CheckCircle,
  Warning,
  Info,
  Error,
  EmojiEvents,
  Psychology,
  Speed,
  Clear,
} from '@mui/icons-material'
import { useSelector, useDispatch } from 'react-redux'
import { motion, AnimatePresence } from 'framer-motion'
import { removeNotification } from '../../store/slices/appSlice'
import { clearRecentGains } from '../../store/slices/gamificationSlice'

const NotificationPanel = ({ open, onClose }) => {
  const dispatch = useDispatch()
  const { notifications } = useSelector((state) => state.app)
  const { recentGains } = useSelector((state) => state.gamification)
  const { realtimeUpdates } = useSelector((state) => state.ai)

  const getNotificationIcon = (type) => {
    switch (type) {
      case 'success': return <CheckCircle color="success" />
      case 'warning': return <Warning color="warning" />
      case 'error': return <Error color="error" />
      case 'achievement': return <EmojiEvents color="primary" />
      case 'ai_insight': return <Psychology color="secondary" />
      default: return <Info color="info" />
    }
  }

  const getNotificationColor = (type) => {
    switch (type) {
      case 'success': return 'success.main'
      case 'warning': return 'warning.main'
      case 'error': return 'error.main'
      case 'achievement': return 'primary.main'
      case 'ai_insight': return 'secondary.main'
      default: return 'info.main'
    }
  }

  const handleClearAll = () => {
    notifications.forEach(notification => {
      dispatch(removeNotification(notification.id))
    })
    dispatch(clearRecentGains())
  }

  // Combine all notifications
  const allNotifications = [
    ...notifications.map(n => ({ ...n, category: 'system' })),
    ...recentGains.map(gain => ({
      id: `gain-${gain.id}`,
      type: 'achievement',
      message: gain.reason,
      timestamp: gain.timestamp,
      badge: gain.badge,
      points: gain.points,
      category: 'gamification'
    })),
    ...realtimeUpdates.slice(0, 5).map(update => ({
      id: `update-${update.id}`,
      type: 'ai_insight',
      message: `AI Update: ${update.type}`,
      timestamp: update.timestamp,
      data: update.data,
      category: 'ai'
    }))
  ].sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))

  return (
    <Drawer
      anchor="right"
      open={open}
      onClose={onClose}
      sx={{
        '& .MuiDrawer-paper': {
          width: 400,
          bgcolor: 'background.default',
          borderLeft: '1px solid rgba(255, 255, 255, 0.1)',
        },
      }}
    >
      <Box sx={{ p: 3 }}>
        {/* Header */}
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', mb: 3 }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Notifications color="primary" />
            <Typography variant="h6">
              Command Center
            </Typography>
          </Box>
          <Box sx={{ display: 'flex', gap: 1 }}>
            {allNotifications.length > 0 && (
              <Button
                size="small"
                variant="outlined"
                startIcon={<Clear />}
                onClick={handleClearAll}
                sx={{ borderRadius: 2 }}
              >
                Clear All
              </Button>
            )}
            <IconButton onClick={onClose}>
              <Close />
            </IconButton>
          </Box>
        </Box>

        {/* Notification Count */}
        <Box sx={{ display: 'flex', gap: 1, mb: 3 }}>
          <Chip 
            label={`${notifications.length} System`}
            size="small" 
            color="primary"
          />
          <Chip 
            label={`${recentGains.length} Achievements`}
            size="small"
            color="success"
          />
          <Chip 
            label={`${realtimeUpdates.length} AI Updates`}
            size="small"
            color="secondary"
          />
        </Box>

        {/* Notifications List */}
        {allNotifications.length === 0 ? (
          <Box sx={{ textAlign: 'center', py: 6 }}>
            <Notifications sx={{ fontSize: 64, color: 'text.secondary', mb: 2 }} />
            <Typography variant="h6" color="text.secondary">
              All clear, Commander!
            </Typography>
            <Typography variant="body2" color="text.secondary">
              No new notifications or updates
            </Typography>
          </Box>
        ) : (
          <List sx={{ p: 0 }}>
            <AnimatePresence>
              {allNotifications.map((notification) => (
                <motion.div
                  key={notification.id}
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: -20 }}
                  transition={{ duration: 0.3 }}
                >
                  <ListItem
                    sx={{
                      bgcolor: `rgba(${notification.category === 'gamification' ? '76, 175, 80' : notification.category === 'ai' ? '156, 39, 176' : '102, 126, 234'}, 0.05)`,
                      borderRadius: 2,
                      mb: 1,
                      border: '1px solid rgba(255, 255, 255, 0.1)',
                      '&:hover': {
                        bgcolor: `rgba(${notification.category === 'gamification' ? '76, 175, 80' : notification.category === 'ai' ? '156, 39, 176' : '102, 126, 234'}, 0.1)`,
                      }
                    }}
                  >
                    <ListItemAvatar>
                      <Avatar 
                        sx={{ 
                          bgcolor: getNotificationColor(notification.type),
                          width: 36,
                          height: 36
                        }}
                      >
                        {notification.badge?.icon || getNotificationIcon(notification.type)}
                      </Avatar>
                    </ListItemAvatar>
                    
                    <ListItemText
                      primary={
                        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 0.5 }}>
                          <Typography variant="subtitle2">
                            {notification.message}
                          </Typography>
                          {notification.points && (
                            <Chip 
                              label={`+${notification.points} XP`}
                              size="small"
                              color="success"
                              sx={{ height: 20, fontSize: '0.7rem' }}
                            />
                          )}
                        </Box>
                      }
                      secondary={
                        <Box>
                          <Typography variant="caption" color="text.secondary">
                            {new Date(notification.timestamp).toLocaleString()}
                          </Typography>
                          {notification.badge && (
                            <Typography variant="caption" sx={{ display: 'block', color: 'primary.main' }}>
                              Badge: {notification.badge.name}
                            </Typography>
                          )}
                          {notification.action && (
                            <Button
                              size="small"
                              variant="text"
                              onClick={notification.action.onClick}
                              sx={{ mt: 0.5, p: 0, minWidth: 'auto' }}
                            >
                              {notification.action.label}
                            </Button>
                          )}
                        </Box>
                      }
                    />
                    
                    <IconButton
                      size="small"
                      onClick={() => dispatch(removeNotification(notification.id))}
                      sx={{ alignSelf: 'flex-start' }}
                    >
                      <Close fontSize="small" />
                    </IconButton>
                  </ListItem>
                </motion.div>
              ))}
            </AnimatePresence>
          </List>
        )}
      </Box>
    </Drawer>
  )
}

export default NotificationPanel