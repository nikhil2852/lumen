"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { Settings, Sliders, Activity, Brain, User, Save, RefreshCw } from "lucide-react";
import { useAuthStore } from "@/store/auth";

export function RecommendationsControl() {
    const { user } = useAuthStore();
    const [weights, setWeights] = useState({
        serendipity: 50,
        precision: 80,
        complexity: 30,
    });

    const [activeAgents, setActiveAgents] = useState({
        movies: true,
        books: true,
        videos: true,
        podcasts: false,
    });

    const handleWeightChange = (key: keyof typeof weights, value: number) => {
        setWeights(prev => ({ ...prev, [key]: value }));
    };

    const toggleAgent = (key: keyof typeof activeAgents) => {
        setActiveAgents(prev => ({ ...prev, [key]: !prev[key] }));
    };

    const handleApply = async () => {
        try {
            const response = await fetch('/api/user/preferences', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: user?.user_id || 'test_user',
                    weights: {
                        serendipity: weights.serendipity / 100,
                        precision: weights.precision / 100,
                        complexity: weights.complexity / 100
                    }
                })
            });
            if (response.ok) {
                console.log('Settings applied successfully');
            }
        } catch (error) {
            console.error('Failed to apply settings:', error);
        }
    };

    const handleReset = () => {
        setWeights({
            serendipity: 50,
            precision: 80,
            complexity: 50,
        });
    };

    return (
        <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="w-80 p-6 bg-black/60 backdrop-blur-xl border border-white/10 rounded-2xl space-y-8 font-mono"
        >
            <div className="flex items-center gap-2 text-cyan-400 border-b border-white/10 pb-4">
                <Brain className="w-5 h-5" />
                <h2 className="text-lg font-bold tracking-widest uppercase">Reality Tuner</h2>
            </div>

            {/* Neural Weights Section */}
            <div className="space-y-6">
                <div className="flex items-center gap-2 text-white/60 text-xs tracking-wider uppercase">
                    <Sliders className="w-3 h-3" />
                    <span>Neural Weights</span>
                </div>

                <div className="space-y-4">
                    {Object.entries(weights).map(([key, value]) => (
                        <div key={key} className="space-y-2 group">
                            <div className="flex justify-between text-xs text-gray-400 group-hover:text-cyan-300 transition-colors">
                                <span className="uppercase">{key}</span>
                                <span className="font-bold">{value}%</span>
                            </div>
                            <input
                                type="range"
                                min="0"
                                max="100"
                                value={value}
                                onChange={(e) => handleWeightChange(key as keyof typeof weights, parseInt(e.target.value))}
                                className="w-full h-1 bg-white/10 rounded-lg appearance-none cursor-pointer [&::-webkit-slider-thumb]:appearance-none [&::-webkit-slider-thumb]:w-3 [&::-webkit-slider-thumb]:h-3 [&::-webkit-slider-thumb]:rounded-full [&::-webkit-slider-thumb]:bg-cyan-500 hover:[&::-webkit-slider-thumb]:scale-125 hover:[&::-webkit-slider-thumb]:shadow-[0_0_10px_#22d3ee] transition-all"
                            />
                        </div>
                    ))}
                </div>
            </div>

            {/* Active Agents Section */}
            <div className="space-y-4">
                <div className="flex items-center gap-2 text-white/60 text-xs tracking-wider uppercase">
                    <Activity className="w-3 h-3" />
                    <span>Active Agents</span>
                </div>

                <div className="grid grid-cols-2 gap-3">
                    {Object.entries(activeAgents).map(([key, isActive]) => (
                        <button
                            key={key}
                            onClick={() => toggleAgent(key as keyof typeof activeAgents)}
                            className={`px-3 py-2 rounded-lg text-xs font-bold border transition-all duration-300 flex items-center justify-between ${isActive
                                ? 'bg-cyan-500/10 border-cyan-500/50 text-cyan-400 shadow-[0_0_10px_rgba(34,211,238,0.1)]'
                                : 'bg-white/5 border-white/5 text-gray-500 hover:border-white/20'
                                }`}
                        >
                            <span className="uppercase">{key}</span>
                            <div className={`w-1.5 h-1.5 rounded-full ${isActive ? 'bg-cyan-400 shadow-[0_0_5px_#22d3ee]' : 'bg-gray-600'}`} />
                        </button>
                    ))}
                </div>
            </div>

            {/* Actions */}
            <div className="pt-4 flex gap-3">
                <button
                    onClick={handleReset}
                    className="flex-1 py-2 bg-white/5 hover:bg-white/10 border border-white/10 hover:border-white/20 rounded-lg text-xs font-bold text-white transition-all flex items-center justify-center gap-2"
                >
                    <RefreshCw className="w-3 h-3" />
                    RESET
                </button>
                <button
                    onClick={handleApply}
                    className="flex-1 py-2 bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 rounded-lg text-xs font-bold text-white shadow-lg shadow-cyan-900/20 transition-all flex items-center justify-center gap-2"
                >
                    <Save className="w-3 h-3" />
                    APPLY
                </button>
            </div>
        </motion.div>
    );
}
