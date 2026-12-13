export interface User {
  id: string
  email: string
}

export interface LoginRequest {
  email: string
  password: string
}

export interface RegisterRequest {
  email: string
  password: string
}

export interface LoginResponse {
  access_token: string
  token_type: 'bearer'
}

export interface ConversationCreatedResponse {
  conversation_id: string
  message: string
}

export interface Conversation {
  id: string
  created_at: string
}

export interface ConversationListItem {
  id: string
  title: string
  created_at: string
}

export interface Message {
  id: string
  role: string
  content: string
  created_at: string
}

export interface MessageHistoryResponse {
  conversation_id: string
  messages: Message[]
}

export type MessageCategory =
  | 'general'
  | 'account_support'
  | 'technical_support'
  | 'other'

export interface AIResponse {
  answer: string
  category: MessageCategory
}

export interface ChatResponse {
  conversation_id: string
  message: string
  response: AIResponse
}