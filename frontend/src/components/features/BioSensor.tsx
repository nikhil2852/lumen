
"use client";

import { useEffect, useRef } from "react";
import { api } from "@/lib/api";
import { useDigitalTwinStore } from "@/store/digital-twin";

export function BioSensor() {
    const lastScrollY = useRef(0);
    const lastScrollTime = useRef(Date.now());
    const scrollSpeedAccumulator = useRef<number[]>([]);
    const updateTwin = useDigitalTwinStore((state) => state.updateState);

    // Send telemetry to backend every 2 seconds
    useEffect(() => {
        const interval = setInterval(async () => {
            // Check for mock mode
            const isMockMode = new URLSearchParams(window.location.search).get("mock") === "true";

            if (isMockMode) {
                // Just poll state, don't send telemetry
                try {
                    const res = await fetch("http://localhost:8000/user/state");
                    const state = await res.json();
                    updateTwin(state);
                    console.log("📡 [Mock Mode] Synced State:", state);
                } catch (e) {
                    console.error("Mock Sync Failed:", e);
                }
                return;
            }

            // Calculate average scroll speed
            const speeds = scrollSpeedAccumulator.current;
            const avgSpeed = speeds.length > 0
                ? speeds.reduce((a, b) => a + b, 0) / speeds.length
                : 0;

            // Mock click delay for now (in a real app, track time between mousedown/up)
            const mockClickDelay = Math.random() * 200;

            // Always send telemetry to keep the connection alive and update states like 'Rest'
            try {
                // 1. Send to Backend Bio-Sensor
                const newState = await api.updateTelemetry(avgSpeed, mockClickDelay);

                // 2. Update Local Store
                updateTwin(newState);

                console.log("📡 Bio-Sensor Telemetry Sent:", { avgSpeed, newState });
            } catch (e) {
                console.error("Bio-Sensor Sync Failed:", e);
            }

            // Reset accumulator
            scrollSpeedAccumulator.current = [];
        }, 2000);

        return () => clearInterval(interval);
    }, [updateTwin]);

    // Track Scroll Physics
    useEffect(() => {
        const handleScroll = () => {
            const currentY = window.scrollY;
            const currentTime = Date.now();
            const timeDiff = currentTime - lastScrollTime.current;

            if (timeDiff > 50) { // Sampling rate
                const distance = Math.abs(currentY - lastScrollY.current);
                const speed = (distance / timeDiff) * 1000; // pixels per second

                scrollSpeedAccumulator.current.push(speed);

                lastScrollY.current = currentY;
                lastScrollTime.current = currentTime;
            }
        };

        window.addEventListener("scroll", handleScroll, { passive: true });
        return () => window.removeEventListener("scroll", handleScroll);
    }, []);

    return null; // Headless component
}
