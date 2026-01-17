"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useAuthStore } from "@/store/auth";
import { api } from "@/lib/api";
import { Sparkles, Check, ChevronRight, Brain, Zap, Compass, Rocket, LogOut } from "lucide-react";
import { cn } from "@/lib/utils";

const CATEGORIES = [
    { id: "Physics", icon: "⚛️" },
    { id: "Python", icon: "🐍" },
    { id: "Neuro-Science", icon: "🧠" },
    { id: "History", icon: "🗿" },
    { id: "Philosophy", icon: "🏛️" },
    { id: "Machine Learning", icon: "🤖" },
    { id: "Cosmology", icon: "🔭" },
    { id: "Cyber-Security", icon: "🛡️" }
];

const INTENTS = [
    { id: "deep_technical", label: "DEEP TECHNICAL", desc: "Complex systems and architecture", icon: <Brain className="w-4 h-4" /> },
    { id: "high_level", label: "CONCEPTUAL", desc: "Strategic and abstract overviews", icon: <Compass className="w-4 h-4" /> },
    { id: "practical", label: "PRACTICAL", desc: "Labs, tutorials, and implementations", icon: <Zap className="w-4 h-4" /> },
    { id: "inspiring", label: "NARRATIVE", desc: "Philosophical and creative journeys", icon: <Rocket className="w-4 h-4" /> }
];

export function OnboardingFlow() {
    const [step, setStep] = useState(1);
    const [selectedCategories, setSelectedCategories] = useState<string[]>([]);
    const [selectedIntents, setSelectedIntents] = useState<string[]>([]);
    const [loading, setLoading] = useState(false);

    const { user, setPreferences, isAuthenticated, logout } = useAuthStore();

    if (!isAuthenticated || user?.onboarded) return null;

    const toggleCategory = (id: string) => {
        setSelectedCategories(prev =>
            prev.includes(id) ? prev.filter(c => c !== id) : [...prev, id]
        );
    };

    const toggleIntent = (id: string) => {
        setSelectedIntents(prev =>
            prev.includes(id) ? prev.filter(c => c !== id) : [...prev, id]
        );
    };

    const handleFinish = async () => {
        console.log("DEBUG: Current User in Store:", user);
        const uid = user?.user_id || (user as any)?.id;
        console.log("DEBUG: Finishing onboarding for UID:", uid);

        if (!uid) {
            console.error("DEBUG: No User ID found in store");
            return;
        }

        setLoading(true);
        try {
            console.log("DEBUG: Sending preferences to backend...");
            await api.updatePreferences(uid, selectedCategories, selectedIntents);
            console.log("DEBUG: Preferences updated successfully, syncing store...");
            setPreferences(selectedCategories, selectedIntents);
        } catch (e) {
            console.error("DEBUG: Preference update failed:", e);
            // Fallback: sync local store anyway to let the user proceed
            setPreferences(selectedCategories, selectedIntents);
        } finally {
            setLoading(false);
        }
    };

    return (
        <AnimatePresence mode="wait">
            <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="fixed inset-0 z-[1000] flex items-center justify-center bg-black/95 backdrop-blur-3xl p-6 overflow-hidden font-mono"
            >
                {/* Background Ambient Effects */}
                <div className="absolute top-0 right-0 w-[600px] h-[600px] bg-gradient-to-bl from-cyan-500/10 to-transparent blur-3xl pointer-events-none" />
                <div className="absolute bottom-0 left-0 w-[600px] h-[600px] bg-gradient-to-tr from-purple-500/10 to-transparent blur-3xl pointer-events-none" />

                <motion.div
                    key={step}
                    initial={{ scale: 0.95, y: 10, opacity: 0 }}
                    animate={{ scale: 1, y: 0, opacity: 1 }}
                    exit={{ scale: 1.05, y: -10, opacity: 0 }}
                    className="relative w-full max-w-2xl bg-white/[0.02] border border-white/10 rounded-[3rem] p-12 shadow-2xl overflow-hidden"
                >
                    {/* Progress Indicator */}
                    <div className="absolute top-0 left-0 w-full h-1 bg-white/5">
                        <motion.div
                            className="h-full bg-gradient-to-r from-cyan-500 to-purple-500 shadow-[0_0_10px_#22d3ee]"
                            animate={{ width: step === 1 ? "50%" : "100%" }}
                        />
                    </div>

                    <div className="space-y-12">
                        {step === 1 ? (
                            <div className="space-y-10">
                                <div className="space-y-4">
                                    <h2 className="text-3xl font-bold tracking-[0.2em] text-white">COGNITIVE DOMAINS</h2>
                                    <p className="text-xs text-white/40 tracking-widest uppercase italic">Select at least 2 neural focus areas</p>
                                </div>

                                <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
                                    {CATEGORIES.map((cat) => (
                                        <button
                                            key={cat.id}
                                            onClick={() => toggleCategory(cat.id)}
                                            className={cn(
                                                "relative p-6 rounded-3xl border transition-all duration-300 group overflow-hidden",
                                                selectedCategories.includes(cat.id)
                                                    ? "bg-white/10 border-white/40 shadow-[0_0_30px_rgba(255,255,255,0.1)]"
                                                    : "bg-white/5 border-white/5 hover:border-white/20"
                                            )}
                                        >
                                            <div className="flex flex-col items-center gap-3 relative z-10">
                                                <span className="text-2xl">{cat.icon}</span>
                                                <span className={cn(
                                                    "text-[10px] font-bold tracking-widest uppercase text-center",
                                                    selectedCategories.includes(cat.id) ? "text-white" : "text-white/40"
                                                )}>
                                                    {cat.id}
                                                </span>
                                            </div>
                                            {selectedCategories.includes(cat.id) && (
                                                <motion.div
                                                    layoutId="check-cat"
                                                    className="absolute top-2 right-2 p-1 bg-white rounded-full text-black"
                                                >
                                                    <Check className="w-3 h-3" />
                                                </motion.div>
                                            )}
                                        </button>
                                    ))}
                                </div>

                                <div className="flex justify-end pt-4">
                                    <button
                                        disabled={selectedCategories.length < 2}
                                        onClick={() => setStep(2)}
                                        className={cn(
                                            "h-14 px-8 rounded-2xl flex items-center gap-3 font-bold tracking-widest uppercase transition-all",
                                            selectedCategories.length >= 2
                                                ? "bg-white text-black hover:scale-105 active:scale-95 shadow-xl shadow-white/10"
                                                : "bg-white/5 text-white/10 border border-white/10 cursor-not-allowed"
                                        )}
                                    >
                                        CALIBRATE INTENT
                                        <ChevronRight className="w-4 h-4" />
                                    </button>
                                </div>
                            </div>
                        ) : (
                            <div className="space-y-10">
                                <div className="space-y-4">
                                    <h2 className="text-3xl font-bold tracking-[0.2em] text-white">REASONING ENGINE</h2>
                                    <p className="text-xs text-white/40 tracking-widest uppercase italic">Select your primary learning trajectories</p>
                                </div>

                                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                    {INTENTS.map((intent) => (
                                        <button
                                            key={intent.id}
                                            onClick={() => toggleIntent(intent.id)}
                                            className={cn(
                                                "relative p-6 rounded-[2rem] border transition-all duration-300 text-left flex items-start gap-5",
                                                selectedIntents.includes(intent.id)
                                                    ? "bg-white/10 border-white/40 ring-1 ring-white/10"
                                                    : "bg-white/5 border-white/5 hover:border-white/20"
                                            )}
                                        >
                                            <div className={cn(
                                                "p-4 rounded-2xl border transition-colors",
                                                selectedIntents.includes(intent.id) ? "bg-white text-black border-white" : "bg-black/40 border-white/10 text-white/40"
                                            )}>
                                                {intent.icon}
                                            </div>
                                            <div className="space-y-1 py-1">
                                                <div className={cn("font-bold tracking-widest", selectedIntents.includes(intent.id) ? "text-white" : "text-white/60")}>
                                                    {intent.label}
                                                </div>
                                                <div className="text-[10px] text-white/30 tracking-tight leading-relaxed font-normal">
                                                    {intent.desc}
                                                </div>
                                            </div>
                                            {selectedIntents.includes(intent.id) && (
                                                <div className="absolute top-4 right-4 text-white">
                                                    <Check className="w-5 h-5" />
                                                </div>
                                            )}
                                        </button>
                                    ))}
                                </div>

                                <div className="flex items-center justify-between pt-4">
                                    <button
                                        onClick={() => setStep(1)}
                                        className="text-white/40 hover:text-white transition-colors text-xs font-bold tracking-widest"
                                    >
                                        RE-ALIGN DOMAINS
                                    </button>
                                    <button
                                        onClick={logout}
                                        className="text-red-500/40 hover:text-red-400 transition-colors text-[10px] font-bold tracking-widest flex items-center gap-2"
                                    >
                                        <LogOut className="w-3 h-3" />
                                        ABORT SYNC
                                    </button>
                                    <button
                                        disabled={loading || selectedIntents.length === 0}
                                        onClick={handleFinish}
                                        className={cn(
                                            "h-14 px-10 rounded-2xl flex items-center gap-3 font-bold tracking-widest uppercase transition-all shadow-xl",
                                            selectedIntents.length > 0
                                                ? "bg-gradient-to-r from-cyan-600 to-blue-600 text-white hover:shadow-cyan-500/20"
                                                : "bg-white/5 text-white/10 border border-white/10 cursor-not-allowed"
                                        )}
                                    >
                                        INITIALIZE ENGINE
                                        <Sparkles className="w-4 h-4" />
                                    </button>
                                </div>
                            </div>
                        )}
                    </div>
                </motion.div>

                {/* Background Decorations */}
                <div className="absolute inset-0 pointer-events-none">
                    <div className="absolute top-1/2 left-0 w-full h-px bg-gradient-to-r from-transparent via-white/5 to-transparent shadow-[0_0_50px_rgba(255,255,255,0.05)]" />
                    <div className="absolute top-0 left-1/2 w-px h-full bg-gradient-to-b from-transparent via-white/5 to-transparent" />
                </div>
            </motion.div>
        </AnimatePresence>
    );
}
