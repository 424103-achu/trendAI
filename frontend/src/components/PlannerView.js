import clsx from "clsx";

const DAYS_ORDER = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"];

const PLATFORM_COLOR = {
  youtube:   "border-l-blue-400",
  instagram: "border-l-purple-400",
  thread:    "border-l-gray-400",
};

const PLATFORM_BADGE = {
  youtube:   "badge-blue",
  instagram: "badge-purple",
  thread:    "badge-gray",
};

export default function PlannerView({ plan = [] }) {
  // Sort by canonical day order
  const sorted = [...plan].sort(
    (a, b) => DAYS_ORDER.indexOf(a.day) - DAYS_ORDER.indexOf(b.day)
  );

  if (sorted.length === 0) {
    return (
      <div className="text-center py-12 text-gray-400 text-sm">
        No plan yet — run the pipeline to generate your weekly calendar.
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-7 gap-3">
      {sorted.map((item) => (
        <div
          key={item.id ?? item.day}
          className={clsx(
            "bg-white border border-gray-200 border-l-4 rounded-lg p-3 shadow-sm",
            PLATFORM_COLOR[item.platform] ?? "border-l-gray-300"
          )}
        >
          <p className="text-xs font-semibold text-gray-400 uppercase tracking-wide mb-1">
            {item.day}
          </p>
          <span className={clsx("badge mb-2", PLATFORM_BADGE[item.platform] ?? "badge-gray")}>
            {item.platform}
          </span>
          <p className="text-xs font-medium text-gray-700 mb-1">{item.content_type}</p>
          <p className="text-xs text-gray-600 leading-relaxed line-clamp-3">{item.topic}</p>
          {item.hook && (
            <p className="text-xs text-gray-400 mt-2 italic line-clamp-2">"{item.hook}"</p>
          )}
        </div>
      ))}
    </div>
  );
}
