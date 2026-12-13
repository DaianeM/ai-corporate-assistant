const TOKEN_KEY = 'corporate_ai_token'

export const tokenService = {
  get(): string | null {
    return localStorage.getItem(TOKEN_KEY)
  },

  save(token: string): void {
    localStorage.setItem(TOKEN_KEY, token)
  },

  remove(): void {
    localStorage.removeItem(TOKEN_KEY)
  },
}