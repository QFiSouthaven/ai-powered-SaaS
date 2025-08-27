import React, { useState } from 'react'
import {
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  TextField,
  Button,
  Box,
  Typography,
  Chip,
  Grid,
  Card,
  CardContent,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
} from '@mui/material'
import { 
  Rocket, 
  Psychology, 
  Speed, 
  EmojiEvents,
  Close
} from '@mui/icons-material'
import { useDispatch } from 'react-redux'
import { motion } from 'framer-motion'
import { DatePicker } from '@mui/x-date-pickers/DatePicker'
import { createProject } from '../../store/slices/projectsSlice'

const ProjectCreationDialog = ({ open, onClose }) => {
  const dispatch = useDispatch()
  const [projectData, setProjectData] = useState({
    name: '',
    description: '',
    deadline: null,
    priority: 'medium',
    template: ''
  })

  const projectTemplates = [
    {
      id: 'web_development',
      name: 'Web Development',
      description: 'Full-stack web application project',
      icon: '🌐',
      estimatedDuration: '8-12 weeks',
      defaultTasks: ['Planning', 'Design', 'Frontend', 'Backend', 'Testing', 'Deployment']
    },
    {
      id: 'mobile_app',
      name: 'Mobile App',
      description: 'Native or hybrid mobile application',
      icon: '📱',
      estimatedDuration: '10-16 weeks',
      defaultTasks: ['Research', 'UI/UX Design', 'Development', 'Testing', 'Store Submission']
    },
    {
      id: 'marketing_campaign',
      name: 'Marketing Campaign',
      description: 'Digital marketing and promotion project',
      icon: '📈',
      estimatedDuration: '4-8 weeks',
      defaultTasks: ['Strategy', 'Content Creation', 'Design', 'Launch', 'Analysis']
    },
    {
      id: 'research_project',
      name: 'Research Project',
      description: 'Research and development initiative',
      icon: '🔬',
      estimatedDuration: '12-20 weeks',
      defaultTasks: ['Literature Review', 'Methodology', 'Data Collection', 'Analysis', 'Report']
    },
    {
      id: 'custom',
      name: 'Custom Project',
      description: 'Start from scratch with AI assistance',
      icon: '⚡',
      estimatedDuration: 'Variable',
      defaultTasks: []
    }
  ]

  const handleChange = (field, value) => {
    setProjectData(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const handleSubmit = async () => {
    if (!projectData.name.trim()) return

    const newProject = {
      name: projectData.name,
      description: projectData.description,
      deadline: projectData.deadline,
      priority: projectData.priority,
      template: projectData.template
    }

    try {
      await dispatch(createProject(newProject)).unwrap()
      onClose()
      // Reset form
      setProjectData({
        name: '',
        description: '',
        deadline: null,
        priority: 'medium',
        template: ''
      })
    } catch (error) {
      console.error('Failed to create project:', error)
    }
  }

  const selectedTemplate = projectTemplates.find(t => t.id === projectData.template)

  return (
    <Dialog
      open={open}
      onClose={onClose}
      maxWidth="md"
      fullWidth
      sx={{
        '& .MuiDialog-paper': {
          borderRadius: 3,
          background: 'rgba(26, 31, 58, 0.95)',
          backdropFilter: 'blur(20px)',
          border: '1px solid rgba(255, 255, 255, 0.1)',
        }
      }}
    >
      <DialogTitle sx={{ pb: 1 }}>
        <Box sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <Box sx={{ display: 'flex', alignItems: 'center', gap: 1 }}>
            <Rocket color="primary" />
            <Typography variant="h6">Launch New Mission</Typography>
          </Box>
          <Button onClick={onClose} sx={{ minWidth: 'auto', p: 1 }}>
            <Close />
          </Button>
        </Box>
        <Typography variant="body2" color="text.secondary">
          AI-powered project setup with smart templates and predictions
        </Typography>
      </DialogTitle>

      <DialogContent sx={{ pt: 2 }}>
        <Box sx={{ mb: 4 }}>
          {/* Project Templates */}
          <Typography variant="subtitle1" sx={{ mb: 2, fontWeight: 600 }}>
            Choose Mission Type
          </Typography>
          <Grid container spacing={2}>
            {projectTemplates.map((template) => (
              <Grid item xs={12} sm={6} md={4} key={template.id}>
                <motion.div whileHover={{ scale: 1.02 }} whileTap={{ scale: 0.98 }}>
                  <Card
                    sx={{
                      cursor: 'pointer',
                      border: projectData.template === template.id 
                        ? '2px solid' 
                        : '1px solid rgba(255, 255, 255, 0.1)',
                      borderColor: projectData.template === template.id 
                        ? 'primary.main' 
                        : 'rgba(255, 255, 255, 0.1)',
                      bgcolor: projectData.template === template.id 
                        ? 'rgba(102, 126, 234, 0.1)' 
                        : 'rgba(255, 255, 255, 0.02)',
                      '&:hover': {
                        bgcolor: 'rgba(102, 126, 234, 0.05)',
                      }
                    }}
                    onClick={() => handleChange('template', template.id)}
                  >
                    <CardContent sx={{ p: 2 }}>
                      <Box sx={{ textAlign: 'center' }}>
                        <Typography variant="h4" sx={{ mb: 1 }}>
                          {template.icon}
                        </Typography>
                        <Typography variant="subtitle2" sx={{ fontWeight: 600 }}>
                          {template.name}
                        </Typography>
                        <Typography variant="caption" color="text.secondary" sx={{ display: 'block', mb: 1 }}>
                          {template.description}
                        </Typography>
                        <Chip 
                          label={template.estimatedDuration}
                          size="small"
                          color={projectData.template === template.id ? "primary" : "default"}
                          variant="outlined"
                        />
                      </Box>
                    </CardContent>
                  </Card>
                </motion.div>
              </Grid>
            ))}
          </Grid>
        </Box>

        {/* Project Details */}
        <Box sx={{ mb: 3 }}>
          <Typography variant="subtitle1" sx={{ mb: 2, fontWeight: 600 }}>
            Mission Details
          </Typography>
          
          <Grid container spacing={2}>
            <Grid item xs={12}>
              <TextField
                fullWidth
                label="Mission Name"
                value={projectData.name}
                onChange={(e) => handleChange('name', e.target.value)}
                placeholder="Enter an inspiring project name..."
                sx={{ mb: 2 }}
              />
            </Grid>
            
            <Grid item xs={12}>
              <TextField
                fullWidth
                multiline
                rows={3}
                label="Mission Description"
                value={projectData.description}
                onChange={(e) => handleChange('description', e.target.value)}
                placeholder="Describe your project objectives and scope..."
                sx={{ mb: 2 }}
              />
            </Grid>
            
            <Grid item xs={12} md={6}>
              <FormControl fullWidth>
                <InputLabel>Priority Level</InputLabel>
                <Select
                  value={projectData.priority}
                  onChange={(e) => handleChange('priority', e.target.value)}
                  label="Priority Level"
                >
                  <MenuItem value="low">🟢 Low Priority</MenuItem>
                  <MenuItem value="medium">🟡 Medium Priority</MenuItem>
                  <MenuItem value="high">🟠 High Priority</MenuItem>
                  <MenuItem value="critical">🔴 Critical Priority</MenuItem>
                </Select>
              </FormControl>
            </Grid>
            
            <Grid item xs={12} md={6}>
              <TextField
                fullWidth
                type="date"
                label="Target Deadline"
                value={projectData.deadline || ''}
                onChange={(e) => handleChange('deadline', e.target.value)}
                InputLabelProps={{ shrink: true }}
              />
            </Grid>
          </Grid>
        </Box>

        {/* AI Predictions */}
        {selectedTemplate && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3 }}
          >
            <Box sx={{ 
              p: 3, 
              bgcolor: 'rgba(102, 126, 234, 0.1)',
              borderRadius: 2,
              border: '1px solid rgba(102, 126, 234, 0.2)'
            }}>
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 1, mb: 2 }}>
                <Psychology color="primary" />
                <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
                  AI Mission Analysis
                </Typography>
              </Box>
              
              <Grid container spacing={2}>
                <Grid item xs={12} md={4}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Speed sx={{ fontSize: 32, color: 'success.main', mb: 1 }} />
                    <Typography variant="h6" color="success.main">
                      {selectedTemplate.estimatedDuration}
                    </Typography>
                    <Typography variant="caption">
                      Estimated Duration
                    </Typography>
                  </Box>
                </Grid>
                
                <Grid item xs={12} md={4}>
                  <Box sx={{ textAlign: 'center' }}>
                    <EmojiEvents sx={{ fontSize: 32, color: 'warning.main', mb: 1 }} />
                    <Typography variant="h6" color="warning.main">
                      {selectedTemplate.defaultTasks.length}
                    </Typography>
                    <Typography variant="caption">
                      Default Tasks
                    </Typography>
                  </Box>
                </Grid>
                
                <Grid item xs={12} md={4}>
                  <Box sx={{ textAlign: 'center' }}>
                    <Psychology sx={{ fontSize: 32, color: 'info.main', mb: 1 }} />
                    <Typography variant="h6" color="info.main">
                      85%
                    </Typography>
                    <Typography variant="caption">
                      Success Rate
                    </Typography>
                  </Box>
                </Grid>
              </Grid>

              {selectedTemplate.defaultTasks.length > 0 && (
                <Box sx={{ mt: 2 }}>
                  <Typography variant="subtitle2" sx={{ mb: 1 }}>
                    Suggested Task Structure:
                  </Typography>
                  <Box sx={{ display: 'flex', gap: 1, flexWrap: 'wrap' }}>
                    {selectedTemplate.defaultTasks.map((task, index) => (
                      <Chip 
                        key={index}
                        label={task}
                        size="small"
                        color="primary"
                        variant="outlined"
                      />
                    ))}
                  </Box>
                </Box>
              )}
            </Box>
          </motion.div>
        )}
      </DialogContent>

      <DialogActions sx={{ p: 3, pt: 2 }}>
        <Button onClick={onClose} variant="outlined" sx={{ borderRadius: 2 }}>
          Cancel
        </Button>
        <Button
          onClick={handleSubmit}
          variant="contained"
          disabled={!projectData.name.trim()}
          sx={{
            borderRadius: 2,
            background: 'linear-gradient(45deg, #667eea, #764ba2)',
            '&:hover': {
              background: 'linear-gradient(45deg, #5a6fd8, #6940a0)',
            }
          }}
        >
          Launch Mission
        </Button>
      </DialogActions>
    </Dialog>
  )
}

export default ProjectCreationDialog