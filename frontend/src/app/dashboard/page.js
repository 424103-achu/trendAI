"use client";
import { useQuery, useMutation } from "@tanstack/react-query";
import AppLayout from "@/components/AppLayout";
import TrendCard from "@/components/TrendCard";
import { trendsApi, ideasApi, hooksApi, pipelineApi } from "@/lib/api";
import clsx from "clsx";

function MetricCard({ label, value, sub, color = "text-gray-900" }) {
  return (
    <div className="card">
      <p className="text-xs text-gray-400 mb-1">{label}</p>
      <p className={clsx("text-2xl font-semibold", color)}>{value}</p>
      {sub && <p className="text-xs text-brand-500 mt-0.5">{sub}</p>}
    </div>
  );
}

export default function DashboardPage() {
  const { data: trends } = useQuery({
    queryKey: ["trends"],
    queryFn: () => trendsApi.list({ limit: 5 }).then((r) => r.data),
  });
  const { data: ideas } = useQuery({
    queryKey: ["ideas"],
    queryFn: () => ideasApi.list({ limit: 3 }).then((r) => r.data),
  });
  const { data: hooks } = useQuery({
    queryKey: ["hooks"],
    queryFn: () => hooksApi.list({ limit: 3 }).then((r) => r.data),
  });

  const runPipeline = useMutation({
    mutationFn: () => pipelineApi.run(),
  });

  return (
    <AppLayout>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-xl font-semibold text-gray-900">Dashboard</h1>
          <p className="text-sm text-gray-400 mt-0.5">Your trend intelligence overview</p>
        </div>
     
        <button
          onClick={() => runPipeline.mutate()}
          disabled={runPipeline.isPending}
          className="btn-primary bg-brand-500 flex items-center gap-2"
        >
          {runPipeline.isPending ? (
            <span className="animate-spin">↻</span>
          ) : (
            <span>▶</span>
          )}
          {runPipeline.isPending ? "Running…" : "Run pipeline"}
        </button>
      </div>

      {runPipeline.data && (
        <div className="mb-4 px-4 py-3 bg-brand-50 border border-brand-100 rounded-lg text-sm text-brand-700">
          ✓ Pipeline queued — results will appear shortly.
        </div>
      )}

      {/* Metrics */}
      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6">
        <MetricCard label="Trends detected" value={trends?.length ?? 0} sub="from 3 sources" />
        <MetricCard label="Ideas generated" value={ideas?.length ?? 0} sub="across platforms" />
        <MetricCard label="Hooks created"   value={hooks?.length ?? 0} sub="4 types" />
        <MetricCard label="Status" value="Live" sub="pipeline ready" color="text-brand-500" />
      </div>

      {/* Top Trends */}
      <div className="mb-6">
        <h2 className="text-sm font-semibold text-gray-700 mb-3">Top trends</h2>
        {!trends || trends.length === 0 ? (
          <div className="card text-sm text-gray-400 text-center py-8">
            No trends yet — click "Run pipeline" to fetch trends.
          </div>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {trends.map((t) => <TrendCard key={t.id} trend={t} />)}
          </div>
        )}
      </div>

      {/* Recent Ideas */}
      {ideas && ideas.length > 0 && (
        <div>
          <h2 className="text-sm font-semibold text-gray-700 mb-3">Recent ideas</h2>
          <div className="space-y-2">
            {ideas.map((idea) => (
              <div key={idea.id} className="card flex items-start gap-3">
                <span className="badge badge-blue shrink-0">{idea.platform}</span>
                <p className="text-sm text-gray-700">{idea.idea_text}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </AppLayout>
  );
}
