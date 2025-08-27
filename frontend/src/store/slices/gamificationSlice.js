import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { apiService } from '../../services/api'

// Async thunks
export const fetchUserAchievements = createAsyncThunk(
  'gamification/fetchUserAchievements',
  async (userId, { rejectWithValue }) => {
    try {
      const achievements = await apiService.getUserAchievements(userId)
      return achievements
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const fetchProjectLeaderboard = createAsyncThunk(
  'gamification/fetchProjectLeaderboard',
  async (projectId, { rejectWithValue }) => {
    try {
      const leaderboard = await apiService.getProjectLeaderboard(projectId)
      return { projectId, leaderboard }
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

const initialState = {
  userPoints: 0,
  userLevel: 1,
  userBadges: [],
  achievements: [],
  leaderboards: {},
  recentGains: [],
  streakCount: 0,
  isLoading: false,
  error: null,
}

const gamificationSlice = createSlice({
  name: 'gamification',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null
    },
    addPointsGain: (state, action) => {
      const { points, reason, badge } = action.payload
      
      // Add to recent gains
      state.recentGains.unshift({
        id: Date.now(),
        points,
        reason,
        badge,
        timestamp: new Date().toISOString(),
      })
      
      // Keep only last 10 gains
      if (state.recentGains.length > 10) {
        state.recentGains = state.recentGains.slice(0, 10)
      }
      
      // Update points and level
      state.userPoints += points
      const newLevel = Math.floor(state.userPoints / 100) + 1
      if (newLevel > state.userLevel) {
        state.userLevel = newLevel
        state.recentGains.unshift({
          id: Date.now() + 1,
          points: 0,
          reason: `Level up! Reached level ${newLevel}`,
          badge: { icon: '🆙', name: 'Level Up!' },
          timestamp: new Date().toISOString(),
        })
      }
      
      // Add badge if earned
      if (badge && !state.userBadges.some(b => b.id === badge.id)) {
        state.userBadges.push(badge)
      }
    },
    incrementStreak: (state) => {
      state.streakCount += 1
    },
    resetStreak: (state) => {
      state.streakCount = 0
    },
    updateUserStats: (state, action) => {
      const { points, level, badges } = action.payload
      state.userPoints = points
      state.userLevel = level
      state.userBadges = badges || []
    },
    clearRecentGains: (state) => {
      state.recentGains = []
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch user achievements
      .addCase(fetchUserAchievements.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(fetchUserAchievements.fulfilled, (state, action) => {
        state.isLoading = false
        state.achievements = action.payload
      })
      .addCase(fetchUserAchievements.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload
      })
      // Fetch project leaderboard
      .addCase(fetchProjectLeaderboard.fulfilled, (state, action) => {
        const { projectId, leaderboard } = action.payload
        state.leaderboards[projectId] = leaderboard
      })
      .addCase(fetchProjectLeaderboard.rejected, (state, action) => {
        state.error = action.payload
      })
  },
})

export const { 
  clearError, 
  addPointsGain, 
  incrementStreak, 
  resetStreak, 
  updateUserStats,
  clearRecentGains 
} = gamificationSlice.actions
export default gamificationSlice.reducer