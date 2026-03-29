import clsx from "clsx";

const SOURCE_BADGE = {
  reddit:  "badge-purple",
  youtube: "badge-blue",
  google:  "badge-amber",
};

const CATEGORY_BADGE = {
  Tech:     "badge-teal",
  Dev:      "badge-blue",
  Business: "badge-amber",
  Health:   "badge-teal",
  Finance:  "badge-purple",
  Creator:  "badge-amber",
  General:  "badge-gray",
};

export default function TrendCard({ trend }) {
  const score = trend.growth_score ?? 0;
  const barColor = score >= 80 ? "bg-brand-500" : score >= 60 ? "bg-amber-400" : "bg-gray-300";

  return (
    <div className="card hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between gap-3 mb-3">
        <h3 className="font-medium text-gray-900 text-sm leading-snug">{trend.trend_name}</h3>
        <span className={clsx("badge shrink-0", SOURCE_BADGE[trend.source] ?? "badge-gray")}>
          {trend.source}
        </span>
      </div>

      {trend.summary && (
        <p className="text-xs text-gray-500 mb-3 line-clamp-2">{trend.summary}</p>
      )}

      <div className="flex items-center gap-2 mb-3">
        <div className="flex-1 h-1.5 bg-gray-100 rounded-full overflow-hidden">
          <div className={clsx("h-full rounded-full", barColor)} style={{ width: `${score}%` }} />
        </div>
        <span className="text-xs font-semibold text-gray-700 w-8 text-right">{score}</span>
      </div>

      <div className="flex items-center gap-2">
        {trend.category && (
          <span className={clsx("badge", CATEGORY_BADGE[trend.category] ?? "badge-gray")}>
            {trend.category}
          </span>
        )}
        {trend.target_audience && (
          <span className="text-xs text-gray-400 truncate">{trend.target_audience}</span>
        )}
      </div>
    </div>
  );
}
