"use client";

import { motion } from "framer-motion";
import { Brain, Cpu, Users, Activity, Sparkles, Zap, Bot, History } from "lucide-react";
import Link from "next/link";

export function DashboardHeader() {
    return (
        <div className="w-full max-w-6xl mx-auto mb-12 flex flex-col md:flex-row items-end justify-between gap-6">

            {/* Left: Main Heading & Status */}
            <div className="space-y-4">
                <motion.div
                    initial={{ opacity: 0, y: -20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="flex items-center gap-3"
                >
                    <div className="bg-cyan-500/10 border border-cyan-500/20 p-1.5 rounded-lg">
                        <Brain className="w-6 h-6 text-cyan-400" />
                    </div>
                    <h1 className="text-3xl font-bold tracking-widest text-white uppercase flex items-center gap-2">
                        Cognitive <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-purple-400">Nexus</span>
                    </h1>
                </motion.div>

                <div className="flex items-center gap-4 text-xs font-mono text-gray-400">
                    <div className="flex items-center gap-2 bg-white/5 border border-white/10 px-3 py-1.5 rounded-full">
                        <Activity size={12} className="text-emerald-400" />
                        <span>SYSTEM OPTIMAL</span>
                    </div>
                    <div className="flex items-center gap-2 bg-white/5 border border-white/10 px-3 py-1.5 rounded-full">
                        <Zap size={12} className="text-yellow-400" />
                        <span>LATENCY: 12ms</span>
                    </div>
                </div>
            </div>

            {/* Right: Active Models & Avatars */}
            <div className="flex items-center gap-6">

                {/* Active Models */}
                <div className="flex flex-col items-end gap-2">
                    <span className="text-[10px] font-mono text-gray-500 tracking-widest uppercase">Active Models</span>
                    <div className="flex -space-x-2">
                        {[
                            { name: 'GPT-4o', color: 'from-green-500 to-emerald-700' },
                            { name: 'Claude 3.5', color: 'from-orange-500 to-red-700' },
                            { name: 'Lumen-1B', color: 'from-cyan-500 to-blue-700' }
                        ].map((model, i) => (
                            <div key={i} className="relative group">
                                <div className={`w-8 h-8 rounded-full border-2 border-black bg-gradient-to-br ${model.color} flex items-center justify-center text-[8px] font-bold text-white shadow-lg`}>
                                    {model.name.charAt(0)}
                                </div>
                                {/* Tooltip */}
                                <div className="absolute -bottom-8 left-1/2 -translate-x-1/2 opacity-0 group-hover:opacity-100 transition-opacity bg-black/90 border border-white/10 text-[9px] px-2 py-1 rounded text-white whitespace-nowrap pointer-events-none">
                                    {model.name}
                                </div>
                            </div>
                        ))}
                    </div>
                </div>

                {/* Separator */}
                <div className="w-px h-10 bg-white/10" />

                {/* Users / Agents */}
                <div className="flex flex-col items-end gap-2">
                    <span className="text-[10px] font-mono text-gray-500 tracking-widest uppercase">Swarm Link</span>
                    <div className="flex items-center gap-3">
                        <Link href="/history" className="w-8 h-8 rounded-full border border-white/10 bg-white/5 flex items-center justify-center text-white/50 hover:text-white hover:bg-white/10 transition" title="Knowledge Vault">
                            <History size={14} />
                        </Link>
                        <div className="flex -space-x-2 overflow-hidden">
                            <img
                                src="https://api.dicebear.com/7.x/avataaars/svg?seed=Nikhil"
                                alt="User"
                                className="inline-block h-8 w-8 rounded-full ring-2 ring-black bg-white/10"
                            />
                            <img
                                src="https://api.dicebear.com/7.x/bottts/svg?seed=Agent1"
                                alt="Agent1"
                                className="inline-block h-8 w-8 rounded-full ring-2 ring-black bg-white/10 grayscale opacity-70"
                            />
                            <img
                                src="https://api.dicebear.com/7.x/bottts/svg?seed=Agent2"
                                alt="Agent2"
                                className="inline-block h-8 w-8 rounded-full ring-2 ring-black bg-white/10 grayscale opacity-70"
                            />
                        </div>
                        <button className="w-8 h-8 rounded-full border border-white/10 bg-white/5 flex items-center justify-center text-white/50 hover:text-white hover:bg-white/10 transition">
                            <Users size={14} />
                        </button>
                    </div>
                </div>

            </div>
        </div>
    );
}
