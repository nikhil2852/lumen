"use client";

import { useEffect, useState, useRef } from "react";
import { motion, useMotionValue, animate, AnimatePresence } from "framer-motion";
import { useDigitalTwinStore } from "@/store/digital-twin";
import { cn } from "@/lib/utils";

export function ReflectiveCursor() {
    const { mode, focus, setCursorIdle } = useDigitalTwinStore();
    const [cursorState, setCursorState] = useState<'default' | 'pointer' | 'text'>('default');
    const [isIdle, setIsIdle] = useState(false);
    const [isVisible, setIsVisible] = useState(false);

    // Raw Motion Values for Zero-Lag Active Movement
    const cursorX = useMotionValue(0);
    const cursorY = useMotionValue(0);
    const bloomValue = useMotionValue(0); // 0 (active) to 1 (full idle bloom)
    const burstValue = useMotionValue(0); // For brief interaction flashes

    // Animation Controllers for Homing
    const homingX = useRef<any>(null);
    const homingY = useRef<any>(null);

    const isIdleRef = useRef(false);
    const lastManualPos = useRef({ x: 0, y: 0 });
    const idleTimerRef = useRef<NodeJS.Timeout | null>(null);

    // Sync Store
    useEffect(() => {
        setCursorIdle(isIdle);
    }, [isIdle, setCursorIdle]);

    useEffect(() => {
        if (typeof window === "undefined") return;

        const stopHoming = () => {
            if (homingX.current) {
                homingX.current.stop();
                homingX.current = null;
            }
            if (homingY.current) {
                homingY.current.stop();
                homingY.current = null;
            }
        };

        const resetIdleTimer = () => {
            if (idleTimerRef.current) clearTimeout(idleTimerRef.current);
            idleTimerRef.current = setTimeout(() => {
                isIdleRef.current = true;
                setIsIdle(true);

                // Cinematic Bloom In
                animate(bloomValue, 1, { duration: 1.5, ease: "easeOut" });

                // Start Homing Animation
                const logo = useDigitalTwinStore.getState().logoPosition;
                if (logo) {
                    homingX.current = animate(cursorX, logo.x, {
                        type: "spring",
                        damping: 30,
                        stiffness: 80,
                        mass: 1
                    });
                    homingY.current = animate(cursorY, logo.y, {
                        type: "spring",
                        damping: 30,
                        stiffness: 80,
                        mass: 1
                    });
                }
            }, 3000); // 3 seconds of stillness
        };

        const handleInteraction = (e?: any) => {
            const wasIdle = isIdleRef.current;
            stopHoming();
            isIdleRef.current = false;
            setIsIdle(false);

            // Interaction Burst: Light "exploding" back to active state
            if (wasIdle) {
                animate(bloomValue, 0, { duration: 0.4 });
                animate(burstValue, [1, 0], { duration: 0.6, times: [0, 1] });
            } else {
                bloomValue.set(0);
            }

            // Mouse Movement Tracking: Viewport coordinates
            if (e?.type === "mousemove") {
                lastManualPos.current = { x: e.clientX, y: e.clientY };
                cursorX.set(e.clientX);
                cursorY.set(e.clientY);
            } else if (wasIdle) {
                // ONLY snap back if we were actually docked
                cursorX.set(lastManualPos.current.x);
                cursorY.set(lastManualPos.current.y);
            }

            resetIdleTimer();
        };

        const onMouseMove = (e: MouseEvent) => {
            // Threshold for interaction
            if (Math.abs(e.clientX - lastManualPos.current.x) > 0.1 ||
                Math.abs(e.clientY - lastManualPos.current.y) > 0.1) {
                handleInteraction(e);
            }

            // Hover state logic
            const target = e.target as HTMLElement;
            if (!target) return;
            const computedStyle = window.getComputedStyle(target);
            const isClickable = target.tagName === "BUTTON" || target.tagName === "A" ||
                target.closest('button') || target.closest('a') ||
                computedStyle.cursor === 'pointer';
            const isText = target.tagName === "INPUT" || target.tagName === "TEXTAREA" ||
                computedStyle.cursor === 'text';

            setCursorState(isClickable ? 'pointer' : isText ? 'text' : 'default');
        };

        // Initialize
        const initX = window.innerWidth / 2;
        const initY = window.innerHeight / 2;
        lastManualPos.current = { x: initX, y: initY };
        cursorX.set(initX);
        cursorY.set(initY);
        setIsVisible(true);

        const events = ["scroll", "wheel", "keydown", "mousedown", "touchstart"];
        window.addEventListener("mousemove", onMouseMove, { passive: true });
        events.forEach(ev => window.addEventListener(ev, handleInteraction, { capture: true, passive: true }));

        resetIdleTimer();

        return () => {
            window.removeEventListener("mousemove", onMouseMove);
            events.forEach(ev => window.removeEventListener(ev, handleInteraction, { capture: true }));
            if (idleTimerRef.current) clearTimeout(idleTimerRef.current);
            stopHoming();
        };
    }, [cursorX, cursorY]);

    // Update Docked Position: If layout shifts while idle, keep docking
    useEffect(() => {
        if (!isIdle) return;

        const syncDock = () => {
            const logo = useDigitalTwinStore.getState().logoPosition;
            if (logo && isIdleRef.current) {
                // During scroll while idle, we want a tighter stick
                cursorX.set(logo.x);
                cursorY.set(logo.y);
            }
        };

        window.addEventListener("scroll", syncDock, { passive: true });
        window.addEventListener("resize", syncDock, { passive: true });

        return () => {
            window.removeEventListener("scroll", syncDock);
            window.removeEventListener("resize", syncDock);
        };
    }, [isIdle, cursorX, cursorY]);


    const isFocus = (focus > 0.7 && mode === 'focus') || mode === 'focus';
    const isRest = mode === 'rest';
    const isImmersion = mode === 'immersion';

    if (!isVisible) return null;

    return (
        <motion.div
            className="fixed top-0 left-0 pointer-events-none z-[9999] mix-blend-screen flex items-center justify-center"
            style={{
                x: cursorX,
                y: cursorY,
                translateX: "-50%",
                translateY: "-50%",
            }}
        >
            {/* Energy Bloom Circle (Visible primarily during homing/docking) */}
            <motion.div
                style={{
                    scale: bloomValue,
                    opacity: bloomValue
                }}
                className={cn(
                    "absolute w-12 h-12 rounded-full blur-xl",
                    isFocus ? "bg-cyan-400" : isRest ? "bg-amber-400" : isImmersion ? "bg-purple-400" : "bg-white"
                )}
            />

            {/* Interaction Burst Flash */}
            <motion.div
                style={{
                    scale: burstValue,
                    opacity: burstValue
                }}
                className={cn(
                    "absolute w-24 h-24 rounded-full blur-2xl border-2",
                    isFocus ? "border-cyan-400 bg-cyan-400/20" :
                        isRest ? "border-amber-400 bg-amber-400/20" :
                            isImmersion ? "border-purple-400 bg-purple-400/20" :
                                "border-white bg-white/20"
                )}
            />

            <motion.div
                animate={{
                    scale: isIdle ? 0.4 : (cursorState === 'pointer' ? 1.5 : 1),
                    rotate: isIdle ? 180 : 0
                }}
                transition={{ type: "spring", stiffness: 400, damping: 30 }}
                className="relative flex items-center justify-center"
            >
                {/* Core Morphing Glow */}
                <motion.div
                    animate={{
                        opacity: isIdle ? 0.8 : (cursorState === 'pointer' ? 0.6 : 0.4),
                        scale: isIdle ? 1.5 : 1.2,
                    }}
                    className={cn(
                        "absolute inset-0 blur-md transition-colors duration-500 rounded-full",
                        isFocus ? "bg-cyan-500" : isRest ? "bg-amber-500" : isImmersion ? "bg-purple-500" : "bg-white"
                    )}
                />

                {/* Main Cursor Icon */}
                <motion.div
                    animate={{
                        opacity: isIdle ? 0.4 : 1,
                        scale: isIdle ? 0.5 : 1
                    }}
                    className="relative flex items-center justify-center"
                >
                    {cursorState === 'text' ? (
                        <div className={cn(
                            "h-5 w-[1.5px] transition-colors duration-300 shadow-[0_0_8px_currentColor]",
                            isFocus ? "bg-cyan-400 text-cyan-400" :
                                isRest ? "bg-amber-400 text-amber-400" :
                                    isImmersion ? "bg-purple-400 text-purple-400" :
                                        "bg-white text-white"
                        )} />
                    ) : (
                        <svg viewBox="0 0 24 24" className={cn(
                            "w-5 h-5 transition-colors duration-300 drop-shadow-[0_0_10px_currentColor]",
                            isFocus ? "text-cyan-400" : isRest ? "text-amber-400" : isImmersion ? "text-purple-400" : "text-white"
                        )}>
                            <path fill="currentColor" d="M12 0L14.59 9.41L24 12L14.59 14.59L12 24L9.41 14.59L0 12L9.41 9.41L12 0Z" />
                        </svg>
                    )}
                </motion.div>
            </motion.div>
        </motion.div>
    );
}
