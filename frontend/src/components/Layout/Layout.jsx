import React, { useState } from 'react'
import {
  Box,
  AppBar,
  Toolbar,
  Typography,
  IconButton,
  Drawer,
  List,
  ListItem,
  ListItemIcon,
  ListItemText,
  Avatar,
  Badge,
  Menu,
  MenuItem,
  Chip,
} from '@mui/material'
import {
  Menu as MenuIcon,
  Dashboard,
  Assignment,
  Analytics,
  EmojiEvents,
  Notifications,
  AccountCircle,
  Settings,
  Logout,
  Psychology,
  MonitorHeart,
} from '@mui/icons-material'
import { useSelector, useDispatch } from 'react-redux'
import { useNavigate, useLocation } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'

import { logoutUser } from '../../store/slices/appSlice'
import NotificationPanel from '../Notifications/NotificationPanel'
import UserStatsPanel from '../Gamification/UserStatsPanel'

const DRAWER_WIDTH = 280

const Layout = ({ children }) => {
  const dispatch = useDispatch()
  const navigate = useNavigate()
  const location = useLocation()
  
  const { user } = useSelector((state) => state.app)
  const { userPoints, userLevel, recentGains } = useSelector((state) => state.gamification)
  const { isConnected } = useSelector((state) => state.ai)
  const { projects } = useSelector((state) => state.projects)

  const [mobileOpen, setMobileOpen] = useState(false)
  const [profileMenuAnchor, setProfileMenuAnchor] = useState(null)
  const [notificationOpen, setNotificationOpen] = useState(false)

  const menuItems = [
    { text: 'Dashboard', icon: <Dashboard />, path: '/' },
    { text: 'Projects', icon: <Assignment />, path: '/projects' },
    { text: 'Monitoring', icon: <MonitorHeart />, path: '/monitoring' },
    { text: 'Analytics', icon: <Analytics />, path: '/analytics' },
    { text: 'Achievements', icon: <EmojiEvents />, path: '/achievements' },
  ]

  const handleDrawerToggle = () => {
    setMobileOpen(!mobileOpen)
  }

  const handleProfileMenuOpen = (event) => {
    setProfileMenuAnchor(event.currentTarget)
  }

  const handleProfileMenuClose = () => {
    setProfileMenuAnchor(null)
  }

  const handleLogout = () => {
    dispatch(logoutUser())
    handleProfileMenuClose()
  }

  const drawer = (
    <Box sx={{ height: '100%', background: 'rgba(10, 14, 26, 0.95)' }}>
      {/* Logo and Title */}
      <Box sx={{ p: 3, borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
        <Typography variant="h6" sx={{ 
          fontWeight: 700,
          background: 'linear-gradient(45deg, #667eea, #764ba2)',
          WebkitBackgroundClip: 'text',
          WebkitTextFillColor: 'transparent',
          display: 'flex',
          alignItems: 'center',
          gap: 1
        }}>
          <Psychology />
          AI ProjectMaster
        </Typography>
        <Typography variant="caption" color="text.secondary">
          Strategy Game Mode
        </Typography>
      </Box>

      {/* User Stats */}
      <Box sx={{ p: 2, borderBottom: '1px solid rgba(255,255,255,0.1)' }}>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 1 }}>
          <Avatar sx={{ width: 40, height: 40, bgcolor: 'primary.main' }}>
            {user?.full_name?.[0] || 'U'}
          </Avatar>
          <Box sx={{ flex: 1 }}>
            <Typography variant="subtitle2">{user?.full_name || 'User'}</Typography>
            <Typography variant="caption" color="text.secondary">
              Level {userLevel}
            </Typography>
          </Box>
          <Chip 
            label={`${userPoints} XP`} 
            size="small" 
            color="primary"
            sx={{ fontWeight: 'bold' }}
          />
        </Box>
        
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mt: 1 }}>
          <Box 
            sx={{ 
              width: 8, 
              height: 8, 
              borderRadius: '50%', 
              bgcolor: isConnected ? 'success.main' : 'error.main',
              animation: isConnected ? 'pulse 2s infinite' : 'none',
            }} 
          />
          <Typography variant="caption" color="text.secondary">
            {isConnected ? 'AI Agents Active' : 'Offline'}
          </Typography>
        </Box>
      </Box>

      {/* Navigation */}
      <List>
        {menuItems.map((item) => {
          const isActive = location.pathname === item.path
          return (
            <ListItem
              key={item.text}
              onClick={() => navigate(item.path)}
              sx={{
                cursor: 'pointer',
                mx: 1,
                borderRadius: 2,
                mb: 0.5,
                bgcolor: isActive ? 'rgba(102, 126, 234, 0.15)' : 'transparent',
                '&:hover': {
                  bgcolor: 'rgba(255, 255, 255, 0.05)',
                },
              }}
            >
              <ListItemIcon sx={{ color: isActive ? 'primary.main' : 'text.secondary', minWidth: 40 }}>
                {item.icon}
              </ListItemIcon>
              <ListItemText 
                primary={item.text}
                sx={{ 
                  '& .MuiListItemText-primary': { 
                    color: isActive ? 'primary.main' : 'text.primary',
                    fontWeight: isActive ? 600 : 400,
                  } 
                }}
              />
            </ListItem>
          )
        })}
      </List>

      {/* Recent Activity */}
      <Box sx={{ p: 2, borderTop: '1px solid rgba(255,255,255,0.1)', mt: 'auto' }}>
        <Typography variant="subtitle2" color="primary" sx={{ mb: 1 }}>
          Recent Gains
        </Typography>
        <AnimatePresence>
          {recentGains.slice(0, 3).map((gain) => (
            <motion.div
              key={gain.id}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
              transition={{ duration: 0.3 }}
            >
              <Box sx={{ 
                display: 'flex', 
                alignItems: 'center', 
                gap: 1, 
                py: 0.5,
                fontSize: '0.75rem'
              }}>
                <Box sx={{ color: 'success.main' }}>
                  {gain.badge?.icon || '+'}
                </Box>
                <Typography variant="caption" sx={{ flex: 1 }}>
                  {gain.reason}
                </Typography>
                {gain.points > 0 && (
                  <Chip 
                    label={`+${gain.points}`} 
                    size="small" 
                    color="success"
                    sx={{ height: 18, fontSize: '0.7rem' }}
                  />
                )}
              </Box>
            </motion.div>
          ))}
        </AnimatePresence>
      </Box>
    </Box>
  )

  return (
    <Box sx={{ display: 'flex', minHeight: '100vh' }}>
      {/* App Bar */}
      <AppBar
        position="fixed"
        sx={{
          width: { sm: `calc(100% - ${DRAWER_WIDTH}px)` },
          ml: { sm: `${DRAWER_WIDTH}px` },
          bgcolor: 'rgba(26, 31, 58, 0.9)',
          backdropFilter: 'blur(10px)',
          borderBottom: '1px solid rgba(255, 255, 255, 0.1)',
          boxShadow: 'none',
        }}
      >
        <Toolbar>
          <IconButton
            color="inherit"
            aria-label="open drawer"
            edge="start"
            onClick={handleDrawerToggle}
            sx={{ mr: 2, display: { sm: 'none' } }}
          >
            <MenuIcon />
          </IconButton>
          
          <Typography variant="h6" noWrap component="div" sx={{ flexGrow: 1 }}>
            {projects.length > 0 && (
              <Chip 
                label={`${projects.length} Active Projects`} 
                size="small" 
                color="primary"
                variant="outlined"
              />
            )}
          </Typography>

          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <IconButton
              color="inherit"
              onClick={() => setNotificationOpen(true)}
            >
              <Badge badgeContent={recentGains.length} color="error">
                <Notifications />
              </Badge>
            </IconButton>

            <IconButton
              onClick={handleProfileMenuOpen}
              color="inherit"
            >
              <AccountCircle />
            </IconButton>
          </Box>
        </Toolbar>
      </AppBar>

      {/* Drawer */}
      <Box
        component="nav"
        sx={{ width: { sm: DRAWER_WIDTH }, flexShrink: { sm: 0 } }}
      >
        <Drawer
          variant="temporary"
          open={mobileOpen}
          onClose={handleDrawerToggle}
          ModalProps={{ keepMounted: true }}
          sx={{
            display: { xs: 'block', sm: 'none' },
            '& .MuiDrawer-paper': { boxSizing: 'border-box', width: DRAWER_WIDTH },
          }}
        >
          {drawer}
        </Drawer>
        <Drawer
          variant="permanent"
          sx={{
            display: { xs: 'none', sm: 'block' },
            '& .MuiDrawer-paper': { boxSizing: 'border-box', width: DRAWER_WIDTH },
          }}
          open
        >
          {drawer}
        </Drawer>
      </Box>

      {/* Main Content */}
      <Box
        component="main"
        sx={{
          flexGrow: 1,
          p: 3,
          width: { sm: `calc(100% - ${DRAWER_WIDTH}px)` },
          mt: 8,
          minHeight: 'calc(100vh - 64px)',
        }}
      >
        {children}
      </Box>

      {/* Profile Menu */}
      <Menu
        anchorEl={profileMenuAnchor}
        open={Boolean(profileMenuAnchor)}
        onClose={handleProfileMenuClose}
        transformOrigin={{ horizontal: 'right', vertical: 'top' }}
        anchorOrigin={{ horizontal: 'right', vertical: 'bottom' }}
      >
        <MenuItem onClick={handleProfileMenuClose}>
          <ListItemIcon><Settings /></ListItemIcon>
          <ListItemText>Settings</ListItemText>
        </MenuItem>
        <MenuItem onClick={handleLogout}>
          <ListItemIcon><Logout /></ListItemIcon>
          <ListItemText>Logout</ListItemText>
        </MenuItem>
      </Menu>

      {/* Notification Panel */}
      <NotificationPanel 
        open={notificationOpen}
        onClose={() => setNotificationOpen(false)}
      />

      {/* Pulse animation for connection indicator */}
      <style jsx>{`
        @keyframes pulse {
          0% { opacity: 1; }
          50% { opacity: 0.5; }
          100% { opacity: 1; }
        }
      `}</style>
    </Box>
  )
}

export default Layout