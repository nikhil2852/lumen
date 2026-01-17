const API_BASE_URL = '/api';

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
            body: JSON.stringify({
                user_id: userId,
                preferred_categories: categories,
                learning_goals: goals,
                onboarded: true
            })
        });
        return res.json();
    },

    // --- Bio-Sensor & Twin ---
    updateTelemetryBatch: async (userId: string, interactions: any[], sensorData: any) => {
        const res = await fetch(`${API_BASE_URL}/user/telemetry/batch`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                user_id: userId,
                interactions,
                sensor_data: sensorData
            }),
        });
        return res.json();
    },

    sendFeedback: async (userId: string, contentId: string, feedback: "like" | "dislike") => {
        const res = await fetch(`${API_BASE_URL}/user/feedback`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                user_id: userId,
                content_id: contentId,
                feedback
            }),
        });
        return res.json();
    },

    getHistory: async (userId: string) => {
        try {
            const res = await fetch(`${API_BASE_URL}/user/history/${userId}`);
            if (!res.ok) return [];
            return res.json();
        } catch (e) {
            console.error("History Fetch Error:", e);
            return [];
        }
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
    searchContent: async (query: string, userId?: string, category?: string, difficulty?: string, deepResearch?: boolean) => {
        const params = new URLSearchParams({ query });
        if (userId) params.append("user_id", userId);
        if (category) params.append("category", category);
        if (difficulty) params.append("difficulty", difficulty);
        if (deepResearch) params.append("deep_research", "true");

        try {
            const res = await fetch(`${API_BASE_URL}/content/search?${params}`);
            if (!res.ok) throw new Error(`Search failed: ${res.statusText}`);
            return res.json();
        } catch (e) {
            console.error("Content Search Error:", e);
            return { results: [], user_state: {} };
        }
    },

    getRecommendations: async (userId: string, limit: number = 15) => {
        try {
            const res = await fetch(`${API_BASE_URL}/recommendations?user_id=${userId}&limit=${limit}`);
            if (!res.ok) throw new Error("Recommendations request failed");
            return res.json();
        } catch (e) {
            console.error("Recommendations Error:", e);
            return { results: [], user_state: {} };
        }
    },

    // --- Narrative Engine ---
    getArcs: async (userId: string) => {
        const res = await fetch(`${API_BASE_URL}/narrative/arcs/${userId}`);
        return res.json();
    },

    getArc: async (arcId: string) => {
        const res = await fetch(`${API_BASE_URL}/narrative/arc/${arcId}`);
        return res.json();
    },

    completeStep: async (stepId: string) => {
        const res = await fetch(`${API_BASE_URL}/narrative/step/${stepId}/complete`, {
            method: "POST"
        });
        return res.json();
    },

    generateArc: async (userId: string, topic: string) => {
        const res = await fetch(`${API_BASE_URL}/narrative/arc/generate`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ user_id: userId, topic })
        });
        return res.json();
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
