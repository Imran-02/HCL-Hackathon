
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Activity,
  BrainCircuit,
  CalendarDays,
  SlidersHorizontal,
  History,
  Settings,
  ShieldCheck,
} from "lucide-react";

const menu = [
  { name: "Factory Overview", path: "/", icon: LayoutDashboard },
  { name: "Machine Intelligence", path: "/machines", icon: Activity },
  { name: "AI Investigation", path: "/investigation", icon: BrainCircuit },
  { name: "Maintenance Planner", path: "/maintainence", icon: CalendarDays },
  { name: "What-If Simulator", path: "/simulator", icon: SlidersHorizontal },
  { name: "Decision History", path: "/history", icon: History },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="w-64 min-h-screen bg-[#101C32] text-white p-5">
      <div className="flex items-center gap-3 mb-10">
        <ShieldCheck className="text-blue-400" size={30} />
        <div>
          <h1 className="text-xl font-bold">AegisOps</h1>
          <p className="text-xs text-gray-400">Reliability Intelligence</p>
        </div>
      </div>

      <p className="text-xs text-gray-400 mb-4">WORKSPACE</p>

      <nav className="space-y-2">
        {menu.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.path;

          return (
            <Link
              key={item.path}
              href={item.path}
              className={`flex items-center gap-3 p-3 rounded-lg transition ${
                active
                  ? "bg-blue-600 text-white"
                  : "text-gray-300 hover:bg-slate-700"
              }`}
            >
              <Icon size={19} />
              <span className="text-sm">{item.name}</span>
            </Link>
          );
        })}
      </nav>

      <div className="mt-12 border-t border-slate-700 pt-5">
        <div className="flex items-center gap-3">
          <Settings size={19} />
          <span className="text-sm">Settings</span>
        </div>
      </div>
    </aside>
  );
}
