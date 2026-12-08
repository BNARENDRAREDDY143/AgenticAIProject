import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import { api } from '../services/api'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(false)

  useEffect(() => {
    const unauthorized = () => { setUser(null); setReady(true) }
    window.addEventListener('scholarai:unauthorized', unauthorized)
    const token = localStorage.getItem('scholarai_token')
    if (!token) setReady(true)
    else api.get('/auth/me').then(({ data }) => setUser(data)).catch(() => {
      localStorage.removeItem('scholarai_token')
      setUser(null)
    }).finally(() => setReady(true))
    return () => window.removeEventListener('scholarai:unauthorized', unauthorized)
  }, [])

  const value = useMemo(() => ({
    user,
    ready,
    async signIn(endpoint, credentials) {
      const { data } = await api.post(`/auth/${endpoint}`, credentials)
      localStorage.setItem('scholarai_token', data.access_token)
      setUser(data.user)
      return data.user
    },
    async signOut() {
      try { await api.post('/auth/logout') } catch {}
      localStorage.removeItem('scholarai_token')
      setUser(null)
    },
  }), [user, ready])

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const value = useContext(AuthContext)
  if (!value) throw new Error('useAuth must be used inside AuthProvider')
  return value
}
