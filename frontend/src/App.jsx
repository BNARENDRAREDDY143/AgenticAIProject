import { BrowserRouter, Navigate, Outlet, Route, Routes, useLocation } from 'react-router-dom'
import { Layout } from './components/Layout'
import Dashboard from './pages/Dashboard'
import { UploadPage, LibraryPage, PaperViewerPage, SummaryPage, ComparePage, GapsPage, LiteraturePage, ChatPage, ReferencesPage, SettingsPage } from './pages/WorkspacePages'
import { ThemeProvider } from './context/ThemeContext'
import { AuthProvider, useAuth } from './context/AuthContext'
import { LoginPage, RegisterPage } from './pages/AuthPages'
import './index.css'

function ProtectedRoute() { const { user, ready } = useAuth(), location = useLocation(); if (!ready) return <div className="auth-loading">Loading your workspace…</div>; return user ? <Outlet /> : <Navigate to="/login" replace state={{ from: location.pathname }} /> }

export default function App() { return <ThemeProvider><AuthProvider><BrowserRouter><Routes><Route path="/login" element={<LoginPage />} /><Route path="/register" element={<RegisterPage />} /><Route element={<ProtectedRoute />}><Route element={<Layout />}><Route index element={<Dashboard />} /><Route path="upload" element={<UploadPage />} /><Route path="library" element={<LibraryPage />} /><Route path="library/:paperId" element={<PaperViewerPage />} /><Route path="summarize" element={<SummaryPage />} /><Route path="compare" element={<ComparePage />} /><Route path="gaps" element={<GapsPage />} /><Route path="literature" element={<LiteraturePage />} /><Route path="chat" element={<ChatPage />} /><Route path="references" element={<ReferencesPage />} /><Route path="settings" element={<SettingsPage />} /><Route path="*" element={<Dashboard />} /></Route></Route></Routes></BrowserRouter></AuthProvider></ThemeProvider> }
