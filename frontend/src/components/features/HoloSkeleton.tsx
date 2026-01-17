"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

export function HoloSkeleton({ index, activeStyle }: { index: number; activeStyle: any }) {
    return (
        <motion.div
            initial={{ opacity: 0, scale: 0.9, y: 50 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            transition={{ delay: index * 0.05, type: "spring", stiffness: 100 }}
            className="group relative h-full min-h-[300px]"
        >
            <div className="relative h-full bg-black/20 backdrop-blur-md border border-white/5 rounded-[18px] overflow-hidden flex flex-col">
                {/* Header Area Skeleton */}
                <div className="h-40 relative overflow-hidden bg-white/5 animate-pulse">
                    <div className="absolute top-4 left-4 w-8 h-8 rounded-full bg-white/10" />
                    <div className="absolute top-4 right-4 w-20 h-6 rounded-full bg-white/10" />
                </div>

                {/* Content Skeleton */}
                <div className="p-5 flex-1 flex flex-col gap-3">
                    <div className="h-6 w-3/4 bg-white/10 rounded animate-pulse" />
                    <div className="space-y-2">
                        <div className="h-3 w-full bg-white/5 rounded animate-pulse" />
                        <div className="h-3 w-full bg-white/5 rounded animate-pulse" />
                        <div className="h-3 w-2/3 bg-white/5 rounded animate-pulse" />
                    </div>

                    <div className="mt-auto pt-4 flex items-center justify-between border-t border-white/5">
                        <div className="flex gap-2">
                            <div className="w-12 h-4 bg-white/5 rounded" />
                            <div className="w-12 h-4 bg-white/5 rounded" />
                        </div>
                        <div className="w-6 h-6 rounded-full bg-white/10" />
                    </div>
                </div>
            </div>
        </motion.div>
    );
}
