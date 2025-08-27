import { io } from 'socket.io-client'
import { setWebSocket, setConnectionStatus, addRealtimeUpdate, updatePredictions, updateSuggestions } from '../store/slices/aiSlice'
import { updateProjectRealTime } from '../store/slices/projectsSlice'
import { addPointsGain } from '../store/slices/gamificationSlice'
import { addNotification } from '../store/slices/appSlice'

let socket = null

export const connectWebSocket = (dispatch) => {
  if (socket) {
    socket.disconnect()
  }

  // Connect to WebSocket server
  socket = io('ws://localhost:8000', {
    transports: ['websocket'],
    upgrade: false,
  })

  // Connection events
  socket.on('connect', () => {
    console.log('WebSocket connected')
    dispatch(setConnectionStatus(true))
    dispatch(setWebSocket(socket))
    dispatch(addNotification({
      type: 'success',
      message: 'Connected to real-time updates',
    }))
  })

  socket.on('disconnect', () => {
    console.log('WebSocket disconnected')
    dispatch(setConnectionStatus(false))
    dispatch(addNotification({
      type: 'warning',
      message: 'Disconnected from real-time updates',
    }))
  })

  socket.on('connect_error', (error) => {
    console.error('WebSocket connection error:', error)
    dispatch(setConnectionStatus(false))
    dispatch(addNotification({
      type: 'error',
      message: 'Failed to connect to real-time updates',
    }))
  })

  // Real-time update events
  socket.on('project_update', (data) => {
    const { project_id, type, payload } = data

    dispatch(addRealtimeUpdate({
      type: 'project_update',
      projectId: project_id,
      data: payload,
    }))

    switch (type) {
      case 'task_completed':
        dispatch(addPointsGain({
          points: payload.points_earned || 10,
          reason: `Task completed: ${payload.task_name}`,
          badge: payload.badge_earned,
        }))
        break
      
      case 'bottleneck_detected':
        dispatch(addNotification({
          type: 'warning',
          message: `Potential bottleneck detected in ${payload.task_name}`,
          action: {
            label: 'View Details',
            onClick: () => window.location.href = `/projects/${project_id}`,
          },
        }))
        break
      
      case 'optimization_suggestion':
        dispatch(updateSuggestions({
          projectId: project_id,
          suggestions: payload.suggestions,
        }))
        dispatch(addNotification({
          type: 'info',
          message: 'New optimization suggestions available',
        }))
        break
      
      case 'analysis_complete':
        dispatch(updatePredictions({
          projectId: project_id,
          predictions: payload.predictions,
        }))
        dispatch(addNotification({
          type: 'success',
          message: 'AI analysis completed',
        }))
        break
      
      default:
        console.log('Unknown update type:', type)
    }
  })

  socket.on('achievement_unlocked', (data) => {
    const { user_id, achievement, points_earned } = data
    
    dispatch(addPointsGain({
      points: points_earned,
      reason: `Achievement unlocked: ${achievement.name}`,
      badge: achievement,
    }))
    
    dispatch(addNotification({
      type: 'success',
      message: `Achievement unlocked: ${achievement.name}`,
      icon: achievement.icon,
      duration: 8000,
    }))
  })

  socket.on('real_time_update', (data) => {
    const { type, project_id, data: updateData } = data
    
    dispatch(addRealtimeUpdate({
      type,
      projectId: project_id,
      data: updateData,
    }))
    
    // Update project data in real-time
    if (type === 'project_stats_update') {
      dispatch(updateProjectRealTime({
        projectId: project_id,
        data: updateData,
      }))
    }
  })

  socket.on('notification', (data) => {
    dispatch(addNotification(data))
  })

  return socket
}

export const disconnectWebSocket = () => {
  if (socket) {
    socket.disconnect()
    socket = null
  }
}

export const joinProjectRoom = (projectId) => {
  if (socket && socket.connected) {
    socket.emit('join_project', { project_id: projectId })
  }
}

export const leaveProjectRoom = (projectId) => {
  if (socket && socket.connected) {
    socket.emit('leave_project', { project_id: projectId })
  }
}

export const sendMessage = (event, data) => {
  if (socket && socket.connected) {
    socket.emit(event, data)
  }
}