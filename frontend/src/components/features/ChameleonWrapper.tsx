"use client";

import { useDigitalTwinStore } from "@/store/digital-twin";
import { motion } from "framer-motion";
import { useEffect } from "react";
import { cn } from "@/lib/utils";

interface ChameleonWrapperProps {
    children: React.ReactNode;
    className?: string;
}

export function ChameleonWrapper({ children, className }: ChameleonWrapperProps) {
    const { mode, theme } = useDigitalTwinStore();

    useEffect(() => {
        // Sync theme with digital twin mode
        document.body.dataset.theme = mode;

        // Apply Generative CSS Variables
        if (theme?.css_variables) {
            Object.entries(theme.css_variables).forEach(([key, value]) => {
                document.documentElement.style.setProperty(key, value);
            });
        }
    }, [mode, theme]);

    return (
        <motion.div
            initial={false}
            animate={{}}
            className={cn("min-h-screen w-full relative overflow-hidden font-sans", className)}
        >
            {/* Scifi Grid Overlay for texture */}
            <div className="absolute inset-0 z-0 pointer-events-none opacity-[0.15] bg-[linear-gradient(rgba(255,255,255,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(255,255,255,0.03)_1px,transparent_1px)] bg-[size:40px_40px]" />

            <div className="relative z-10">
                {children}
            </div>
        </motion.div>
    );
}
