"use client";

import { useEffect, useRef } from "react";
import { api } from "@/lib/api";
import { useDigitalTwinStore } from "@/store/digital-twin";
import { useAuthStore } from "@/store/auth";

export function BioSensor() {
    const lastScrollY = useRef(0);
    const lastScrollTime = useRef(Date.now());
    const scrollSpeedAccumulator = useRef<number[]>([]);
    const lastScrollSpeed = useRef(0); // Added ref for last scroll speed
    const lastClickDelay = useRef(0); // Added ref for last click delay

    const { user } = useAuthStore(); // Added useAuthStore hook
    const { updateState } = useDigitalTwinStore(); // Changed from updateTwin to updateState and destructuring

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
                    updateState(state); // Changed from updateTwin to updateState
                    console.log("📡 [Mock Mode] Synced State:", state);
                } catch (e) {
                    console.error("Mock Sync Failed:", e);
                }
                return;
            }

            // 1. Get User
            if (!user?.user_id) return;

            // Calculate average scroll speed
            const speeds = scrollSpeedAccumulator.current;
            const avgSpeed = speeds.length > 0
                ? speeds.reduce((a, b) => a + b, 0) / speeds.length
                : 0;

            // Mock click delay for now
            const mockClickDelay = Math.random() * 200;

            try {
                // 1. Send to Backend Bio-Sensor
                const newState = await api.updateTelemetry(user.user_id, avgSpeed, mockClickDelay, maxScrollDepth.current);

                // 2. Update Local Store
                updateState(newState);

                console.log("📡 Bio-Sensor Telemetry Sent:", { avgSpeed, newState });
            } catch (e) {
                console.error("Bio-Sensor Sync Failed:", e);
            }

            // Reset accumulator
            scrollSpeedAccumulator.current = [];
        }, 2000);

        return () => clearInterval(interval);
    }, [updateState, user?.user_id]);

    const maxScrollDepth = useRef(0);

    // Track Scroll Physics & Depth
    useEffect(() => {
        const handleScroll = () => {
            const currentY = window.scrollY;
            const currentTime = Date.now();
            const timeDiff = currentTime - lastScrollTime.current;

            // Calculate Depth
            const totalHeight = document.documentElement.scrollHeight - window.innerHeight;
            const currentDepth = totalHeight > 0 ? (currentY / totalHeight) * 100 : 0;
            if (currentDepth > maxScrollDepth.current) {
                maxScrollDepth.current = currentDepth;
            }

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
