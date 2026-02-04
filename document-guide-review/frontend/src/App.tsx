import { Routes, Route, Navigate } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import DocumentReview from './pages/DocumentReview'
import Login from './pages/Login'
import AdminGuide from './pages/AdminGuide'
import { useAuthStore } from './hooks/useAuth'

function App() {
    const isAuthenticated = useAuthStore((state) => state.isAuthenticated)

    return (
        <Routes>
            <Route path="/login" element={<Login />} />
            <Route
                path="/"
                element={isAuthenticated ? <Dashboard /> : <Navigate to="/login" />}
            />
            <Route
                path="/documents/:id"
                element={isAuthenticated ? <DocumentReview /> : <Navigate to="/login" />}
            />
            <Route
                path="/admin/guides"
                element={isAuthenticated ? <AdminGuide /> : <Navigate to="/login" />}
            />
        </Routes>
    )
}

export default App
