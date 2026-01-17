"use client";

import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import { useAuthStore } from "@/store/auth";
import { motion } from "framer-motion";
import { ArrowLeft, Clock, ThumbsUp, ThumbsDown, Sparkles } from "lucide-react";
import Link from "next/link";
import { cn } from "@/lib/utils";

interface HistoryItem {
    content_id: string;
    interaction: string;
    feedback: string | null;
    timestamp: string;
    metadata: any;
    // Mock details since we don't have full content lookup yet in history endpoint
    title?: string;
    description?: string;
}

export default function HistoryPage() {
    const { user } = useAuthStore();
    const [history, setHistory] = useState<HistoryItem[]>([]);
    const [isLoading, setIsLoading] = useState(true);

    useEffect(() => {
        if (user?.user_id) {
            api.getHistory(user.user_id).then(data => {
                if (Array.isArray(data)) {
                    setHistory(data);
                } else {
                    console.error("Invalid history format:", data);
                    setHistory([]);
                }
                setIsLoading(false);
            });
        }
    }, [user?.user_id]);

    return (
        <main className="min-h-screen bg-black text-white p-6 md:p-12 relative overflow-hidden">
            {/* Ambient Background */}
            <div className="fixed inset-0 pointer-events-none z-0">
                <div className="absolute top-0 right-0 w-[500px] h-[500px] bg-purple-900/20 rounded-full blur-[100px]" />
                <div className="absolute bottom-0 left-0 w-[500px] h-[500px] bg-cyan-900/10 rounded-full blur-[100px]" />
            </div>

            <div className="max-w-4xl mx-auto relative z-10">

                {/* Header */}
                <div className="flex items-center gap-4 mb-12">
                    <Link href="/" className="p-3 bg-white/5 hover:bg-white/10 rounded-xl transition-colors border border-white/10">
                        <ArrowLeft className="w-5 h-5" />
                    </Link>
                    <div>
                        <h1 className="text-3xl font-bold tracking-tight">Knowledge Vault</h1>
                        <p className="text-white/40 text-sm mt-1 font-mono">ARCHIVED NEURAL PATHWAYS</p>
                    </div>
                </div>

                {isLoading ? (
                    <div className="grid gap-4">
                        {[1, 2, 3].map(i => (
                            <div key={i} className="h-32 bg-white/5 rounded-2xl animate-pulse" />
                        ))}
                    </div>
                ) : (
                    <div className="grid gap-4">
                        {history.length === 0 && (
                            <div className="text-center py-20 text-white/30 font-mono border border-dashed border-white/10 rounded-3xl">
                                NO SIGNAL DETECTED IN VAULT
                            </div>
                        )}

                        {history.map((item, idx) => (
                            <motion.div
                                key={idx}
                                initial={{ opacity: 0, y: 20 }}
                                animate={{ opacity: 1, y: 0 }}
                                transition={{ delay: idx * 0.05 }}
                                className="bg-white/5 border border-white/10 rounded-2xl p-6 hover:bg-white/10 transition-colors group"
                            >
                                <div className="flex justify-between items-start gap-4">
                                    <div>
                                        {/* Since backend history might be missing titles if content not cached, show ID or generic */}
                                        <h3 className="font-bold text-lg mb-2 text-cyan-200 group-hover:text-cyan-100">
                                            {item.metadata?.title || item.content_id || "Unidentified Signal"}
                                        </h3>
                                        <div className="flex gap-3 text-xs text-white/40 font-mono mb-4">
                                            <span className="flex items-center gap-1">
                                                <Clock className="w-3 h-3" />
                                                {new Date(item.timestamp).toLocaleDateString()}
                                            </span>
                                            <span className="text-white/20">|</span>
                                            <span className="uppercase">{item.interaction}</span>
                                        </div>
                                    </div>

                                    {item.feedback && (
                                        <div className={cn(
                                            "px-3 py-1 rounded-full text-xs font-bold border flex items-center gap-2",
                                            item.feedback === 'like' ? "bg-emerald-500/10 border-emerald-500/20 text-emerald-400" : "bg-red-500/10 border-red-500/20 text-red-400"
                                        )}>
                                            {item.feedback === 'like' ? <ThumbsUp className="w-3 h-3" /> : <ThumbsDown className="w-3 h-3" />}
                                            {item.feedback.toUpperCase()}
                                        </div>
                                    )}
                                </div>

                                {/* Placeholder for AI Summary (to be connected) */}
                                <div className="bg-black/30 rounded-xl p-4 flex gap-3 text-sm text-white/70">
                                    <Sparkles className="w-4 h-4 text-purple-400 shrink-0 mt-0.5" />
                                    <p className="leading-relaxed">
                                        {item.metadata?.summary || "No neural summary available for this accumulated knowledge fragment."}
                                    </p>
                                </div>
                            </motion.div>
                        ))}
                    </div>
                )}
            </div>
        </main>
    );
}
