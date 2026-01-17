"use client";

import { useEffect, useState } from "react";
import { ChameleonWrapper } from "@/components/features/ChameleonWrapper";
import { BioSensor } from "@/components/features/BioSensor";
import { DigitalTwinHUD } from "@/components/features/DigitalTwinHUD";
import { ContentFeed } from "@/components/features/ContentFeed";
import { ReflectiveCursor } from "@/components/features/ReflectiveCursor";
import { LumenLogo } from "@/components/features/LumenLogo";
import { DashboardHeader } from "@/components/features/DashboardHeader";
import { api } from "@/lib/api";
import { cn } from "@/lib/utils";

import { LoadingScreen } from "@/components/features/LoadingScreen";
import { AnimatePresence } from "framer-motion";
import { AuthOverlay } from "@/components/features/AuthOverlay";
import { OnboardingFlow } from "@/components/features/OnboardingFlow";
import { useAuthStore } from "@/store/auth";
import { LogOut } from "lucide-react";

export default function Home() {
  const [status, setStatus] = useState<"connecting" | "active" | "offline">("connecting");
  const [itemCount, setItemCount] = useState(0);
  const [isLoading, setIsLoading] = useState(true);
  const { user, logout, isAuthenticated } = useAuthStore();

  useEffect(() => {
    // Initial health check
    api.health()
      .then((res) => setStatus(res.status === "online" ? "active" : "offline"))
      .catch(() => setStatus("offline"));

    api.stats()
      .then((res) => setItemCount(res.total_items));
  }, []);

  return (
    <ChameleonWrapper>
      <AnimatePresence mode="wait">
        {isLoading && (
          <LoadingScreen onComplete={() => setIsLoading(false)} />
        )}
      </AnimatePresence>

      {!isLoading && (
        <>
          <AuthOverlay />
          <OnboardingFlow />
        </>
      )}

      {/* Invisible Logic Engines */}
      <BioSensor />
      <ReflectiveCursor />

      {/* Main UI Layer */}
      <main className="min-h-screen relative overflow-hidden">

        {/* Header / Nav */}
        <header className="fixed top-6 left-4 right-4 md:left-10 md:right-10 z-40">
          <div className="max-w-7xl mx-auto bg-black border border-white/20 rounded-2xl px-8 py-6 flex items-center justify-between shadow-2xl relative overflow-hidden">
            {/* Frosted Black Glass Grain Texture */}
            <div className="absolute inset-0 opacity-15 pointer-events-none" style={{
              backgroundImage: `url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='noise'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.65' numOctaves='3' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23noise)'/%3E%3C/svg%3E")`,
              mixBlendMode: 'overlay'
            }} />

            <div className="relative z-10">
              {!isLoading && <LumenLogo />}
            </div>

            <div className="flex items-center gap-6 relative z-10">
              {isAuthenticated && (
                <div className="flex items-center gap-4 border-r border-white/10 pr-6 mr-2">
                  <div className="text-right hidden sm:block">
                    <p className="text-[10px] text-white/40 tracking-widest leading-none">IDENTITY</p>
                    <p className="text-sm font-bold text-white tracking-widest">{user?.name?.toUpperCase()}</p>
                  </div>
                  <button
                    onClick={logout}
                    className="p-2 rounded-xl bg-white/5 hover:bg-white/10 border border-white/10 text-white/60 hover:text-white transition-all group"
                  >
                    <LogOut className="w-4 h-4 group-hover:-translate-x-0.5 transition-transform" />
                  </button>
                </div>
              )}

              <div className="flex items-center gap-4 text-xs font-mono">
                <div className={cn("px-2 py-1 rounded-full flex items-center gap-2 border",
                  status === "active" ? "bg-emerald-500/10 border-emerald-500/20 text-emerald-400" : "bg-red-500/10 border-red-500/20 text-red-400"
                )}>
                  <div className={cn("w-1.5 h-1.5 rounded-full", status === "active" ? "bg-emerald-400" : "bg-red-400")} />
                  {status === "active" ? "LATTICE CONNECTED" : "OFFLINE"}
                </div>
                <div className="text-white/40 hidden md:block">
                  MEMORIES: <span className="text-white">{itemCount}</span>
                </div>
              </div>
            </div>
          </div>
        </header>

        {/* Dashboard Header & Content */}
        <div className="relative pt-40 px-6 z-10">
          <DashboardHeader />
          <ContentFeed />
        </div>

        {/* Heads Up Display */}
        <DigitalTwinHUD />

        {/* Ambient Background Effects */}
        <div className="fixed inset-0 pointer-events-none z-0">
          <div className="absolute top-1/4 left-1/4 w-[500px] h-[500px] bg-blue-500/20 rounded-full blur-[120px] mix-blend-screen animate-pulse" />
          <div className="absolute bottom-1/4 right-1/4 w-[400px] h-[400px] bg-purple-500/20 rounded-full blur-[100px] mix-blend-screen animate-pulse duration-700" />
        </div>

      </main>
    </ChameleonWrapper>
  );
}
