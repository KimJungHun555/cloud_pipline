import axios from 'axios'

let accessToken = null
let refreshPromise = null
const baseURL = import.meta.env.VITE_API_BASE_URL || '/api'
const auth = axios.create({ baseURL, withCredentials: true, timeout: 15000,
  headers: { 'X-CSRF-Protection': '1' } })
export const api = axios.create({ baseURL, withCredentials: true, timeout: 90000 })

function publish(data) {
  accessToken = data?.access_token || null
  window.dispatchEvent(new CustomEvent('food-auth', { detail: data?.user || null }))
  return data
}

function serialized(action) {
  return navigator.locks ? navigator.locks.request('food-auth', action) : action()
}

export function refreshSession() {
  if (!refreshPromise) {
    refreshPromise = serialized(() => auth.post('/auth/refresh').then(({ data }) => publish(data)))
      .catch(error => { if (error.response?.status === 401) publish(null); throw error })
      .finally(() => { refreshPromise = null })
  }
  return refreshPromise
}

export const signIn = (mode, values) => serialized(() =>
  auth.post(`/auth/${mode}`, values).then(({ data }) => publish(data)))
export const signOut = () => serialized(() => auth.post('/auth/logout').then(() => publish(null)))

api.interceptors.request.use(config => {
  if (accessToken) config.headers.Authorization = `Bearer ${accessToken}`
  return config
})
api.interceptors.response.use(response => response, async error => {
  const original = error.config
  if (error.response?.status === 401 && original && !original._retried) {
    original._retried = true
    await refreshSession()
    original.headers.Authorization = `Bearer ${accessToken}`
    return api(original)
  }
  throw error
})

export function errorMessage(error) {
  const detail = error.response?.data?.detail
  if (typeof detail === 'string') return detail
  if (error.response?.status === 422) return '입력 내용을 확인해주세요. 비밀번호는 4~128자입니다.'
  return '서버에 연결하지 못했습니다. 연결 상태를 확인하고 다시 시도해주세요.'
}
