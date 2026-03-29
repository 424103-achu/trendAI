"use client";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import AppLayout from "@/components/AppLayout";
import AnalyticsChart from "@/components/AnalyticsChart";
import { analyticsApi } from "@/lib/api";

export default function AnalyticsPage() {
  const qc = useQueryClient();
  const [form, setForm] = useState({ followers: "", views: "", likes: "", comments: "" });

  const { data: records, isLoading } = useQuery({
    queryKey: ["analytics"],
    queryFn: () => analyticsApi.list().then((r) => r.data),
  });

  const submit = useMutation({
    mutationFn: (data) => analyticsApi.submit(data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["analytics"] });
      setForm({ followers: "", views: "", likes: "", comments: "" });
    },
  });

  const latest = records?.[0];

  function handleSubmit(e) {
    e.preventDefault();
    submit.mutate({
      followers: parseInt(form.followers),
      views:     parseInt(form.views),
      likes:     parseInt(form.likes),
      comments:  parseInt(form.comments),
    });
  }

  return (
    <AppLayout>
      <div className="page-header">
        <h1>Analytics</h1>
        <p>Track your creator growth over time</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        {/* Left: submit form */}
        <div className="card-lg">
          <h2 className="text-sm font-semibold text-gray-900 mb-6 flex items-center gap-2">
            <span>📋</span> Submit metrics
          </h2>
          <form onSubmit={handleSubmit} className="space-y-3">
            {[
              { key: "followers", label: "Followers" },
              { key: "views",     label: "Total views" },
              { key: "likes",     label: "Total likes" },
              { key: "comments",  label: "Total comments" },
            ].map(({ key, label }) => (
              <div key={key}>
                <label className="block text-xs font-medium text-gray-400 mb-1">{label}</label>
                <input
                  type="number"
                  min="0"
                  value={form[key]}
                  onChange={(e) => setForm((f) => ({ ...f, [key]: e.target.value }))}
                  required
                  className="input-field"
                  placeholder="0"
                />
              </div>
            ))}
            <button
              type="submit"
              disabled={submit.isPending}
              className="w-full btn-primary py-2.5 mt-1"
            >
              {submit.isPending ? "Analysing…" : "Analyse"}
            </button>
          </form>
        </div>

        {/* Right: results */}
        <div className="lg:col-span-2 space-y-4">
          {/* Latest scores */}
          {latest && (
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
              {[
                { label: "Followers",       value: latest.followers.toLocaleString() },
                { label: "Engagement rate", value: `${latest.engagement_rate}%` },
                { label: "Growth score",    value: `${latest.growth_score}/100` },
                { label: "Views",           value: latest.views.toLocaleString() },
              ].map(({ label, value }) => (
                <div key={label} className="card text-center">
                  <p className="text-xs text-gray-400 mb-1">{label}</p>
                  <p className="text-lg font-semibold text-gray-900">{value}</p>
                </div>
              ))}
            </div>
          )}

          {/* Chart */}
          <div className="card">
            <h2 className="text-sm font-semibold text-gray-700 mb-4">Growth over time</h2>
            {isLoading ? (
              <div className="h-48 animate-pulse bg-gray-100 rounded-lg" />
            ) : (
              <AnalyticsChart data={records ?? []} />
            )}
          </div>

          {/* AI Recommendations */}
          {latest?.recommendations && (
            <div className="card-lg">
              <h2 className="text-sm font-semibold text-gray-900 mb-4 flex items-center gap-2">
                <span>🧠</span> AI recommendations
              </h2>
              <ul className="space-y-3">
                {latest.recommendations.split("|").filter(Boolean).map((rec, i) => (
                  <li key={i} className="flex items-start gap-3 text-sm text-gray-700">
                    <span className="text-brand-500 font-bold flex-shrink-0 mt-0.5">✓</span>
                    {rec.trim()}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      </div>
    </AppLayout>
  );
}
