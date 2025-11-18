import axios from 'axios'

const API_BASE_URL = '/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// Auth APIs
export const authAPI = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
  getYouTubeAuthUrl: () => api.get('/auth/youtube/auth-url'),
  disconnectYouTube: () => api.post('/auth/youtube/disconnect'),
}

// Thumbnail APIs
export const thumbnailAPI = {
  upload: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/thumbnails/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  detectFaces: (imageData) => api.post('/thumbnails/process/detect-faces', null, { params: { image_data: imageData } }),
  addText: (data) => api.post('/thumbnails/process/add-text', null, { params: data }),
  colorGrade: (imageData, preset) => api.post('/thumbnails/process/color-grade', null, { params: { image_data: imageData, preset } }),
  removeBackground: (imageData) => api.post('/thumbnails/process/remove-background', null, { params: { image_data: imageData } }),
  resizeForYouTube: (imageData) => api.post('/thumbnails/process/resize-youtube', null, { params: { image_data: imageData } }),
  analyze: (imageData) => api.post('/thumbnails/analyze', null, { params: { image_data: imageData } }),
  generate: (data) => api.post('/thumbnails/generate', data),
  listElements: (type) => api.get('/thumbnails/elements', { params: { element_type: type } }),
}

// Title APIs
export const titleAPI = {
  generate: (data) => api.post('/titles/generate', data),
  analyze: (title) => api.post('/titles/analyze', { title }),
  createTest: (data) => api.post('/titles/tests', data),
  listTests: (status) => api.get('/titles/tests', { params: { status } }),
  getTest: (testId) => api.get(`/titles/tests/${testId}`),
  addVariant: (testId, data) => api.post(`/titles/tests/${testId}/variants`, data),
  getSavedTitles: () => api.get('/titles/saved'),
}

// A/B Test APIs
export const testAPI = {
  createThumbnailTest: (data) => api.post('/tests/thumbnail', data),
  listThumbnailTests: (status) => api.get('/tests/thumbnail', { params: { status } }),
  getThumbnailTest: (testId) => api.get(`/tests/thumbnail/${testId}`),
  updateThumbnailTest: (testId, data) => api.patch(`/tests/thumbnail/${testId}`, data),
  addVariant: (testId, data) => api.post(`/tests/thumbnail/${testId}/variants`, data),
  startTest: (testId) => api.post(`/tests/thumbnail/${testId}/start`),
  pauseTest: (testId) => api.post(`/tests/thumbnail/${testId}/pause`),
  endTest: (testId) => api.post(`/tests/thumbnail/${testId}/end`),
  getResults: (testId) => api.get(`/tests/thumbnail/${testId}/results`),
  deleteTest: (testId) => api.delete(`/tests/thumbnail/${testId}`),
}

// Analytics APIs
export const analyticsAPI = {
  getSummary: () => api.get('/analytics/summary'),
  getTrends: (days) => api.get('/analytics/trends', { params: { days } }),
  getElementPerformance: (type) => api.get('/analytics/elements', { params: { element_type: type } }),
  getTestAnalytics: (testId) => api.get(`/analytics/test/${testId}`),
  exportReport: (testId, format) => api.get(`/analytics/export/${testId}`, { params: { format } }),
  getYouTubeVideoAnalytics: (videoId, days) => api.get(`/analytics/youtube/video/${videoId}`, { params: { days } }),
  listYouTubeVideos: (maxResults) => api.get('/analytics/youtube/videos', { params: { max_results: maxResults } }),
  getCompetitors: () => api.get('/analytics/competitors'),
}

// Template APIs
export const templateAPI = {
  list: (params) => api.get('/templates/', { params }),
  create: (data) => api.post('/templates/', data),
  get: (templateId) => api.get(`/templates/${templateId}`),
  update: (templateId, data) => api.patch(`/templates/${templateId}`, data),
  delete: (templateId) => api.delete(`/templates/${templateId}`),
  use: (templateId) => api.post(`/templates/${templateId}/use`),
  listBrandKits: () => api.get('/templates/brand-kits/'),
  createBrandKit: (data) => api.post('/templates/brand-kits/', data),
  getBrandKit: (kitId) => api.get(`/templates/brand-kits/${kitId}`),
  deleteBrandKit: (kitId) => api.delete(`/templates/brand-kits/${kitId}`),
  browseCommunity: (params) => api.get('/templates/community', { params }),
}

// Prediction APIs
export const predictionAPI = {
  predictCTR: (data) => api.post('/predictions/ctr', data),
  batchPredict: (images, category) => api.post('/predictions/batch', { images, category }),
  getSuggestions: (imageData, category) => api.post('/predictions/suggestions', null, { params: { image_data: imageData, category } }),
  compare: (images) => api.post('/predictions/compare', { images }),
  analyzeCompetitor: (data) => api.post('/predictions/analyze-competitor', data),
  getHistory: (limit) => api.get('/predictions/history', { params: { limit } }),
}

export default api
