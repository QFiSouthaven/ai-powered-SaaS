import React, { useEffect } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useDispatch, useSelector } from 'react-redux'
import { Box, CircularProgress } from '@mui/material'
import { motion, AnimatePresence } from 'framer-motion'

import Layout from './components/Layout/Layout'
import Dashboard from './pages/Dashboard/Dashboard'
import ProjectDetails from './pages/ProjectDetails/ProjectDetails'
import MonitoringDashboard from './pages/Monitoring/MonitoringDashboard'
import Login from './pages/Auth/Login'
import { initializeApp } from './store/slices/appSlice'
import { connectWebSocket } from './services/websocket'

function App() {
  const dispatch = useDispatch()
  const { isLoading, isAuthenticated, user } = useSelector((state) => state.app)

  useEffect(() => {
    dispatch(initializeApp())
  }, [dispatch])

  useEffect(() => {
    if (isAuthenticated) {
      connectWebSocket(dispatch)
    }
  }, [isAuthenticated, dispatch])

  if (isLoading) {
    return (
      <Box
        display="flex"
        justifyContent="center"
        alignItems="center"
        minHeight="100vh"
        bgcolor="background.default"
      >
        <motion.div
          initial={{ opacity: 0, scale: 0.5 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ duration: 0.5 }}
        >
          <CircularProgress size={60} />
        </motion.div>
      </Box>
    )
  }

  if (!isAuthenticated) {
    return <Login />
  }

  return (
    <Layout>
      <AnimatePresence mode="wait">
        <Routes>
          <Route 
            path="/" 
            element={
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.3 }}
              >
                <Dashboard />
              </motion.div>
            } 
          />
          <Route 
            path="/projects/:projectId" 
            element={
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.3 }}
              >
                <ProjectDetails />
              </motion.div>
            } 
          />
          <Route 
            path="/monitoring" 
            element={
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.3 }}
              >
                <MonitoringDashboard />
              </motion.div>
            } 
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AnimatePresence>
    </Layout>
  )
}

export default App