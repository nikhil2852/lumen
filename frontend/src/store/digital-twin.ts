import { create } from 'zustand';

export type UserMode = 'focus' | 'immersion' | 'rest' | 'default';

interface DigitalTwinState {
    fatigue: number; // 0-1
    focus: number;   // 0-1
    mode: UserMode;
    theme: {
        css_variables: Record<string, string>;
        accent: string;
    } | null;
    logoPosition: { x: number; y: number } | null;
    isCursorIdle: boolean;

    setFatigue: (level: number) => void;
    setFocus: (level: number) => void;
    setMode: (mode: UserMode) => void;
    setTheme: (theme: any) => void;
    setLogoPosition: (pos: { x: number; y: number } | null) => void;
    setCursorIdle: (isIdle: boolean) => void;
    updateState: (newState: { fatigue?: number; focus?: number; mode?: UserMode; theme?: any }) => void;
}

export const useDigitalTwinStore = create<DigitalTwinState>((set) => ({
    fatigue: 0.1,
    focus: 0.8,
    mode: 'default',
    theme: null,
    logoPosition: null,
    isCursorIdle: false,

    setFatigue: (level) => set({ fatigue: Math.min(Math.max(level, 0), 1) }),
    setFocus: (level) => set({ focus: Math.min(Math.max(level, 0), 1) }),
    setMode: (mode: UserMode) => set({ mode }),
    setTheme: (theme: any) => set({ theme }),
    setLogoPosition: (pos) => set({ logoPosition: pos }),
    setCursorIdle: (isIdle) => set({ isCursorIdle: isIdle }),
    updateState: (newState) => set((state) => ({ ...state, ...newState })),
}));
