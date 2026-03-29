"use client";
import { useQuery } from "@tanstack/react-query";
import AppLayout from "@/components/AppLayout";
import PlannerView from "@/components/PlannerView";
import { plannerApi } from "@/lib/api";

export default function PlannerPage() {
  const { data: plan, isLoading } = useQuery({
    queryKey: ["planner"],
    queryFn: () => plannerApi.get().then((r) => r.data),
  });

  // Platform distribution
  const platformCounts = (plan ?? []).reduce((acc, item) => {
    acc[item.platform] = (acc[item.platform] || 0) + 1;
    return acc;
  }, {});

  return (
    <AppLayout>
      <div className="page-header">
        <h1>Weekly Planner</h1>
        <p>Your AI-generated 7-day content calendar</p>
      </div>

      {/* Summary row */}
      {plan && plan.length > 0 && (
        <div className="grid grid-cols-3 gap-4 mb-8">
          {Object.entries(platformCounts).map(([platform, count]) => (
            <div key={platform} className="card-lg text-center">
              <p className="text-xs text-gray-500 mb-2 capitalize font-medium">{platform}</p>
              <p className="text-3xl font-bold text-gray-900 mb-1">{count}</p>
              <p className="text-xs text-gray-500">posts</p>
            </div>
          ))}
        </div>
      )}

      {isLoading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-7 gap-3">
          {Array.from({ length: 7 }).map((_, i) => (
            <div key={i} className="card h-36 animate-pulse bg-gray-100" />
          ))}
        </div>
      ) : (
        <PlannerView plan={plan ?? []} />
      )}
    </AppLayout>
  );
}
