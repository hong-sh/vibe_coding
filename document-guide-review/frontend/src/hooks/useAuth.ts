import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { api, User } from '../services/api'

interface AuthState {
    user: User | null
    isAuthenticated: boolean
    isLoading: boolean
    login: (username: string, password: string) => Promise<void>
    logout: () => void
    checkAuth: () => Promise<void>
}

export const useAuthStore = create<AuthState>()(
    persist(
        (set) => ({
            user: null,
            isAuthenticated: false,
            isLoading: false,

            login: async (username: string, password: string) => {
                set({ isLoading: true })
                try {
                    await api.login(username, password)
                    const user = await api.getCurrentUser()
                    set({ user, isAuthenticated: true, isLoading: false })
                } catch (error) {
                    set({ isLoading: false })
                    throw error
                }
            },

            logout: () => {
                localStorage.removeItem('token')
                set({ user: null, isAuthenticated: false })
            },

            checkAuth: async () => {
                const token = localStorage.getItem('token')
                if (!token) {
                    set({ isAuthenticated: false, user: null })
                    return
                }

                try {
                    const user = await api.getCurrentUser()
                    set({ user, isAuthenticated: true })
                } catch {
                    localStorage.removeItem('token')
                    set({ user: null, isAuthenticated: false })
                }
            },
        }),
        {
            name: 'auth-storage',
            partialize: (state) => ({ isAuthenticated: state.isAuthenticated }),
        }
    )
)
