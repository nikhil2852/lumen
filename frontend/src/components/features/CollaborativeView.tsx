"use client";

import { motion } from "framer-motion";
import { Users, Share2, Globe, Wifi } from "lucide-react";

export function CollaborativeView() {
    return (
        <div className="w-full h-full min-h-[400px] flex items-center justify-center relative overflow-hidden rounded-3xl border border-white/10 bg-black/40 backdrop-blur-xl group">

            {/* Background Grid Animation */}
            <div className="absolute inset-0 bg-[linear-gradient(rgba(0,0,0,0)_1px,transparent_1px),linear-gradient(90deg,rgba(0,0,0,0)_1px,transparent_1px)] bg-[size:40px_40px] [mask-image:radial-gradient(ellipse_60%_60%_at_50%_50%,#000_70%,transparent_100%)] opacity-20" />

            <div className="relative z-10 text-center space-y-6 max-w-md p-8">
                <div className="relative inline-block">
                    <div className="absolute -inset-4 bg-purple-500/20 rounded-full blur-xl animate-pulse" />
                    <div className="relative w-24 h-24 rounded-full bg-black/50 border border-white/10 flex items-center justify-center mx-auto">
                        <Users className="w-10 h-10 text-purple-400" />
                    </div>
                    {/* Orbiting nodes */}
                    <motion.div
                        animate={{ rotate: 360 }}
                        transition={{ duration: 10, repeat: Infinity, ease: "linear" }}
                        className="absolute inset-0 rounded-full border border-dashed border-white/10"
                    />
                    <motion.div
                        animate={{ rotate: -360 }}
                        transition={{ duration: 15, repeat: Infinity, ease: "linear" }}
                        className="absolute -inset-4 rounded-full border border-dotted border-white/5"
                    />
                </div>

                <div className="space-y-2">
                    <h3 className="text-2xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-purple-400 via-pink-400 to-purple-400">
                        NEURAL LINK OFFLINE
                    </h3>
                    <p className="text-gray-400 font-mono text-sm leading-relaxed">
                        Collaborative constellation nodes are currently initializing. Establish a connection to share cognitive patterns.
                    </p>
                </div>

                <div className="flex justify-center gap-4">
                    <button className="px-6 py-2 bg-purple-500/10 hover:bg-purple-500/20 border border-purple-500/20 text-purple-300 rounded-full text-xs font-bold tracking-widest uppercase transition-all flex items-center gap-2 hover:scale-105 active:scale-95">
                        <Wifi className="w-3 h-3" />
                        Init Link
                    </button>
                    <button className="px-6 py-2 bg-white/5 hover:bg-white/10 border border-white/10 text-white rounded-full text-xs font-bold tracking-widest uppercase transition-all flex items-center gap-2 hover:scale-105 active:scale-95">
                        <Globe className="w-3 h-3" />
                        Global Net
                    </button>
                </div>
            </div>
        </div>
    );
}
