"use client";

import { motion } from "framer-motion";
import { useEffect, useState } from "react";
import { cn } from "@/lib/utils";

export function LoadingScreen({ onComplete }: { onComplete: () => void }) {
    const [progress, setProgress] = useState(0);

    // Determine phase based on progress
    const phase = progress < 25 ? 'default' : progress < 50 ? 'focus' : progress < 75 ? 'immersion' : 'rest';


    const config = {
        default: {
            color: "text-white",
            glow: "bg-white/20",
            shadow: "drop-shadow-[0_0_10px_rgba(255,255,255,0.5)]",
            bar: "bg-white",
            barShadow: "shadow-[0_0_15px_rgba(255,255,255,0.8)]",
            label: "INITIALIZING KERNEL",
            labelColor: "text-white/80"
        },
        focus: {
            color: "text-cyan-400",
            glow: "bg-cyan-500/20",
            shadow: "drop-shadow-[0_0_20px_rgba(34,211,238,0.6)]",
            bar: "bg-cyan-400",
            barShadow: "shadow-[0_0_15px_rgba(34,211,238,0.8)]",
            label: "LOADING FOCUS CORES",
            labelColor: "text-cyan-500/80"
        },
        immersion: {
            color: "text-purple-400",
            glow: "bg-purple-500/20",
            shadow: "drop-shadow-[0_0_20px_rgba(168,85,247,0.6)]",
            bar: "bg-purple-400",
            barShadow: "shadow-[0_0_15px_rgba(168,85,247,0.8)]",
            label: "SYNCING NEURAL LINK",
            labelColor: "text-purple-500/80"
        },
        rest: {
            color: "text-amber-400",
            glow: "bg-amber-500/20",
            shadow: "drop-shadow-[0_0_20px_rgba(251,191,36,0.6)]",
            bar: "bg-amber-400",
            barShadow: "shadow-[0_0_15px_rgba(251,191,36,0.8)]",
            label: "CALIBRATING REST STATE",
            labelColor: "text-amber-500/80"
        }
    };

    const current = config[phase];

    useEffect(() => {
        const interval = setInterval(() => {
            setProgress((prev: number) => {
                if (prev >= 100) {
                    clearInterval(interval);
                    setTimeout(onComplete, 800); // Slightly longer hold on final state
                    return 100;
                }
                return prev + Math.random() * 2; // Slower increment to see phases
            });
        }, 50);

        return () => clearInterval(interval);
    }, [onComplete]);

    return (
        <motion.div
            className="fixed inset-0 z-[10000] bg-black flex flex-col items-center justify-center font-mono"
            initial={{ opacity: 1 }}
            exit={{ opacity: 0, transition: { duration: 0.8, ease: "easeInOut" } }}
        >
            {/* Shared Transition Logo Elements */}
            <div className="flex flex-col items-center gap-8 mb-16">
                <motion.div
                    layoutId="lumen-spark"
                    className="relative w-24 h-24 flex items-center justify-center"
                    transition={{ duration: 1, ease: "easeInOut" }}
                >
                    {/* Dynamic Glow */}
                    <div className={cn("absolute inset-0 rounded-full blur-2xl animate-pulse transition-colors duration-500", current.glow)} />

                    {/* Dynamic SVG */}
                    <svg viewBox="0 0 24 24" className={cn("w-full h-full transition-colors duration-500", current.color, current.shadow)}>
                        <path fill="currentColor" d="M12 0L14.59 9.41L24 12L14.59 14.59L12 24L9.41 14.59L0 12L9.41 9.41L12 0Z" />
                    </svg>
                </motion.div>

                <motion.div layoutId="lumen-text" className="flex flex-col items-center">
                    <span className={cn(
                        "font-bold text-6xl tracking-[0.15em] leading-none font-display transition-colors duration-500",
                        current.color,
                        current.shadow
                    )}>
                        LUMEN
                    </span>
                </motion.div>
            </div>

            <div className="relative w-64 h-1 bg-white/10 rounded-full overflow-hidden mb-4">
                <motion.div
                    className={cn("h-full transition-colors duration-300", current.bar, current.barShadow)}
                    style={{ width: `${progress}%` }}
                />
            </div>

            <div className={cn("flex items-center justify-between w-64 text-xs tracking-widest transition-colors duration-300", current.labelColor)}>
                <span>{current.label}</span>
                <span>{Math.floor(progress)}%</span>
            </div>

            {/* Decorative Grid or Glitch Elements */}
            <div className="absolute inset-0 pointer-events-none opacity-20 bg-[url('/grid.svg')] bg-center [mask-image:linear-gradient(to_bottom,transparent,black)]" />
        </motion.div>
    );
}
