"use client";

import { useEffect, useRef } from "react";
import { api } from "@/lib/api";
import { useDigitalTwinStore } from "@/store/digital-twin";
import { useAuthStore } from "@/store/auth";

export function BioSensor() {
    // Buffers
    const interactionBuffer = useRef<any[]>([]);
    const scrollSpeedAccumulator = useRef<number[]>([]);

    // State Tracking
    const lastScrollY = useRef(0);
    const lastScrollTime = useRef(Date.now());
    const maxScrollDepth = useRef(0);

    const { user } = useAuthStore();
    const { updateState } = useDigitalTwinStore();

    // 1. Flush Telemetry Every 10s
    useEffect(() => {
        const interval = setInterval(async () => {
            if (!user?.user_id) return;

            // Calculate aggregated sensor data
            const speeds = scrollSpeedAccumulator.current;
            const avgSpeed = speeds.length > 0 ? speeds.reduce((a, b) => a + b, 0) / speeds.length : 0;

            const sensorData = {
                scroll_speed: avgSpeed,
                scroll_depth: maxScrollDepth.current,
                click_delay: Math.random() * 200, // Placeholder
                click_latency_variance: 0.0
            };

            const payload = {
                interactions: [...interactionBuffer.current],
                sensor_data: sensorData
            };

            // Only send if there's activity
            if (payload.interactions.length > 0 || avgSpeed > 0) {
                try {
                    const newState = await api.updateTelemetryBatch(
                        user.user_id,
                        payload.interactions,
                        payload.sensor_data
                    );
                    updateState(newState);
                    console.log("📡 Batch Telemetry Sent:", { count: payload.interactions.length, speed: avgSpeed });
                } catch (e) {
                    console.error("Telemetry Sync Failed:", e);
                }
            }

            // Clear buffers
            interactionBuffer.current = [];
            scrollSpeedAccumulator.current = [];

        }, 10000); // 10s Interval

        return () => clearInterval(interval);
    }, [user?.user_id, updateState]);

    // 2. Track Scroll Physics
    useEffect(() => {
        const handleScroll = () => {
            const currentY = window.scrollY;
            const currentTime = Date.now();
            const timeDiff = currentTime - lastScrollTime.current;

            const totalHeight = document.documentElement.scrollHeight - window.innerHeight;
            const currentDepth = totalHeight > 0 ? (currentY / totalHeight) * 100 : 0;
            if (currentDepth > maxScrollDepth.current) maxScrollDepth.current = currentDepth;

            if (timeDiff > 50) {
                const distance = Math.abs(currentY - lastScrollY.current);
                const speed = (distance / timeDiff) * 1000;
                scrollSpeedAccumulator.current.push(speed);
                lastScrollY.current = currentY;
                lastScrollTime.current = currentTime;
            }
        };

        const handleInteraction = (e: MouseEvent | KeyboardEvent) => {
            // We can push raw events here if needed, or specific component interactions
            // For now, let's just track activity variance
        };

        window.addEventListener("scroll", handleScroll, { passive: true });
        // window.addEventListener("click", handleInteraction);

        return () => {
            window.removeEventListener("scroll", handleScroll);
            // window.removeEventListener("click", handleInteraction);
        };
    }, []);

    return null;
}
