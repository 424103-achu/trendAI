"use client";
import { useEffect, useMemo, useState } from "react";

const STORAGE_KEY = "pipeline:lastRunAt";
const ACTIVE_WINDOW_SECONDS = 5 * 60; // 5 minutes active window after click
const COOLDOWN_SECONDS = 6 * 60 * 60; // 6 hours cooldown after active window
const TOTAL_LOCK_SECONDS = ACTIVE_WINDOW_SECONDS + COOLDOWN_SECONDS;

function getRunState() {
  if (typeof window === "undefined") return 0;

  const raw = localStorage.getItem(STORAGE_KEY);
  const lastRunAt = raw ? Number(raw) : 0;
  if (!lastRunAt) {
    return {
      canRun: true,
      phase: "idle",
      remainingSeconds: 0,
      nextRunTime: null,
    };
  }

  const elapsedSeconds = Math.floor((Date.now() - lastRunAt) / 1000);

  // Phase 1: active for 5 minutes.
  if (elapsedSeconds < ACTIVE_WINDOW_SECONDS) {
    return {
      canRun: false,
      phase: "active",
      remainingSeconds: ACTIVE_WINDOW_SECONDS - elapsedSeconds,
      nextRunTime: new Date(lastRunAt + ACTIVE_WINDOW_SECONDS * 1000),
    };
  }

  // Phase 2: cooldown for 6 hours after active phase.
  if (elapsedSeconds < TOTAL_LOCK_SECONDS) {
    return {
      canRun: false,
      phase: "cooldown",
      remainingSeconds: TOTAL_LOCK_SECONDS - elapsedSeconds,
      nextRunTime: new Date(lastRunAt + TOTAL_LOCK_SECONDS * 1000),
    };
  }

  return {
    canRun: true,
    phase: "idle",
    remainingSeconds: 0,
    nextRunTime: null,
  };
}

export function formatCooldown(seconds) {
  if (seconds <= 0) return "00:00";
  
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  const secs = Math.floor(seconds % 60);
  
  if (hours > 0) {
    return `${hours}h ${minutes}m`;
  }
  return `${minutes}m ${secs}s`;
}

export function formatTimeUntilActive(date) {
  if (!date) return null;

  const now = new Date();
  const diffMs = date - now;

  if (diffMs <= 0) return "now";

  const diffSeconds = Math.floor(diffMs / 1000);
  const hours = Math.floor(diffSeconds / 3600);
  const minutes = Math.floor((diffSeconds % 3600) / 60);

  if (hours > 0) {
    return `in ${hours}h ${minutes}m`;
  }
  return `in ${minutes}m`;
}

export function usePipelineCooldown() {
  const [remainingSeconds, setRemainingSeconds] = useState(0);
  const [phase, setPhase] = useState("idle");
  const [nextRunTime, setNextRunTime] = useState(null);

  useEffect(() => {
    const updateState = () => {
      const state = getRunState();
      setRemainingSeconds(state.remainingSeconds);
      setPhase(state.phase);
      setNextRunTime(state.nextRunTime);
    };

    updateState();

    const id = setInterval(updateState, 1000);
    return () => clearInterval(id);
  }, []);

  const canRun = useMemo(
    () => phase === "idle",
    [phase]
  );

  const markRun = () => {
    if (typeof window === "undefined") return;
    localStorage.setItem(STORAGE_KEY, String(Date.now()));
    // Disable button immediately and start active phase.
    setPhase("active");
    setRemainingSeconds(ACTIVE_WINDOW_SECONDS);
    setNextRunTime(new Date(Date.now() + ACTIVE_WINDOW_SECONDS * 1000));
  };

  return {
    canRun,
    remainingSeconds,
    phase,
    markRun,
    nextRunTime,
    activeWindowSeconds: ACTIVE_WINDOW_SECONDS,
    cooldownSeconds: COOLDOWN_SECONDS,
  };
}
