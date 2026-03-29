import clsx from "clsx";

const PLATFORM_STYLES = {
  youtube:   { badge: "badge-blue",   label: "YouTube" },
  instagram: { badge: "badge-purple", label: "Instagram" },
  thread:    { badge: "badge-gray",   label: "Thread" },
};

const TYPE_STYLES = {
  "long-form": "badge-teal",
  short:       "badge-amber",
  carousel:    "badge-purple",
  reel:        "badge-blue",
  thread:      "badge-gray",
  post:        "badge-gray",
};

export default function IdeaCard({ idea }) {
  const p = PLATFORM_STYLES[idea.platform] ?? { badge: "badge-gray", label: idea.platform };

  return (
    <div className="card hover:shadow-md transition-shadow">
      <div className="flex items-center gap-2 mb-2">
        <span className={clsx("badge", p.badge)}>{p.label}</span>
        {idea.content_type && (
          <span className={clsx("badge", TYPE_STYLES[idea.content_type] ?? "badge-gray")}>
            {idea.content_type}
          </span>
        )}
      </div>
      <p className="text-sm text-gray-800 leading-snug">{idea.idea_text}</p>
    </div>
  );
}
