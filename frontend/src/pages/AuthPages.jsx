import { useEffect, useRef, useState } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { FlaskConical, LockKeyhole, Mail, UserRound } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export function AuthBackground({ className = '' }) {
  const canvasRef = useRef(null)

  useEffect(() => {
    const canvas = canvasRef.current
    const context = canvas.getContext('2d')
    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)')
    let width = 0
    let height = 0
    let frame = 0
    let tick = 0
    let particles = []

    function resize() {
      const ratio = Math.min(window.devicePixelRatio || 1, 2)
      width = window.innerWidth
      height = window.innerHeight
      canvas.width = Math.round(width * ratio)
      canvas.height = Math.round(height * ratio)
      canvas.style.width = `${width}px`
      canvas.style.height = `${height}px`
      context.setTransform(ratio, 0, 0, ratio, 0, 0)
      const count = Math.min(230, Math.max(90, Math.round(width * height / 6800)))
      particles = Array.from({ length: count }, (_, index) => ({
        x: Math.random() * width,
        y: Math.random() * height,
        vx: (Math.random() - 0.5) * 0.52,
        vy: (Math.random() - 0.5) * 0.52,
        radius: index % 9 === 0 ? 3.1 : 1.05 + Math.random() * 1.1,
        phase: Math.random() * Math.PI * 2,
        hue: [225, 244, 163, 190][index % 4],
      }))
    }

    function draw() {
      tick += 0.004
      context.clearRect(0, 0, width, height)

      const glow = (x, y, radius, color) => {
        const gradient = context.createRadialGradient(x, y, 0, x, y, radius)
        gradient.addColorStop(0, color)
        gradient.addColorStop(1, 'rgba(35, 91, 190, 0)')
        context.fillStyle = gradient
        context.fillRect(x - radius, y - radius, radius * 2, radius * 2)
      }
      glow(width * (0.18 + Math.sin(tick) * 0.07), height * 0.18, Math.min(width, height) * 0.55, 'rgba(35, 91, 190, 0.075)')
      glow(width * (0.84 + Math.cos(tick * 0.8) * 0.06), height * 0.83, Math.min(width, height) * 0.59, 'rgba(35, 91, 190, 0.075)')

      for (const particle of particles) {
        particle.x += particle.vx
        particle.y += particle.vy
        if (particle.x < -10) particle.x = width + 10
        if (particle.x > width + 10) particle.x = -10
        if (particle.y < -10) particle.y = height + 10
        if (particle.y > height + 10) particle.y = -10
      }

      for (let i = 0; i < particles.length; i += 1) {
        const a = particles[i]
        for (let j = i + 1; j < particles.length; j += 1) {
          const b = particles[j]
          const dx = a.x - b.x
          const dy = a.y - b.y
          const distance = Math.hypot(dx, dy)
          if (distance < 154) {
            context.beginPath()
            context.moveTo(a.x, a.y)
            context.lineTo(b.x, b.y)
            context.strokeStyle = `rgba(69, 130, 240, ${(1 - distance / 154) * 0.3})`
            context.lineWidth = 0.85
            context.stroke()
          }
        }
        const pulse = 0.58 + Math.sin(tick * 170 + a.phase) * 0.18
        context.beginPath()
        context.arc(a.x, a.y, a.radius, 0, Math.PI * 2)
        context.fillStyle = `hsla(218, 82%, ${a.radius > 2.5 ? 66 : 59}%, ${pulse})`
        context.shadowBlur = a.radius > 2.5 ? 18 : 8
        context.shadowColor = 'hsla(218, 90%, 62%, 0.72)'
        context.fill()
        context.shadowBlur = 0
      }

      if (!reducedMotion.matches) frame = window.requestAnimationFrame(draw)
    }

    resize()
    draw()
    window.addEventListener('resize', resize)
    const onMotionChange = () => {
      window.cancelAnimationFrame(frame)
      draw()
    }
    reducedMotion.addEventListener?.('change', onMotionChange)
    return () => {
      window.cancelAnimationFrame(frame)
      window.removeEventListener('resize', resize)
      reducedMotion.removeEventListener?.('change', onMotionChange)
    }
  }, [])

  return <canvas ref={canvasRef} className={`auth-canvas ${className}`} aria-hidden="true" />
}

function AuthPage({ mode }) {
  const registering = mode === 'register'
  const { user, signIn } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  if (user) return <Navigate to="/" replace />

  async function submit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      await signIn(registering ? 'register' : 'login', { ...(registering ? { name } : {}), email, password })
      navigate(location.state?.from || '/', { replace: true })
    } catch (e) {
      setError(e.response?.data?.detail || 'Could not connect to the workspace. Check that the backend is running and try again.')
    } finally { setBusy(false) }
  }

  return <main className="auth-screen">
    <AuthBackground />
    <section className="auth-card">
    <div className="auth-brand"><span><FlaskConical size={21} /></span><div><b>scholarai</b><small>RESEARCH WORKSPACE</small></div></div>
    <h1>{registering ? 'Create your account' : 'Welcome back'}</h1>
    <p className="auth-subtitle">{registering ? 'Sign up to organize and analyze your research.' : 'Sign in to continue to your research workspace.'}</p>
    <form onSubmit={submit} className="auth-form">
      {registering && <label>Your name<span className="auth-input"><UserRound size={16} /><input autoComplete="name" value={name} onChange={e => setName(e.target.value)} required maxLength={120} placeholder="Research student" /></span></label>}
      <label>Email address<span className="auth-input"><Mail size={16} /><input type="email" autoComplete="email" value={email} onChange={e => setEmail(e.target.value)} required placeholder="you@example.com" /></span></label>
      <label>Password<span className="auth-input"><LockKeyhole size={16} /><input type="password" autoComplete={registering ? 'new-password' : 'current-password'} value={password} onChange={e => setPassword(e.target.value)} required minLength={8} maxLength={72} placeholder="At least 8 characters" /></span></label>
      {error && <div className="auth-error" role="alert">{error}</div>}
      <button className="button auth-submit" type="submit" disabled={busy}>{busy ? 'Please wait…' : registering ? 'Create account' : 'Sign in'}</button>
    </form>
    <p className="auth-switch">{registering ? 'Already have an account?' : 'New to Scholar AI?'} <Link to={registering ? '/login' : '/register'}>{registering ? 'Sign in' : 'Create an account'}</Link></p>
    <p className="auth-local-note">Your papers and account data stay in this local workspace.</p>
  </section></main>
}

export function LoginPage() { return <AuthPage mode="login" /> }
export function RegisterPage() { return <AuthPage mode="register" /> }
