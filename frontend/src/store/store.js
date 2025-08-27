import { configureStore } from '@reduxjs/toolkit'
import appSlice from './slices/appSlice'
import projectsSlice from './slices/projectsSlice'
import tasksSlice from './slices/tasksSlice'
import gamificationSlice from './slices/gamificationSlice'
import aiSlice from './slices/aiSlice'

export const store = configureStore({
  reducer: {
    app: appSlice,
    projects: projectsSlice,
    tasks: tasksSlice,
    gamification: gamificationSlice,
    ai: aiSlice,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ['ai/setWebSocket'],
        ignoredPaths: ['ai.webSocket'],
      },
    }),
})