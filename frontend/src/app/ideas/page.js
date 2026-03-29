"use client";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import AppLayout from "@/components/AppLayout";
import IdeaCard from "@/components/IdeaCard";
import HookList from "@/components/HookList";
import { ideasApi, hooksApi } from "@/lib/api";

const PLATFORMS = ["all", "youtube", "instagram", "thread"];

export default function IdeasPage() {
  const [tab, setTab]           = useState("ideas");
  const [platform, setPlatform] = useState("all");

  const { data: ideas, isLoading: ideasLoading } = useQuery({
    queryKey: ["ideas", platform],
    queryFn: () =>
      ideasApi
        .list({ limit: 60, ...(platform !== "all" && { platform }) })
        .then((r) => r.data),
    enabled: tab === "ideas",
  });

  const { data: hooks, isLoading: hooksLoading } = useQuery({
    queryKey: ["hooks"],
    queryFn: () => hooksApi.list({ limit: 80 }).then((r) => r.data),
    enabled: tab === "hooks",
  });

  return (
    <AppLayout>
      <div className="page-header">
        <h1>Ideas &amp; Hooks</h1>
        <p>AI-generated content ideas and viral hooks</p>
      </div>

      {/* Tab bar */}
      <div className="flex border-b border-gray-200 mb-8 -mx-8 px-8">
        {["ideas", "hooks"].map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`pb-3 mr-8 text-sm font-medium border-b-2 transition-colors capitalize ${
              tab === t
                ? "border-brand-500 text-brand-700"
                : "border-transparent text-gray-400 hover:text-gray-600"
            }`}
          >
            {t === "ideas" ? "💡 Ideas" : "🎣 Hooks"}
          </button>
        ))}
      </div>

      {tab === "ideas" && (
        <>
          {/* Platform filter */}
          <div className="section-header mb-5">
            <h2>Filter by platform</h2>
          </div>
          <div className="flex gap-2 mb-8 flex-wrap">
            {PLATFORMS.map((p) => (
              <button
                key={p}
                onClick={() => setPlatform(p)}
                className={`badge cursor-pointer capitalize transition-colors ${
                  platform === p ? "bg-brand-500 text-white" : "badge-gray hover:bg-gray-200"
                }`}
              >
                {p}
              </button>
            ))}
          </div>

          {ideasLoading && (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {Array.from({ length: 9 }).map((_, i) => (
                <div key={i} className="card h-24 animate-pulse bg-gray-100" />
              ))}
            </div>
          )}

          {!ideasLoading && ideas && ideas.length > 0 && (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {ideas.map((idea) => <IdeaCard key={idea.id} idea={idea} />)}
            </div>
          )}

          {!ideasLoading && (!ideas || ideas.length === 0) && (
            <div className="card text-center py-12 text-gray-400 text-sm">
              No ideas yet. Run the pipeline from the dashboard.
            </div>
          )}
        </>
      )}

      {tab === "hooks" && (
        <div className="card">
          {hooksLoading ? (
            <div className="space-y-2">
              {Array.from({ length: 6 }).map((_, i) => (
                <div key={i} className="h-12 animate-pulse bg-gray-100 rounded-lg" />
              ))}
            </div>
          ) : (
            <HookList hooks={hooks ?? []} />
          )}
        </div>
      )}
    </AppLayout>
  );
}
