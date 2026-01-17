"use client";

import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useAuthStore } from "@/store/auth";
import { api } from "@/lib/api";
import { User, ArrowRight, Loader2, Sparkles } from "lucide-react";
import { cn } from "@/lib/utils";

export function AuthOverlay() {
    const [username, setUsername] = useState("");
    const [loading, setLoading] = useState(false);
    const { isAuthenticated, user, setUser, logout } = useAuthStore();

    // Session recovery: If authenticated but missing UID, force re-auth
    useEffect(() => {
        if (isAuthenticated && !user?.user_id) {
            console.log("DEBUG: Invalid session detected, resetting...");
            logout();
        }
    }, [isAuthenticated, user, logout]);

    if (isAuthenticated && user?.user_id) return null;

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!username.trim()) return;

        setLoading(true);
        try {
            const response = await api.auth(username);
            console.log("DEBUG: Login Response User:", response.user);
            if (response.user) {
                setUser(response.user);
            }
        } catch (e) {
            console.error("Auth failed:", e);
        } finally {
            setLoading(false);
        }
    };

    return (
        <AnimatePresence>
            <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="fixed inset-0 z-[1000] flex items-center justify-center bg-black/90 backdrop-blur-3xl overflow-hidden font-mono"
            >
                {/* Ambient Light Rings */}
                <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[800px] border border-white/5 rounded-full animate-[spin_20s_linear_infinite]" />
                <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] border border-white/10 rounded-full animate-[spin_15s_linear_reverse_infinite]" />

                <motion.div
                    initial={{ scale: 0.9, y: 20, opacity: 0 }}
                    animate={{ scale: 1, y: 0, opacity: 1 }}
                    transition={{ delay: 0.2, type: "spring", stiffness: 100 }}
                    className="relative w-full max-w-md p-10 bg-white/[0.02] border border-white/10 rounded-[2.5rem] shadow-2xl ring-1 ring-white/5"
                >
                    {/* Floating Orb behind the form */}
                    <div className="absolute -top-20 -left-20 w-40 h-40 bg-cyan-500/10 blur-3xl rounded-full animate-pulse" />
                    <div className="absolute -bottom-20 -right-20 w-40 h-40 bg-purple-500/10 blur-3xl rounded-full animate-pulse duration-700" />

                    <div className="relative space-y-8 text-center">
                        <div className="flex flex-col items-center gap-4">
                            <div className="p-4 rounded-2xl bg-white/5 border border-white/10 ring-1 ring-white/5 shadow-inner">
                                <User className="w-8 h-8 text-white" />
                            </div>
                            <div className="space-y-2">
                                <h1 className="text-3xl font-bold tracking-[0.2em] text-white">IDENTITY SYNC</h1>
                                <p className="text-xs text-white/40 tracking-widest uppercase italic">Register or re-sync your cognitive link</p>
                            </div>
                        </div>

                        <form onSubmit={handleSubmit} className="space-y-6">
                            <div className="relative group">
                                <input
                                    type="text"
                                    value={username}
                                    onChange={(e) => setUsername(e.target.value)}
                                    placeholder="ENTER USERNAME"
                                    className="w-full h-14 bg-black/40 border-b-2 border-white/10 focus:border-white text-center text-lg tracking-[0.3em] font-bold text-white placeholder:text-white/10 transition-all outline-none"
                                    autoFocus
                                />
                                <div className="absolute bottom-0 left-0 w-0 h-0.5 bg-gradient-to-r from-cyan-500 via-white to-purple-500 group-focus-within:w-full transition-all duration-700" />
                            </div>

                            <button
                                type="submit"
                                disabled={loading || !username.trim()}
                                className={cn(
                                    "w-full h-14 rounded-2xl flex items-center justify-center gap-3 font-bold tracking-widest uppercase transition-all duration-300 relative group overflow-hidden",
                                    username.trim()
                                        ? "bg-white text-black hover:bg-white/90 shadow-[0_0_20px_rgba(255,255,255,0.2)] active:scale-[0.98]"
                                        : "bg-white/5 text-white/20 border border-white/10 cursor-not-allowed"
                                )}
                            >
                                {loading ? (
                                    <Loader2 className="w-5 h-5 animate-spin" />
                                ) : (
                                    <>
                                        COMMENCE SYNC
                                        <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                                    </>
                                )}
                            </button>
                            <p className="text-[10px] text-white/20 tracking-widest uppercase animate-pulse">
                                New users created automatically upon sync
                            </p>
                        </form>

                        <div className="flex items-center justify-center gap-2 text-[10px] text-white/20 tracking-tighter italic">
                            <Sparkles className="w-3 h-3" />
                            <span>ENCRYPTED NEURAL ARCHITECTURE v1.0.4</span>
                        </div>
                    </div>
                </motion.div>

                {/* Background Grid */}
                <div className="absolute inset-0 pointer-events-none opacity-20 bg-[url('/grid.svg')] bg-center [mask-image:radial-gradient(ellipse_at_center,black,transparent)]" />
            </motion.div>
        </AnimatePresence>
    );
}
