import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { apiService } from '../../services/api'

// Async thunks
export const createTask = createAsyncThunk(
  'tasks/createTask',
  async ({ projectId, taskData }, { rejectWithValue }) => {
    try {
      const task = await apiService.createTask(projectId, taskData)
      return task
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const updateTask = createAsyncThunk(
  'tasks/updateTask',
  async ({ taskId, updates }, { rejectWithValue }) => {
    try {
      const task = await apiService.updateTask(taskId, updates)
      return task
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

const initialState = {
  tasks: [],
  isLoading: false,
  error: null,
  draggedTask: null,
}

const tasksSlice = createSlice({
  name: 'tasks',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null
    },
    setTasks: (state, action) => {
      state.tasks = action.payload
    },
    addTask: (state, action) => {
      state.tasks.push(action.payload)
    },
    updateTaskInState: (state, action) => {
      const index = state.tasks.findIndex(task => task.id === action.payload.id)
      if (index !== -1) {
        state.tasks[index] = action.payload
      }
    },
    removeTask: (state, action) => {
      state.tasks = state.tasks.filter(task => task.id !== action.payload)
    },
    setDraggedTask: (state, action) => {
      state.draggedTask = action.payload
    },
    reorderTasks: (state, action) => {
      const { sourceIndex, destinationIndex } = action.payload
      const [removed] = state.tasks.splice(sourceIndex, 1)
      state.tasks.splice(destinationIndex, 0, removed)
    },
    moveTaskBetweenColumns: (state, action) => {
      const { taskId, newStatus } = action.payload
      const task = state.tasks.find(t => t.id === taskId)
      if (task) {
        task.status = newStatus
      }
    },
  },
  extraReducers: (builder) => {
    builder
      // Create task
      .addCase(createTask.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(createTask.fulfilled, (state, action) => {
        state.isLoading = false
        state.tasks.push(action.payload)
      })
      .addCase(createTask.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload
      })
      // Update task
      .addCase(updateTask.pending, (state) => {
        state.isLoading = true
      })
      .addCase(updateTask.fulfilled, (state, action) => {
        state.isLoading = false
        const index = state.tasks.findIndex(task => task.id === action.payload.id)
        if (index !== -1) {
          state.tasks[index] = action.payload
        }
      })
      .addCase(updateTask.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload
      })
  },
})

export const { 
  clearError, 
  setTasks, 
  addTask, 
  updateTaskInState, 
  removeTask, 
  setDraggedTask,
  reorderTasks,
  moveTaskBetweenColumns
} = tasksSlice.actions
export default tasksSlice.reducer