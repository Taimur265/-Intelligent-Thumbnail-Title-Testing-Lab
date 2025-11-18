import axios from 'axios'
import { useAuthStore } from '../hooks/useAuthStore'

const api = axios.create({
  baseURL: '/api/v1',
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use((config) => {
  const { accessToken } = useAuthStore.getState()
  if (accessToken) {
    config.headers.Authorization = `Bearer ${accessToken}`
  }
  return config
})

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      const { refreshToken, logout } = useAuthStore.getState()

      if (refreshToken) {
        try {
          const response = await axios.post('/api/v1/auth/refresh', null, {
            params: { refresh_token: refreshToken },
          })

          const { access_token, refresh_token } = response.data
          const { user, setAuth } = useAuthStore.getState()

          if (user) {
            setAuth(user, access_token, refresh_token)
          }

          originalRequest.headers.Authorization = `Bearer ${access_token}`
          return api(originalRequest)
        } catch {
          logout()
        }
      }
    }

    return Promise.reject(error)
  }
)

export default api

// Auth API
export const authApi = {
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),

  register: (email: string, username: string, password: string) =>
    api.post('/auth/register', { email, username, password }),

  refresh: (refreshToken: string) =>
    api.post('/auth/refresh', null, { params: { refresh_token: refreshToken } }),
}

// Thumbnails API
export const thumbnailsApi = {
  upload: (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    return api.post('/thumbnails/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },

  generate: (data: {
    video_url?: string
    video_frames?: string[]
    title?: string
    style_preferences?: Record<string, unknown>
    num_variants?: number
  }) => api.post('/thumbnails/generate', data),

  predict: (data: {
    image_url: string
    elements?: Record<string, unknown>
    channel_category?: string
  }) => api.post('/thumbnails/predict', data),

  listTests: (params?: { status_filter?: string; skip?: number; limit?: number }) =>
    api.get('/thumbnails/tests', { params }),

  createTest: (data: {
    name: string
    description?: string
    video_id?: string
    test_type?: string
    variants?: Array<{
      name: string
      image_url: string
      elements?: Record<string, unknown>
      is_control?: boolean
    }>
  }) => api.post('/thumbnails/tests', data),

  getTest: (testId: number) =>
    api.get(`/thumbnails/tests/${testId}`),

  updateTest: (testId: number, data: Record<string, unknown>) =>
    api.patch(`/thumbnails/tests/${testId}`, data),

  startTest: (testId: number) =>
    api.post(`/thumbnails/tests/${testId}/start`),

  addVariant: (testId: number, data: {
    name: string
    image_url: string
    elements?: Record<string, unknown>
    is_control?: boolean
  }) => api.post(`/thumbnails/tests/${testId}/variants`, data),

  deleteTest: (testId: number) =>
    api.delete(`/thumbnails/tests/${testId}`),
}

// Titles API
export const titlesApi = {
  generate: (data: {
    topic: string
    keywords?: string[]
    style?: string
    num_variants?: number
    max_length?: number
    target_emotion?: string
  }) => api.post('/titles/generate', data),

  analyze: (title_text: string) =>
    api.post('/titles/analyze', null, { params: { title_text } }),

  listTests: (params?: { status_filter?: string; skip?: number; limit?: number }) =>
    api.get('/titles/tests', { params }),

  createTest: (data: {
    name: string
    description?: string
    video_id?: string
    test_type?: string
    variants?: Array<{
      name: string
      title_text: string
      is_control?: boolean
    }>
  }) => api.post('/titles/tests', data),

  getTest: (testId: number) =>
    api.get(`/titles/tests/${testId}`),

  startTest: (testId: number) =>
    api.post(`/titles/tests/${testId}/start`),

  deleteTest: (testId: number) =>
    api.delete(`/titles/tests/${testId}`),
}

// Templates API
export const templatesApi = {
  list: (params?: { include_public?: boolean; category?: string; skip?: number; limit?: number }) =>
    api.get('/templates', { params }),

  create: (data: {
    name: string
    description?: string
    category?: string
    preview_url: string
    elements_config: Record<string, unknown>
    is_public?: boolean
    tags?: string[]
  }) => api.post('/templates', data),

  get: (templateId: number) =>
    api.get(`/templates/${templateId}`),

  update: (templateId: number, data: Record<string, unknown>) =>
    api.patch(`/templates/${templateId}`, data),

  apply: (templateId: number, placeholders: Record<string, unknown>) =>
    api.post(`/templates/${templateId}/apply`, placeholders),

  like: (templateId: number) =>
    api.post(`/templates/${templateId}/like`),

  delete: (templateId: number) =>
    api.delete(`/templates/${templateId}`),
}

// Analytics API
export const analyticsApi = {
  getDashboard: () =>
    api.get('/analytics/dashboard'),

  getTestPerformance: (testId: number, days?: number) =>
    api.get(`/analytics/tests/${testId}/performance`, { params: { days } }),

  getElementPerformance: (element_type?: string, limit?: number) =>
    api.get('/analytics/elements/performance', { params: { element_type, limit } }),

  getTrends: (days?: number) =>
    api.get('/analytics/trends', { params: { days } }),

  getCompetitors: (channel_id?: string, limit?: number) =>
    api.get('/analytics/competitors', { params: { channel_id, limit } }),

  exportReport: (testId: number, format?: string) =>
    api.get(`/analytics/export/${testId}`, { params: { format } }),
}
