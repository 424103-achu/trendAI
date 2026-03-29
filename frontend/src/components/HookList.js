"use client";
import { useState } from "react";
import clsx from "clsx";

const EMOTION_STYLES = {
  curiosity:   { badge: "badge-blue",   icon: "🔍" },
  story:       { badge: "badge-purple", icon: "📖" },
  problem:     { badge: "badge-amber",  icon: "⚠️" },
  contrarian:  { badge: "badge-teal",   icon: "↔️" },
};

const ALL_TYPES = ["all", "curiosity", "story", "problem", "contrarian"];

export default function HookList({ hooks = [] }) {
  const [filter, setFilter] = useState("all");

  const visible = filter === "all" ? hooks : hooks.filter((h) => h.emotion_type === filter);

  return (
    <div>
      <div className="flex gap-2 mb-4 flex-wrap">
        {ALL_TYPES.map((t) => (
          <button
            key={t}
            onClick={() => setFilter(t)}
            className={clsx(
              "badge cursor-pointer transition-colors capitalize",
              filter === t ? "bg-brand-500 text-white" : "badge-gray hover:bg-gray-200"
            )}
          >
            {t}
          </button>
        ))}
      </div>

      <div className="space-y-2">
        {visible.length === 0 && (
          <p className="text-sm text-gray-400 py-4 text-center">No hooks yet — run the pipeline first.</p>
        )}
        {visible.map((hook) => {
          const style = EMOTION_STYLES[hook.emotion_type] ?? { badge: "badge-gray", icon: "💬" };
          return (
            <div key={hook.id} className="flex items-start gap-3 p-3 bg-gray-50 rounded-lg border border-gray-100">
              <span className="text-sm mt-0.5">{style.icon}</span>
              <div className="flex-1 min-w-0">
                <p className="text-sm text-gray-800">"{hook.hook_text}"</p>
              </div>
              <span className={clsx("badge shrink-0", style.badge)}>{hook.emotion_type}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
