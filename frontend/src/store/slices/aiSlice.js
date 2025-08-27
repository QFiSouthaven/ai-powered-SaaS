import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'

const initialState = {
  predictions: {},
  suggestions: {},
  insights: {},
  webSocket: null,
  isConnected: false,
  isAnalyzing: false,
  realtimeUpdates: [],
  error: null,
}

const aiSlice = createSlice({
  name: 'ai',
  initialState,
  reducers: {
    setWebSocket: (state, action) => {
      state.webSocket = action.payload
    },
    setConnectionStatus: (state, action) => {
      state.isConnected = action.payload
    },
    addRealtimeUpdate: (state, action) => {
      state.realtimeUpdates.unshift({
        id: Date.now(),
        ...action.payload,
        timestamp: new Date().toISOString(),
      })
      
      // Keep only last 50 updates
      if (state.realtimeUpdates.length > 50) {
        state.realtimeUpdates = state.realtimeUpdates.slice(0, 50)
      }
    },
    updatePredictions: (state, action) => {
      const { projectId, predictions } = action.payload
      state.predictions[projectId] = predictions
    },
    updateSuggestions: (state, action) => {
      const { projectId, suggestions } = action.payload
      state.suggestions[projectId] = suggestions
    },
    updateInsights: (state, action) => {
      const { projectId, insights } = action.payload
      state.insights[projectId] = insights
    },
    setAnalyzing: (state, action) => {
      state.isAnalyzing = action.payload
    },
    clearRealtimeUpdates: (state) => {
      state.realtimeUpdates = []
    },
    setError: (state, action) => {
      state.error = action.payload
    },
  },
})

export const {
  setWebSocket,
  setConnectionStatus,
  addRealtimeUpdate,
  updatePredictions,
  updateSuggestions,
  updateInsights,
  setAnalyzing,
  clearRealtimeUpdates,
  setError,
} = aiSlice.actions

export default aiSlice.reducer