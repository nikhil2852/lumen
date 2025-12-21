"use client";

import { motion } from "framer-motion";
import { useDigitalTwinStore } from "@/store/digital-twin";
import { cn } from "@/lib/utils";
import { useEffect, useState, useRef } from "react";

export function LumenLogo() {
    const { mode, fatigue, setLogoPosition, isCursorIdle } = useDigitalTwinStore();
    const [glitchText, setGlitchText] = useState("LUMEN");
    const logoRef = useRef<HTMLDivElement>(null);

    // Update Logo Position for Cursor Homing
    const updatePosition = () => {
        if (logoRef.current) {
            const rect = logoRef.current.getBoundingClientRect();
            setLogoPosition({
                x: rect.left + rect.width / 2,
                y: rect.top + rect.height / 2
            });
        }
    };

    useEffect(() => {
        // Update position on mount and resize
        const timeout = setTimeout(updatePosition, 100);
        window.addEventListener("resize", updatePosition, { passive: true });

        return () => {
            clearTimeout(timeout);
            window.removeEventListener("resize", updatePosition);
        };
    }, []); // Only run once on mount

    // Update position specifically when cursor goes idle to ensure 100% accuracy
    useEffect(() => {
        if (isCursorIdle) {
            updatePosition();
        }
    }, [isCursorIdle]);

    // Glitch Effect Logic
    useEffect(() => {
        if (fatigue < 0.6) {
            setGlitchText("LUMEN");
            return;
        }

        const interval = setInterval(() => {
            if (Math.random() > 0.9) {
                const chars = "LUMEN_@#!?";
                const glitch = "LUMEN".split("").map((char, index) => {
                    if (Math.random() > 0.7) {
                        return chars[Math.floor(Math.random() * chars.length)];
                    }
                    return char;
                }).join("");
                setGlitchText(glitch);
                setTimeout(() => setGlitchText("LUMEN"), 100);
            }
        }, 2000);

        return () => clearInterval(interval);
    }, [fatigue]);

    const isFocus = mode === 'focus';
    const isRest = mode === 'rest';
    const isImmersion = mode === 'immersion';

    return (
        <div className="flex items-center gap-6">
            {/* The North Star Spark Icon */}
            <motion.div
                layoutId="lumen-spark"
                ref={logoRef}
                className="relative w-14 h-14 flex items-center justify-center"
            >
                {/* Glowing Aura */}
                <motion.div
                    animate={{
                        scale: isCursorIdle ? [1, 1.3, 1] : (isRest ? [1, 1.2, 1] : [1, 1.5, 1]),
                        opacity: isCursorIdle ? [0.6, 0.9, 0.6] : (isRest ? [0.3, 0.6, 0.3] : [0.5, 0.8, 0.5]),
                    }}
                    transition={{
                        duration: isCursorIdle ? 1.5 : (isFocus ? 0.5 : 3),
                        repeat: Infinity,
                        ease: "easeInOut"
                    }}
                    className={cn(
                        "absolute inset-0 rounded-full blur-xl",
                        isFocus ? "bg-cyan-500/40" :
                            isRest ? "bg-amber-500/30" :
                                isImmersion ? "bg-purple-500/40" :
                                    "bg-white/20"
                    )}
                />

                {/* The Spark Shape (SVG) */}
                <motion.svg
                    viewBox="0 0 24 24"
                    className={cn(
                        "w-full h-full drop-shadow-lg z-10 transition-colors duration-500",
                        isFocus ? "text-cyan-400 drop-shadow-[0_0_10px_rgba(34,211,238,0.8)]" :
                            isRest ? "text-amber-500" :
                                isImmersion ? "text-purple-400 drop-shadow-[0_0_10px_rgba(168,85,247,0.8)]" :
                                    "text-white"
                    )}
                    animate={{
                        rotate: (isFocus && !isCursorIdle) ? 360 : 0, // Stop rotation if cursor is docked
                        scale: isCursorIdle ? [1, 1.1, 1] : (isFocus ? [1, 0.9, 1] : 1)
                    }}
                    transition={{
                        rotate: { duration: 4, repeat: Infinity, ease: "linear" },
                        scale: { duration: isCursorIdle ? 1.5 : 0.2, repeat: Infinity, ease: "easeInOut" }
                    }}
                >
                    <path
                        fill="currentColor"
                        d="M12 0L14.59 9.41L24 12L14.59 14.59L12 24L9.41 14.59L0 12L9.41 9.41L12 0Z"
                    />
                </motion.svg>
            </motion.div>

            {/* The Text Label */}
            <motion.div
                layoutId="lumen-text"
                className="flex flex-col justify-center"
            >
                <span className={cn(
                    "font-bold text-4xl tracking-[0.15em] leading-none transition-colors duration-500 font-display",
                    isFocus ? "text-cyan-400 drop-shadow-[0_0_5px_rgba(34,211,238,0.8)]" :
                        isRest ? "text-amber-500/90" :
                            isImmersion ? "text-purple-400 drop-shadow-[0_0_5px_rgba(168,85,247,0.8)]" :
                                "text-white"
                )}>
                    {glitchText}
                </span>
                <span className={cn(
                    "text-[0.65rem] font-mono tracking-[0.3em] uppercase mt-1 transition-colors duration-500",
                    isFocus ? "text-cyan-500/60" :
                        isRest ? "text-amber-500/50" :
                            isImmersion ? "text-purple-500/60" :
                                "text-white/40"
                )}>
                    Illuminate Intelligently
                </span>
            </motion.div>
        </div>
    );
}
