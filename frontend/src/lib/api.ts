const API_BASE_URL = 'http://127.0.0.1:8000';

export interface HealthCheck {
    status: string;
    pipeline_initialized: boolean;
}

export interface SystemStats {
    total_items: number;
    cached_items: number;
    categories: Record<string, number>;
}

export const api = {
    health: async (): Promise<HealthCheck> => {
        try {
            const res = await fetch(`${API_BASE_URL}/health`);
            if (!res.ok) throw new Error('Health check failed');
            return res.json();
        } catch (e) {
            console.error("Health Check Error:", e);
            throw e;
        }
    },

    stats: async (): Promise<SystemStats> => {
        try {
            const res = await fetch(`${API_BASE_URL}/stats`);
            if (!res.ok) throw new Error('Failed to fetch stats');
            return res.json();
        } catch (e) {
            console.error("Stats Fetch Error:", e);
            return { total_items: 0, cached_items: 0, categories: {} };
        }
    },

    // --- User & Auth ---
    auth: async (username: string) => {
        const res = await fetch(`${API_BASE_URL}/user/auth`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username })
        });
        return res.json();
    },

    updatePreferences: async (userId: string, categories: string[], goals: string[]) => {
        const res = await fetch(`${API_BASE_URL}/user/preferences`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ user_id: userId, preferred_categories: categories, learning_goals: goals })
        });
        return res.json();
    },

    // --- Bio-Sensor & Twin ---
    updateTelemetry: async (userId: string, scrollSpeed: number, clickDelay: number, scrollDepth: number) => {
        const res = await fetch(`${API_BASE_URL}/user/telemetry`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                user_id: userId,
                scroll_speed: scrollSpeed,
                click_delay: clickDelay,
                scroll_depth: scrollDepth
            }),
        });
        return res.json();
    },

    logInteraction: async (interaction: any) => {
        try {
            const res = await fetch(`${API_BASE_URL}/user/interaction`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(interaction),
            });
            return res.json();
        } catch (e) {
            console.error("Interaction Logging Error:", e);
        }
    },

    getUserState: async () => {
        const res = await fetch(`${API_BASE_URL}/user/state`);
        return res.json();
    },

    // --- Content ---
    searchContent: async (query: string, userId?: string, category?: string, difficulty?: string) => {
        const params = new URLSearchParams({ query });
        if (userId) params.append("user_id", userId);
        if (category) params.append("category", category);
        if (difficulty) params.append("difficulty", difficulty);

        try {
            const res = await fetch(`${API_BASE_URL}/content/search?${params}`);
            if (!res.ok) throw new Error(`Search failed: ${res.statusText}`);
            return res.json();
        } catch (e) {
            console.error("Content Search Error:", e);
            return { results: [], user_state: {} };
        }
    },

    // --- Chameleon UI ---
    getTheme: async (userId: string, contentId: string) => {
        const res = await fetch(`${API_BASE_URL}/ui/theme`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ user_id: userId, content_id: contentId })
        });
        return res.json();
    },
};
