import { api } from './api'
import type {
  LoginRequest,
  LoginResponse,
  RegisterRequest,
  User,
} from '../types/api'

export const authService = {
  async login(data: LoginRequest): Promise<LoginResponse> {
    const response = await api.post<LoginResponse>(
      '/auth/login',
      data,
    )

    return response.data
  },

  async register(data: RegisterRequest): Promise<User> {
    const response = await api.post<User>(
      '/auth/register',
      data,
    )

    return response.data
  },

  async me(): Promise<User> {
    const response = await api.get<User>('/auth/me')

    return response.data
  },
}