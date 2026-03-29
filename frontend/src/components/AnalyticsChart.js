"use client";
import {
  LineChart, Line, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer, Legend,
} from "recharts";
import { format, parseISO } from "date-fns";

export default function AnalyticsChart({ data = [] }) {
  if (data.length === 0) {
    return (
      <div className="flex items-center justify-center h-48 text-gray-400 text-sm">
        Submit analytics metrics to see your growth chart.
      </div>
    );
  }

  const chartData = [...data]
    .reverse()
    .map((item) => ({
      date: format(parseISO(item.created_at), "MMM d"),
      followers: item.followers,
      engagement: item.engagement_rate,
      score: item.growth_score,
    }));

  return (
    <ResponsiveContainer width="100%" height={240}>
      <LineChart data={chartData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
        <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
        <XAxis dataKey="date" tick={{ fontSize: 11, fill: "#9ca3af" }} />
        <YAxis yAxisId="left"  tick={{ fontSize: 11, fill: "#9ca3af" }} />
        <YAxis yAxisId="right" orientation="right" tick={{ fontSize: 11, fill: "#9ca3af" }} />
        <Tooltip
          contentStyle={{ fontSize: 12, borderRadius: 8, border: "1px solid #e5e7eb" }}
        />
        <Legend wrapperStyle={{ fontSize: 12 }} />
        <Line
          yAxisId="left"
          type="monotone"
          dataKey="followers"
          stroke="#1D9E75"
          strokeWidth={2}
          dot={false}
          name="Followers"
        />
        <Line
          yAxisId="right"
          type="monotone"
          dataKey="engagement"
          stroke="#7c3aed"
          strokeWidth={2}
          dot={false}
          name="Engagement %"
        />
        <Line
          yAxisId="right"
          type="monotone"
          dataKey="score"
          stroke="#f59e0b"
          strokeWidth={2}
          dot={false}
          name="Growth score"
        />
      </LineChart>
    </ResponsiveContainer>
  );
}
