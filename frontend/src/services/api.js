import axios from 'axios'

// Use Vite's same-origin development proxy by default. This avoids browser
// CORS and localhost/127.0.0.1 differences when running on Windows.
const apiBaseUrl = import.meta.env.VITE_API_URL || (
  import.meta.env.PROD
    ? 'https://backend-pied-nu-96.vercel.app/api'
    : '/api'
)

export const api = axios.create({ baseURL: apiBaseUrl })

api.interceptors.request.use(config => {
  const token = localStorage.getItem('scholarai_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(response => response, error => {
  if (error.response?.status === 401 && !/\/auth\/(login|register)$/.test(error.config?.url || '')) {
    localStorage.removeItem('scholarai_token')
    window.dispatchEvent(new Event('scholarai:unauthorized'))
  }
  return Promise.reject(error)
})

export async function downloadFile(url, filename, config) {
  const response = await api.get(url, { ...config, responseType: 'blob' })
  const href = URL.createObjectURL(response.data)
  const link = document.createElement('a')
  link.href = href; link.download = filename; link.click()
  URL.revokeObjectURL(href)
}
