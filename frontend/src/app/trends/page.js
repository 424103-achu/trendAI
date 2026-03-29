"use client";
import { useMutation, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import AppLayout from "@/components/AppLayout";
import TrendCard from "@/components/TrendCard";
import { pipelineApi, trendsApi } from "@/lib/api";
import { formatCooldown, formatTimeUntilActive, usePipelineCooldown } from "@/lib/pipelineCooldown";

const SOURCES = ["all", "reddit", "youtube", "google"];

export default function TrendsPage() {
  const [source, setSource] = useState("all");
  const { canRun, remainingSeconds, phase, markRun, nextRunTime } = usePipelineCooldown();

  const runPipeline = useMutation({
    mutationFn: () => pipelineApi.run(),
  });

  async function handleRunPipeline() {
    if (!canRun || runPipeline.isPending) return;
    try {
      await runPipeline.mutateAsync();
      markRun();
    } catch {
      // Error banner is handled below.
    }
  }

  const { data: trends, isLoading } = useQuery({
    queryKey: ["trends", source],
    queryFn: () =>
      trendsApi
        .list({ limit: 50, ...(source !== "all" && { source }) })
        .then((r) => r.data),
  });

  return (
    <AppLayout>
      {/* Header */}
      <div className="page-header">
        <div className="flex items-start justify-between gap-6">
          <div className="flex-1">
            <h1>Trends</h1>
            <p>Trending topics detected from Reddit, YouTube and Google</p>
          </div>
          <button
            onClick={handleRunPipeline}
            disabled={runPipeline.isPending || !canRun}
            className="btn-primary bg-brand-500 flex items-center gap-2 whitespace-nowrap"
          >
            {runPipeline.isPending ? (
              <span className="animate-spin">↻</span>
            ) : (
              <span>▶</span>
            )}
            {runPipeline.isPending
              ? "Running…"
              : !canRun
                ? phase === "active"
                  ? `Active ${formatCooldown(remainingSeconds)}`
                  : `Next run ${formatCooldown(remainingSeconds)}`
                : "Run pipeline"}
          </button>
        </div>
      </div>

      {/* Alerts */}
      {!canRun && nextRunTime && phase === "active" && (
        <div className="mb-5 px-5 py-4 bg-blue-50 border border-blue-200 rounded-lg text-sm text-blue-700 flex items-start gap-3">
          <span className="text-lg shrink-0">⏱️</span>
          <div>
            <div className="font-medium">Pipeline is active</div>
            <div className="text-blue-600 mt-1">Stops {formatTimeUntilActive(nextRunTime)}</div>
          </div>
        </div>
      )}

      {!canRun && nextRunTime && phase === "cooldown" && (
        <div className="mb-5 px-5 py-4 bg-amber-50 border border-amber-200 rounded-lg text-sm text-amber-700 flex items-start gap-3">
          <span className="text-lg shrink-0">🔒</span>
          <div>
            <div className="font-medium">Pipeline cooldown in progress</div>
            <div className="text-amber-600 mt-1">Next request allowed {formatTimeUntilActive(nextRunTime)}</div>
          </div>
        </div>
      )}

      {runPipeline.data && (
        <div className="mb-5 px-5 py-4 bg-green-50 border border-green-200 rounded-lg text-sm text-green-700 flex items-start gap-3">
          <span className="text-lg shrink-0">✓</span>
          <div>
            <div className="font-medium">Pipeline queued successfully</div>
            <div className="text-green-600 mt-1">Refresh in a few moments to see new trends</div>
          </div>
        </div>
      )}

      {runPipeline.isError && (
        <div className="mb-4 px-4 py-3 bg-red-50 border border-red-100 rounded-lg text-sm text-red-700">
          Failed to start pipeline. Please try again.
        </div>
      )}

      {/* Source filter */}
      <div className="section-header mb-5">
        <h2>Filter by source</h2>
      </div>
      <div className="flex gap-2 mb-8 flex-wrap">
        {SOURCES.map((s) => (
          <button
            key={s}
            onClick={() => setSource(s)}
            className={`badge cursor-pointer capitalize transition-colors ${
              source === s ? "bg-brand-500 text-white" : "badge-gray hover:bg-gray-200"
            }`}
          >
            {s}
          </button>
        ))}
      </div>

      {isLoading && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="card h-32 animate-pulse bg-gray-100" />
          ))}
        </div>
      )}

      {!isLoading && (!trends || trends.length === 0) && (
        <div className="card text-center py-12 text-gray-400 text-sm">
          No trends found. Click "Run pipeline" to fetch trends.
        </div>
      )}

      {!isLoading && trends && trends.length > 0 && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {trends.map((t) => <TrendCard key={t.id} trend={t} />)}
        </div>
      )}
    </AppLayout>
  );
}
