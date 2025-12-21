
"use client";

import { useDigitalTwinStore } from "@/store/digital-twin";
import { cn } from "@/lib/utils";
import { motion } from "framer-motion";
import { Brain, Activity, Battery, Zap } from "lucide-react";

export function DigitalTwinHUD() {
    const { fatigue, focus, mode } = useDigitalTwinStore();

    return (
        <motion.div
            initial={{ opacity: 0, scale: 0.9, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            className="fixed bottom-6 right-6 z-50 p-5 rounded-2xl border border-white/10 bg-black/60 backdrop-blur-2xl shadow-[0_0_30px_rgba(0,0,0,0.5)] w-72 text-white overflow-hidden ring-1 ring-white/5"
        >
            {/* Holographic Sheen */}
            <div className="absolute inset-0 bg-gradient-to-tr from-cyan-500/5 via-transparent to-purple-500/5 pointer-events-none" />

            <div className="relative flex items-center gap-3 mb-6">
                <div className="relative">
                    <div className={cn("absolute inset-0 bg-indigo-500 blur-md opacity-40 animate-pulse")} />
                    <div className="relative p-2.5 rounded-xl bg-indigo-500/20 text-indigo-300 ring-1 ring-indigo-500/30">
                        <Brain size={20} />
                    </div>
                </div>

                <div className="flex-1 min-w-0">
                    <h3 className="text-sm font-bold tracking-wider text-white/90">DIGITAL TWIN</h3>
                    <div className="flex items-center gap-2 mt-0.5">
                        <span className={cn("w-1.5 h-1.5 rounded-full animate-pulse",
                            mode === 'focus' ? "bg-indigo-400 shadow-[0_0_8px_#818cf8]" :
                                mode === 'rest' ? "bg-emerald-400 shadow-[0_0_8px_#34d399]" : "bg-cyan-400"
                        )} />
                        <p className="text-[10px] font-mono text-white/50 uppercase tracking-widest truncate">
                            {mode} PROTOCOL ACTIVE
                        </p>
                    </div>
                </div>
            </div>

            <div className="space-y-5 relative">
                {/* Focus Meter */}
                <div className="space-y-2 group">
                    <div className="flex justify-between text-[10px] font-mono text-cyan-300/70 tracking-wider">
                        <span className="flex items-center gap-1.5 uppercase"><Zap size={10} /> Neural Sync</span>
                        <span>{Math.round(focus * 100)}%</span>
                    </div>
                    <div className="h-2 w-full bg-black/40 rounded-full overflow-hidden border border-white/5 relative">
                        {/* Grid lines in bg */}
                        <div className="absolute inset-0 bg-[linear-gradient(90deg,transparent_20%,rgba(255,255,255,0.05)_21%,transparent_22%)] bg-[length:10px_100%]" />

                        <motion.div
                            className="h-full bg-gradient-to-r from-cyan-600 via-cyan-400 to-indigo-400 relative"
                            animate={{ width: `${focus * 100}%` }}
                            transition={{ type: "spring", stiffness: 40, damping: 10 }}
                        >
                            <div className="absolute right-0 top-0 bottom-0 w-[2px] bg-white/50 shadow-[0_0_10px_white]" />
                        </motion.div>
                    </div>
                </div>

                {/* Fatigue Meter */}
                <div className="space-y-2 group">
                    <div className="flex justify-between text-[10px] font-mono text-rose-300/70 tracking-wider">
                        <span className="flex items-center gap-1.5 uppercase"><Battery size={10} /> Cognitive Load</span>
                        <span>{Math.round(fatigue * 100)}%</span>
                    </div>
                    <div className="h-2 w-full bg-black/40 rounded-full overflow-hidden border border-white/5 relative">
                        <div className="absolute inset-0 bg-[linear-gradient(90deg,transparent_20%,rgba(255,255,255,0.05)_21%,transparent_22%)] bg-[length:10px_100%]" />

                        <motion.div
                            className={cn("h-full transition-colors relative",
                                fatigue > 0.7 ? "bg-gradient-to-r from-orange-600 to-rose-500" : "bg-gradient-to-r from-emerald-600 to-emerald-400"
                            )}
                            animate={{ width: `${fatigue * 100}%` }}
                            transition={{ type: "spring", stiffness: 40, damping: 10 }}
                        >
                            <div className="absolute right-0 top-0 bottom-0 w-[2px] bg-white/50 shadow-[0_0_10px_white]" />
                        </motion.div>
                    </div>
                </div>
            </div>
        </motion.div>
    );
}
