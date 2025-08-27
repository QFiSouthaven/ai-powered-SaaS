import { createSlice, createAsyncThunk } from '@reduxjs/toolkit'
import { apiService } from '../../services/api'

// Async thunks
export const fetchProjects = createAsyncThunk(
  'projects/fetchProjects',
  async (_, { rejectWithValue }) => {
    try {
      const projects = await apiService.getProjects()
      return projects
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const createProject = createAsyncThunk(
  'projects/createProject',
  async (projectData, { rejectWithValue }) => {
    try {
      const project = await apiService.createProject(projectData)
      return project
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const fetchProjectDetails = createAsyncThunk(
  'projects/fetchProjectDetails',
  async (projectId, { rejectWithValue }) => {
    try {
      const [project, tasks] = await Promise.all([
        apiService.getProject(projectId),
        apiService.getProjectTasks(projectId)
      ])
      return { project, tasks }
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const analyzeProject = createAsyncThunk(
  'projects/analyzeProject',
  async (projectId, { rejectWithValue }) => {
    try {
      const analysis = await apiService.analyzeProject(projectId)
      return { projectId, analysis }
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

export const fetchProjectInsights = createAsyncThunk(
  'projects/fetchProjectInsights',
  async (projectId, { rejectWithValue }) => {
    try {
      const insights = await apiService.getProjectInsights(projectId)
      return { projectId, insights }
    } catch (error) {
      return rejectWithValue(error.message)
    }
  }
)

const initialState = {
  projects: [],
  currentProject: null,
  currentTasks: [],
  insights: {},
  analyses: {},
  isLoading: false,
  isAnalyzing: false,
  error: null,
}

const projectsSlice = createSlice({
  name: 'projects',
  initialState,
  reducers: {
    clearError: (state) => {
      state.error = null
    },
    setCurrentProject: (state, action) => {
      state.currentProject = action.payload
    },
    updateProjectRealTime: (state, action) => {
      const { projectId, data } = action.payload
      
      // Update project in list
      const projectIndex = state.projects.findIndex(p => p.id === projectId)
      if (projectIndex !== -1) {
        state.projects[projectIndex] = { ...state.projects[projectIndex], ...data }
      }
      
      // Update current project if it's the same
      if (state.currentProject && state.currentProject.id === projectId) {
        state.currentProject = { ...state.currentProject, ...data }
      }
    },
    addAnalysis: (state, action) => {
      const { projectId, analysis } = action.payload
      state.analyses[projectId] = analysis
    },
  },
  extraReducers: (builder) => {
    builder
      // Fetch projects
      .addCase(fetchProjects.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(fetchProjects.fulfilled, (state, action) => {
        state.isLoading = false
        state.projects = action.payload
      })
      .addCase(fetchProjects.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload
      })
      // Create project
      .addCase(createProject.fulfilled, (state, action) => {
        state.projects.push(action.payload)
      })
      .addCase(createProject.rejected, (state, action) => {
        state.error = action.payload
      })
      // Fetch project details
      .addCase(fetchProjectDetails.pending, (state) => {
        state.isLoading = true
        state.error = null
      })
      .addCase(fetchProjectDetails.fulfilled, (state, action) => {
        state.isLoading = false
        state.currentProject = action.payload.project
        state.currentTasks = action.payload.tasks
      })
      .addCase(fetchProjectDetails.rejected, (state, action) => {
        state.isLoading = false
        state.error = action.payload
      })
      // Analyze project
      .addCase(analyzeProject.pending, (state) => {
        state.isAnalyzing = true
      })
      .addCase(analyzeProject.fulfilled, (state, action) => {
        state.isAnalyzing = false
        state.analyses[action.payload.projectId] = action.payload.analysis
      })
      .addCase(analyzeProject.rejected, (state, action) => {
        state.isAnalyzing = false
        state.error = action.payload
      })
      // Fetch insights
      .addCase(fetchProjectInsights.fulfilled, (state, action) => {
        state.insights[action.payload.projectId] = action.payload.insights
      })
  },
})

export const { clearError, setCurrentProject, updateProjectRealTime, addAnalysis } = projectsSlice.actions
export default projectsSlice.reducer