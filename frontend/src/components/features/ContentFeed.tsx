"use client";

import { useState, useEffect } from "react";
import { api } from "@/lib/api";
import { motion, AnimatePresence } from "framer-motion";
import {
    Play, Sparkles, ExternalLink, Zap, BookOpen, Film, Tv, Users, Brain, LayoutGrid,
    Mic, Headphones, GraduationCap, FileText, Scroll, ThumbsUp, ThumbsDown
} from "lucide-react";
import { cn } from "@/lib/utils";
import { RecommendationsControl } from "./RecommendationsControl";
import { CollaborativeView } from "./CollaborativeView";
import { useDigitalTwinStore } from "@/store/digital-twin";
import { useAuthStore } from "@/store/auth";
import { useDwellTracker } from "@/hooks/useDwellTracker";
import { useQuery } from "@tanstack/react-query";
import { HoloSkeleton } from "./HoloSkeleton";

// Types matching backend Pydantic models with extensions for UI
interface Content {
    id: string;
    title: string;
    description: string;
    url: string;
    mood: string;
    difficulty: string;
    tags: string[];
    content_type?: 'video' | 'movie' | 'book' | 'article' | 'blog' | 'tutorial' | 'podcast' | 'audio';
    source?: string;
    is_synthetic?: boolean;
    thumbnail_url?: string;
}

type ViewMode = 'discovery' | 'collaborative' | 'tuner';
type ContentFilter = 'all' | 'video' | 'movie' | 'book' | 'article' | 'blog' | 'tutorial' | 'podcast' | 'audio';

export function ContentFeed() {
    const { mode } = useDigitalTwinStore();
    const { user } = useAuthStore();
    const [query, setQuery] = useState("");
    const [searchTerm, setSearchTerm] = useState("");
    const [viewMode, setViewMode] = useState<ViewMode>('discovery');
    const [activeFilter, setActiveFilter] = useState<ContentFilter>('all');
    const [deepResearch, setDeepResearch] = useState(false);
    const [isPersonalized, setIsPersonalized] = useState(true);

    const moodStyles = {
        focus: { color: "cyan", text: "text-cyan-400", bg: "bg-cyan-500", border: "border-cyan-500", ring: "ring-cyan-500", shadow: "shadow-[0_0_10px_rgba(34,211,238,0.2)]" },
        immersion: { color: "purple", text: "text-purple-400", bg: "bg-purple-500", border: "border-purple-500", ring: "ring-purple-500", shadow: "shadow-[0_0_10px_rgba(168,85,247,0.2)]" },
        rest: { color: "amber", text: "text-amber-400", bg: "bg-amber-500", border: "border-amber-500", ring: "ring-amber-500", shadow: "shadow-[0_0_10px_rgba(251,191,36,0.2)]" },
        default: { color: "white", text: "text-white", bg: "bg-white", border: "border-white", ring: "ring-white", shadow: "shadow-[0_0_10px_rgba(255,255,255,0.2)]" },
    };

    const activeStyle = moodStyles[mode as keyof typeof moodStyles] || moodStyles.focus;

    const { data, isLoading } = useQuery({
        queryKey: ['contents', user?.user_id, searchTerm, deepResearch],
        queryFn: async () => {
            if (!user?.user_id) return { results: [], user_state: {} };
            if (searchTerm.trim() === "") {
                const res = await api.getRecommendations(user.user_id, 15);
                setIsPersonalized(true);
                return res;
            } else {
                const res = await api.searchContent(searchTerm, user.user_id, undefined, undefined, deepResearch);
                setIsPersonalized(false);
                return res;
            }
        },
        enabled: !!user?.user_id,
    });

    const contents = (data?.results || []) as Content[];

    const handleSearch = (q: string) => {
        setSearchTerm(q);
    };

    const filteredContents = contents.filter(c => activeFilter === 'all' || c.content_type === activeFilter);

    return (
        <div className="w-full max-w-6xl mx-auto space-y-8 pb-20">
            {/* Header / Navigation Controls */}
            <div className="flex flex-col md:flex-row gap-6 justify-between items-end sticky top-4 z-40 bg-black/80 backdrop-blur-xl p-4 rounded-3xl border border-white/10 shadow-2xl">

                {/* Search Bar */}
                <div className="relative flex-1 w-full md:w-auto">
                    <div className={cn("absolute -inset-1 rounded-2xl blur opacity-20 animate-pulse bg-gradient-to-r",
                        mode === 'immersion' ? "from-purple-500 via-pink-500 to-cyan-500" :
                            mode === 'rest' ? "from-amber-500 via-orange-500 to-red-500" :
                                "from-cyan-500 via-purple-500 to-pink-500"
                    )} />
                    <div className={cn("relative bg-black/40 backdrop-blur-xl border border-white/10 rounded-2xl flex gap-2 overflow-hidden focus-within:ring-1 transition-all", activeStyle.ring)}>
                        <input
                            type="text"
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            onKeyDown={(e) => e.key === "Enter" && handleSearch(query)}
                            placeholder="Query the Digital Lattice..."
                            className="flex-1 bg-transparent border-none outline-none text-white px-4 py-3 placeholder:text-white/20 font-mono text-sm tracking-wide"
                        />
                        <button
                            onClick={() => setDeepResearch(!deepResearch)}
                            className={cn("px-3 text-[10px] font-mono transition-all border-l border-white/5 uppercase tracking-tighter",
                                deepResearch ? "bg-cyan-500/20 text-cyan-400" : "bg-white/5 text-white/40 hover:text-white/60")}
                            title="Deep Research Mode (Agentic discovery across social lattice)"
                        >
                            {deepResearch ? "Logic: DEEP" : "Logic: FAST"}
                        </button>
                        <button
                            onClick={() => handleSearch(query)}
                            disabled={isLoading}
                            className="px-6 bg-white/5 hover:bg-white/10 text-white transition-all border-l border-white/5"
                        >
                            {isLoading ? <Zap className="animate-spin w-4 h-4" /> : <Sparkles className="w-4 h-4" />}
                        </button>
                    </div>
                </div>

                {/* View Mode Switcher */}
                <div className="flex bg-black/60 backdrop-blur rounded-xl p-1 border border-white/10">
                    <TabButton active={viewMode === 'discovery'} onClick={() => setViewMode('discovery')} icon={LayoutGrid} label="Feed" activeStyle={activeStyle} />
                    <TabButton active={viewMode === 'collaborative'} onClick={() => setViewMode('collaborative')} icon={Users} label="Collab" activeStyle={activeStyle} />
                    <TabButton active={viewMode === 'tuner'} onClick={() => setViewMode('tuner')} icon={Brain} label="Tuner" activeStyle={activeStyle} />
                </div>
            </div>

            {/* Main Content Area */}
            <AnimatePresence mode="wait">
                {viewMode === 'discovery' && (
                    <motion.div
                        key="discovery"
                        initial={{ opacity: 0, y: 10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -10 }}
                        className="space-y-6"
                    >
                        {/* Filter Tabs */}
                        <div className="flex flex-col gap-4">
                            {isPersonalized && !query && (
                                <div className="px-6 flex items-center gap-2">
                                    <Sparkles className={cn("w-4 h-4", activeStyle.text)} />
                                    <span className="text-[10px] font-mono uppercase tracking-[0.2em] text-white/40">Suggested For You</span>
                                </div>
                            )}
                            <div className="flex gap-2 overflow-x-auto px-6 py-2 scrollbar-hide">
                                <FilterChip active={activeFilter === 'all'} onClick={() => setActiveFilter('all')} label="ALL" activeStyle={activeStyle} />
                                {Array.from(new Set(contents.map(c => c.content_type))).filter(Boolean).map(type => (
                                    <FilterChip
                                        key={type}
                                        active={activeFilter === type}
                                        onClick={() => setActiveFilter(type as ContentFilter)}
                                        icon={
                                            type === 'video' ? Tv :
                                                type === 'movie' ? Film :
                                                    type === 'book' ? BookOpen :
                                                        type === 'article' ? FileText :
                                                            type === 'podcast' ? Mic :
                                                                type === 'tutorial' ? GraduationCap :
                                                                    type === 'audio' ? Headphones :
                                                                        Scroll
                                        }
                                        label={`${type?.toUpperCase()}S`}
                                        activeStyle={activeStyle}
                                    />
                                ))}
                            </div>
                        </div>

                        {/* Masonry Grid */}
                        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 perspective-1000">
                            {isLoading ? (
                                Array.from({ length: 6 }).map((_, i) => (
                                    <HoloSkeleton key={`skeleton-${i}`} index={i} activeStyle={activeStyle} />
                                ))
                            ) : (
                                <>
                                    {filteredContents.map((item, i) => (
                                        <HoloCard key={item.id} item={item} index={i} activeStyle={activeStyle} />
                                    ))}

                                    {filteredContents.length === 0 && (
                                        <div className="col-span-full h-60 flex flex-col items-center justify-center text-white/20 gap-4 font-mono border border-dashed border-white/10 rounded-3xl">
                                            <Sparkles size={40} />
                                            <p>NO SIGNAL FOUND ON THIS FREQUENCY...</p>
                                        </div>
                                    )}
                                </>
                            )}
                        </div>
                    </motion.div>
                )}

                {viewMode === 'collaborative' && (
                    <motion.div key="collab" initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.95 }}>
                        <CollaborativeView />
                    </motion.div>
                )}

                {viewMode === 'tuner' && (
                    <motion.div key="tuner" initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.95 }} className="flex justify-center">
                        <RecommendationsControl />
                    </motion.div>
                )}
            </AnimatePresence>
        </div>
    );
}

function TabButton({ active, onClick, icon: Icon, label, activeStyle }: { active: boolean; onClick: () => void; icon: any; label: string; activeStyle: any }) {
    return (
        <button
            onClick={onClick}
            className={cn(
                "px-4 py-2 rounded-lg flex items-center gap-2 text-xs font-bold transition-all duration-300",
                active ? `bg-white/10 ${activeStyle.text} ${activeStyle.shadow}` : "text-gray-500 hover:text-gray-300 hover:bg-white/5"
            )}
        >
            <Icon className="w-4 h-4" />
            <span className="uppercase tracking-wider">{label}</span>
        </button>
    );
}

function FilterChip({ active, onClick, icon: Icon, label, activeStyle }: { active: boolean; onClick: () => void; icon?: any; label: string; activeStyle: any }) {
    return (
        <button
            onClick={onClick}
            className={cn(
                "px-4 py-1.5 rounded-full border text-xs font-bold transition-all whitespace-nowrap flex items-center gap-2",
                active
                    ? `bg-white/5 ${activeStyle.border} ${activeStyle.text} ${activeStyle.shadow} scale-105`
                    : "bg-black/40 border-white/10 text-gray-500 hover:border-white/30 hover:text-white"
            )}
        >
            {Icon && <Icon className="w-3 h-3" />}
            {label}
        </button>
    );
}

function HoloCard({ item, index, activeStyle }: { item: Content; index: number; activeStyle: any }) {
    const { trackClick } = useDwellTracker(item.id);
    const { user } = useAuthStore();
    const [feedback, setFeedback] = useState<"like" | "dislike" | null>(null);

    const handleFeedback = async (type: "like" | "dislike") => {
        if (!user?.user_id) return;
        setFeedback(type);
        await api.sendFeedback(user.user_id, item.id, type);
    };

    // Dynamic Type Configuration
    const typeConfig = {
        video: { icon: Tv, centerIcon: Play, color: "from-cyan-900/40", glow: "text-cyan-400" },
        movie: { icon: Film, centerIcon: Film, color: "from-red-900/40", glow: "text-red-400" },
        book: { icon: BookOpen, centerIcon: BookOpen, color: "from-emerald-900/40", glow: "text-emerald-400" },
        article: { icon: FileText, centerIcon: Scroll, color: "from-blue-900/40", glow: "text-blue-400" },
        blog: { icon: Scroll, centerIcon: FileText, color: "from-orange-900/40", glow: "text-orange-400" },
        podcast: { icon: Mic, centerIcon: Mic, color: "from-purple-900/40", glow: "text-purple-400" },
        tutorial: { icon: GraduationCap, centerIcon: GraduationCap, color: "from-yellow-900/40", glow: "text-yellow-400" },
        audio: { icon: Headphones, centerIcon: Headphones, color: "from-indigo-900/40", glow: "text-indigo-400" },
    };

    const config = typeConfig[item.content_type as keyof typeof typeConfig] || typeConfig.video;
    const Icon = config.icon;
    const CenterIcon = config.centerIcon;

    return (
        <motion.div
            initial={{ opacity: 0, scale: 0.9, y: 50 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            transition={{ delay: index * 0.05, type: "spring", stiffness: 100 }}
            className="group relative h-full min-h-[300px]"
            id={`content-${item.id}`}
        >
            {/* Neon Glow on Hover - MOOD BASED */}
            <div className={cn(
                "absolute -inset-0.5 rounded-[20px] opacity-0 group-hover:opacity-40 transition duration-500 blur-xl bg-gradient-to-b",
                // Use mood color for the glow
                `from-${activeStyle.color}-500 to-${activeStyle.color}-600`
            )} />

            {/* Card Body */}
            <div className="relative h-full bg-black/40 backdrop-blur-md border border-white/10 group-hover:border-white/20 rounded-[18px] overflow-hidden flex flex-col transition-colors duration-300">

                {/* Header Image Area */}
                <div className={cn(
                    "h-40 relative overflow-hidden group-hover:scale-[1.02] transition-transform duration-700 ease-out bg-gradient-to-br",
                    config.color, "to-black"
                )}>
                    {/* Background Overlay Image */}
                    {item.thumbnail_url && (
                        <div
                            className="absolute inset-0 z-0 bg-center bg-cover opacity-60 group-hover:opacity-80 transition-opacity duration-700"
                            style={{ backgroundImage: `url(${item.thumbnail_url})` }}
                        />
                    )}
                    <div className="absolute inset-0 bg-black/40 z-0 group-hover:bg-black/20 transition-colors" />
                    {/* Icon Badge */}
                    <div className="absolute top-4 left-4 z-20 w-8 h-8 rounded-full bg-black/50 backdrop-blur border border-white/10 flex items-center justify-center text-white/70">
                        <Icon size={14} />
                    </div>

                    <div className="absolute top-4 right-4 flex gap-2 z-20">
                        {item.is_synthetic && (
                            <div className="bg-purple-500/80 backdrop-blur-md px-2 py-0.5 rounded text-[8px] font-bold text-white border border-purple-400/50 shadow-[0_0_10px_rgba(168,85,247,0.5)]">
                                SYNT
                            </div>
                        )}
                        <div className="bg-black/60 backdrop-blur-md px-3 py-1 rounded-full border border-white/10 text-[10px] font-mono text-cyan-300 flex items-center gap-2">
                            <div className={`w-2 h-2 rounded-full ${item.mood === 'Inspirational' ? 'bg-purple-500' : 'bg-cyan-400'} animate-pulse shadow-[0_0_8px_currentColor]`} />
                            {item.mood.toUpperCase()}
                        </div>
                    </div>

                    {/* Center Icon */}
                    <div className="absolute inset-0 flex items-center justify-center opacity-20 group-hover:opacity-100 transition duration-500 z-10">
                        <CenterIcon size={48} className={cn(`${config.glow} drop-shadow-[0_0_10px_rgba(255,255,255,0.3)]`)} />
                    </div>
                </div>

                {/* Content */}
                <div className="p-5 flex-1 flex flex-col gap-3 relative z-20">
                    <h3 className={cn("text-lg font-bold text-white leading-tight transition-colors duration-300", `group-hover:${activeStyle.text}`)}>
                        {item.title}
                    </h3>

                    <p className="text-xs text-gray-400 line-clamp-3 leading-relaxed">
                        {item.description}
                    </p>

                    <div className="mt-auto pt-4 flex items-center justify-between border-t border-white/5">
                        <div className="flex flex-col gap-1">
                            <div className="flex gap-1 flex-wrap">
                                {item.tags.slice(0, 3).map(tag => (
                                    <span key={tag} className="text-[9px] px-1.5 py-0.5 rounded bg-white/5 border border-white/5 text-white/40">#{tag}</span>
                                ))}
                            </div>
                            {item.source && (
                                <span className="text-[9px] text-cyan-400/60 font-mono uppercase tracking-tighter">Source: {item.source}</span>
                            )}
                        </div>

                        <div className="flex items-center gap-2">
                            <button
                                onClick={(e) => { e.stopPropagation(); handleFeedback('like'); }}
                                className={cn("p-1.5 rounded-full hover:bg-white/10 transition", feedback === 'like' ? "text-emerald-400 bg-emerald-400/10" : "text-white/20 hover:text-white")}
                            >
                                <ThumbsUp size={14} />
                            </button>
                            <button
                                onClick={(e) => { e.stopPropagation(); handleFeedback('dislike'); }}
                                className={cn("p-1.5 rounded-full hover:bg-white/10 transition", feedback === 'dislike' ? "text-red-400 bg-red-400/10" : "text-white/20 hover:text-white")}
                            >
                                <ThumbsDown size={14} />
                            </button>
                            <div className="w-px h-3 bg-white/10 mx-1" />
                            <a
                                href={item.url}
                                target="_blank"
                                onClick={trackClick}
                                className="p-1.5 hover:bg-white/10 rounded-full text-white/50 hover:text-white transition"
                            >
                                <ExternalLink size={14} />
                            </a>
                        </div>
                    </div>
                </div>
            </div>
        </motion.div>
    );
}
