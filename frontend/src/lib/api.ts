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

    // --- Bio-Sensor & Twin ---
    updateTelemetry: async (scrollSpeed: number, clickDelay: number) => {
        const res = await fetch(`${API_BASE_URL}/user/telemetry`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ scroll_speed: scrollSpeed, click_delay: clickDelay }),
        });
        return res.json();
    },

    getUserState: async () => {
        const res = await fetch(`${API_BASE_URL}/user/state`);
        return res.json();
    },

    // --- Content ---
    searchContent: async (query: string, category?: string, difficulty?: string) => {
        const params = new URLSearchParams({ query });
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
    getTheme: async (contentId: string) => {
        const res = await fetch(`${API_BASE_URL}/ui/theme`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ content_id: contentId })
        });
        return res.json();
    },
};
