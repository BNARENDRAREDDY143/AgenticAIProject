import { NavLink, Outlet, useLocation, useNavigate } from 'react-router-dom'
import { Activity, BookOpen, Bot, ChevronDown, FileText, FlaskConical, Library, Menu, Moon, Network, Search, Settings2, Sun, Upload, X, BookMarked } from 'lucide-react'
import { useEffect, useState } from 'react'
import { useTheme } from '../context/ThemeContext'
import { api } from '../services/api'
import { useAuth } from '../context/AuthContext'
import { AuthBackground } from '../pages/AuthPages'

const groups = [
  { label: 'WORKSPACE', links: [
    ['/', 'Overview', Activity], ['/upload', 'Upload papers', Upload], ['/library', 'Paper library', Library], ['/chat', 'Research assistant', Bot],
  ] },
  { label: 'ANALYSIS TOOLS', links: [
    ['/summarize', 'Paper analysis', FileText], ['/compare', 'Compare papers', Network], ['/gaps', 'Research gaps', FlaskConical], ['/literature', 'Literature review', BookOpen], ['/references', 'References', BookMarked],
  ] },
  { label: 'PREFERENCES', links: [['/settings', 'Settings', Settings2]] },
]

export function Layout() {
  const { dark, toggle } = useTheme()
  const { user, signOut } = useAuth()
  const [mobileOpen, setMobileOpen] = useState(false)
  const [model, setModel] = useState('qwen2.5:3b')
  const [health, setHealth] = useState(false)
  const location = useLocation()
  const navigate = useNavigate()
  useEffect(() => { setMobileOpen(false) }, [location.pathname])
  useEffect(() => { api.get('/models').then(r => setModel(r.data.selected)).catch(() => {}); api.get('/health').then(() => setHealth(true)).catch(() => setHealth(false)) }, [])
  const title = groups.flatMap(g => g.links).find(([path]) => path === location.pathname)?.[1] || 'Research workspace'
  const cloudModel = model === 'gemini-3.5-flash-lite'
  const modelLabel = cloudModel ? 'Gemini 3.5 Flash-Lite' : model.startsWith('qwen') ? 'Qwen 2.5 3B' : 'Llama 3.2 3B'
  return <div className="app-shell">
    <AuthBackground className="workspace-canvas" />
    {mobileOpen && <button className="mobile-scrim" aria-label="Close menu" onClick={() => setMobileOpen(false)} />}
    <aside className={`sidebar ${mobileOpen ? 'sidebar-open' : ''}`}>
      <div className="brand"><div className="brand-mark"><FlaskConical size={19} /></div><div><strong>scholar<span>ai</span></strong><small>RESEARCH WORKSPACE</small></div><button className="icon-btn mobile-close" onClick={() => setMobileOpen(false)}><X size={17} /></button></div>
      <button className="workspace-switch" type="button" aria-label="Open research workspace overview" onClick={() => navigate('/')}><div className="workspace-avatar">R</div><span><b>Research workspace</b><small>Personal library</small></span><ChevronDown size={15} /></button>
      <nav className="side-nav">{groups.map(group => <section key={group.label}><p className="nav-label">{group.label}</p>{group.links.map(([to, label, Icon]) => <NavLink to={to} end={to === '/'} key={to} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}><Icon size={17} /><span>{label}</span>{label === 'Paper library' && <span className="nav-count">•</span>}</NavLink>)}</section>)}</nav>
      <div className="sidebar-bottom"><div className="local-card"><div className="local-top"><span className={`status-dot ${health ? 'online' : ''}`} /><span>{health ? 'API connected' : 'API unavailable'}</span><span className="local-pill">{cloudModel ? 'CLOUD' : 'LOCAL'}</span></div><p>{modelLabel} <span>·</span> {cloudModel ? 'Google Gemini API' : 'Ollama'}</p><small>{cloudModel ? 'Selected paper text is sent to Google for analysis.' : 'Private by design. Your papers stay on this device.'}</small></div><button className="profile-row" onClick={signOut} title="Sign out"><div className="profile-avatar">{user?.name?.slice(0, 2).toUpperCase() || 'RS'}</div><div><b>{user?.name || 'Research student'}</b><small>Sign out</small></div><ChevronDown size={15} /></button></div>
    </aside>
    <div className="main-column"><header className="topbar"><button className="icon-btn mobile-menu" onClick={() => setMobileOpen(true)}><Menu size={20} /></button><div className="breadcrumbs">Workspace <span>/</span> <b>{title}</b></div><div className="top-actions"><div className="model-chip"><span className="model-orb">✳</span><span>{cloudModel ? 'Gemini 3.5 Flash-Lite' : model.startsWith('qwen') ? 'Qwen 2.5' : 'Llama 3.2'}</span>{!cloudModel && <span className="model-chip-sub">3B</span>}</div><button className="icon-btn theme-toggle" title="Toggle theme" onClick={toggle}>{dark ? <Sun size={17} /> : <Moon size={17} />}</button><button className="top-avatar top-avatar-button" title="Sign out" onClick={signOut}>{user?.name?.slice(0, 2).toUpperCase() || 'RS'}</button></div></header><main className="page-content"><Outlet context={{ model, setModel }} /></main><footer className="footer"><span>Scholar AI <b>·</b> Local research workspace</span><span><span className={`status-dot ${health ? 'online' : ''}`} /> {health ? 'All systems operational' : 'Backend not connected'}</span></footer></div>
  </div>
}
