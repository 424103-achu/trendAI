"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useAuthStore } from "@/lib/store";
import clsx from "clsx";

const nav = [
  { href: "/dashboard", label: "Dashboard", icon: "⬛" },
  { href: "/trends",    label: "Trends",    icon: "📈" },
  { href: "/ideas",     label: "Ideas",     icon: "💡" },
  { href: "/planner",   label: "Planner",   icon: "📅" },
  { href: "/analytics", label: "Analytics", icon: "📊" },
];

export default function Sidebar() {
  const pathname = usePathname();
  const logout = useAuthStore((s) => s.logout);

  return (
    <aside className="w-56 shrink-0 h-screen sticky top-0 bg-gradient-to-b from-white to-gray-50 border-r border-gray-200 flex flex-col">
      {/* Logo */}
      <div className="px-6 py-6 flex items-center gap-3 border-b border-gray-100">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-500 to-brand-600 flex items-center justify-center text-white text-sm font-bold shadow-sm">
          T
        </div>
        <div className="flex-1">
          <div className="font-bold text-gray-900 text-sm">TrendAI</div>
          <div className="text-xs text-gray-500">Trend Intelligence</div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-4 py-5 space-y-1.5">
        {nav.map(({ href, label, icon }) => (
          <Link
            key={href}
            href={href}
            className={clsx(
              "flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm font-medium transition-all duration-200",
              pathname.startsWith(href)
                ? "bg-brand-50 text-brand-700 shadow-xs border-l-2 border-brand-500 pl-3"
                : "text-gray-600 hover:bg-gray-100 hover:text-gray-900"
            )}
          >
            <span className="text-lg flex-shrink-0">{icon}</span>
            <span>{label}</span>
          </Link>
        ))}
      </nav>

      {/* Footer */}
      <div className="px-4 py-4 border-t border-gray-100 space-y-2">
        <button
          onClick={logout}
          className="w-full text-left flex items-center gap-3 px-3.5 py-2.5 rounded-lg text-sm text-gray-600 hover:bg-gray-100 hover:text-gray-900 transition-colors"
        >
          <span className="text-lg">🚪</span>
          <span>Logout</span>
        </button>
      </div>
    </aside>
  );
}
