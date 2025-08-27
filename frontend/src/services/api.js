import axios from 'axios'

const API_BASE_URL = '/api'

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('authToken')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor to handle errors
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('authToken')
      window.location.href = '/login'
    }
    return Promise.reject(error.response?.data || error)
  }
)

export const apiService = {
  // Auth endpoints
  getCurrentUser: () => api.get('/users/me'),
  
  // Project endpoints
  getProjects: () => api.get('/projects/'),
  getProject: (projectId) => api.get(`/projects/${projectId}`),
  createProject: (projectData) => api.post('/projects/', projectData),
  
  // Task endpoints
  getProjectTasks: (projectId) => api.get(`/projects/${projectId}/tasks/`),
  createTask: (projectId, taskData) => api.post(`/projects/${projectId}/tasks/`, taskData),
  updateTask: (taskId, updates) => api.patch(`/tasks/${taskId}`, updates),
  
  // AI endpoints
  analyzeProject: (projectId) => api.post(`/projects/${projectId}/analyze`),
  getProjectInsights: (projectId) => api.get(`/projects/${projectId}/insights`),
  
  // Gamification endpoints
  getUserAchievements: (userId) => api.get(`/users/${userId}/achievements`),
  getProjectLeaderboard: (projectId) => api.get(`/projects/${projectId}/leaderboard`),
}

export default api