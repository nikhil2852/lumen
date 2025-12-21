import { useRef, useEffect } from "react";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/auth";

export function useDwellTracker(contentId: string) {
    const startTime = useRef<number | null>(null);
    const { user } = useAuthStore();

    useEffect(() => {
        const observer = new IntersectionObserver(
            (entries) => {
                entries.forEach((entry) => {
                    if (entry.isIntersecting) {
                        // Started viewing
                        startTime.current = Date.now();
                    } else if (startTime.current) {
                        // Stopped viewing - log it
                        const dwellTime = (Date.now() - startTime.current) / 1000;
                        if (dwellTime > 0.5 && user?.user_id) { // Only log if > 0.5s to avoid noise
                            api.logInteraction({
                                user_id: user.user_id,
                                content_id: contentId,
                                interaction_type: "view",
                                dwell_time_seconds: dwellTime,
                                timestamp: new Date().toISOString()
                            });
                        }
                        startTime.current = null;
                    }
                });
            },
            { threshold: 0.5 } // 50% visibility required
        );

        const element = document.getElementById(`content-${contentId}`);
        if (element) {
            observer.observe(element);
        }

        return () => {
            if (element) observer.unobserve(element);
        };
    }, [contentId, user?.user_id]);

    const trackClick = () => {
        if (!user?.user_id) return;
        api.logInteraction({
            user_id: user.user_id,
            content_id: contentId,
            interaction_type: "click",
            is_external_click: true,
            timestamp: new Date().toISOString()
        });
    };

    return { trackClick };
}
