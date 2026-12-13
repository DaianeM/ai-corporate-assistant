import axios from 'axios'
import { tokenService } from './tokenService'

export const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000,
})

api.interceptors.request.use((config) => {
  const token = tokenService.get()

  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})