import { create } from 'zustand'
import { persist } from 'zustand/middleware'

export const useAuthStore = create(
  persist(
    (set, get) => ({
      accessToken: null,
      refreshToken: null,
      user: null,
      role: null,
      isAuthenticated: false,

      setTokens: (accessToken, refreshToken) => set({ accessToken, refreshToken }),

      setUser: (user) => set({ user, role: user.role, isAuthenticated: true }),

      login: ({ access_token, refresh_token, role, user_id }) => {
        set({
          accessToken: access_token,
          refreshToken: refresh_token,
          role,
          isAuthenticated: true,
          user: { id: user_id, role },
        })
      },

      logout: () => set({
        accessToken: null,
        refreshToken: null,
        user: null,
        role: null,
        isAuthenticated: false,
      }),
    }),
    { name: 'agri-auth', partialize: (s) => ({ accessToken: s.accessToken, refreshToken: s.refreshToken, role: s.role, user: s.user }) }
  )
)
