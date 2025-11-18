import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './hooks/useAuthStore'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import ThumbnailTests from './pages/ThumbnailTests'
import ThumbnailEditor from './pages/ThumbnailEditor'
import TitleTests from './pages/TitleTests'
import TitleGenerator from './pages/TitleGenerator'
import Templates from './pages/Templates'
import Analytics from './pages/Analytics'
import Login from './pages/Login'
import Register from './pages/Register'

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated } = useAuthStore()

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  return <>{children}</>
}

function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />

      <Route path="/" element={
        <ProtectedRoute>
          <Layout />
        </ProtectedRoute>
      }>
        <Route index element={<Dashboard />} />
        <Route path="thumbnails" element={<ThumbnailTests />} />
        <Route path="thumbnails/editor" element={<ThumbnailEditor />} />
        <Route path="thumbnails/editor/:testId" element={<ThumbnailEditor />} />
        <Route path="titles" element={<TitleTests />} />
        <Route path="titles/generator" element={<TitleGenerator />} />
        <Route path="templates" element={<Templates />} />
        <Route path="analytics" element={<Analytics />} />
      </Route>
    </Routes>
  )
}

export default App
