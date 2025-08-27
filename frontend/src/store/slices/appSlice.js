import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { apiService } from '../../services/api'

// Async thunks
export const initializeApp = createAsyncThunk(
  'app/initialize',
  async (_, { rejectWithValue }) => {
    try {
      // Check if user is already authenticated
      const token = localStorage.getItem('authToken')
      if (!token) {
        return { isAuthenticated: false }
      }

      // Validate token and get user info
      const user = await apiService.getCurrentUser()
      return { isAuthenticated: true, user }
    } catch (error) {
      localStorage.removeItem('authToken')
      return { isAuthenticated: false }
    }
  }
)

export const loginUser = createAsyncThunk(
  'app/login',
  async (credentials, { rejectWithValue }) => {
    try {
      // For MVP, use demo token
      localStorage.setItem('authToken', 'demo_token')
      const user = await apiService.getCurrentUser()
      return { user }
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const logoutUser = createAsyncThunk(
  'app/logout',
  async () => {
    localStorage.removeItem('authToken')
    return {}
  }
)

const initialState = {
  isLoading: true,
  isAuthenticated: false,
  user: null,
  error: null,
  notifications: [],
  theme: 'dark',
}

const appSlice = createSlice({
  name: 'app',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null
    },
    addNotification: (state, action) => {
      state.notifications.push({
        id: Date.now(),
        ...action.payload,
        timestamp: new Date().toISOString(),
      })
    },
    removeNotification: (state, action) => {
      state.notifications = state.notifications.filter(
        notification => notification.id !== action.payload
      )
    },
    toggleTheme: (state) => {
      state.theme = state.theme === 'dark' ? 'light' : 'dark'
    },
  },
  extraReducers: (builder) => {
    builder
      // Initialize app
      .addCase(initializeApp.pending, (state) => {
        state.isLoading = true
      })
      .addCase(initializeApp.fulfilled, (state, action) => {
        state.isLoading = false
        state.isAuthenticated = action.payload.isAuthenticated
        state.user = action.payload.user || null
      })
      .addCase(initializeApp.rejected, (state) => {
        state.isLoading = false
        state.isAuthenticated = false
        state.user = null
      })
      // Login
      .addCase(loginUser.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(loginUser.fulfilled, (state, action) => {
        state.isLoading = false
        state.isAuthenticated = true
        state.user = action.payload.user
        state.error = null
      })
      .addCase(loginUser.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload
      })
      // Logout
      .addCase(logoutUser.fulfilled, (state) => {
        state.isAuthenticated = false
        state.user = null
        state.error = null
      })
  },
})

export const { clearError, addNotification, removeNotification, toggleTheme } = appSlice.actions
export default appSlice.reducer