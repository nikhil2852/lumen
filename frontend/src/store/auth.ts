import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export interface UserProfile {
    user_id: string;
    name: string;
    preferred_categories: string[];
    learning_goals: string[];
    weights: Record<string, number>;
    onboarded: boolean;
}

interface AuthState {
    user: UserProfile | null;
    isAuthenticated: boolean;

    setUser: (user: UserProfile | null) => void;
    setPreferences: (categories: string[], goals: string[]) => void;
    setWeights: (weights: Record<string, number>) => void;
    logout: () => void;
    setOnboarded: (status: boolean) => void;
}

export const useAuthStore = create<AuthState>()(
    persist(
        (set) => ({
            user: null,
            isAuthenticated: false,

            setUser: (user) => set({
                user: user,
                isAuthenticated: !!user
            }),

            setPreferences: (categories, goals) => set((state) => ({
                user: state.user ? {
                    ...state.user,
                    preferred_categories: categories,
                    learning_goals: goals,
                    onboarded: true
                } : null
            })),

            setWeights: (weights) => set((state) => ({
                user: state.user ? {
                    ...state.user,
                    weights: weights
                } : null
            })),

            setOnboarded: (status) => set((state) => ({
                user: state.user ? { ...state.user, onboarded: status } : null
            })),

            logout: () => set({ user: null, isAuthenticated: false }),
        }),
        {
            name: 'lumen-auth-storage',
        }
    )
);
