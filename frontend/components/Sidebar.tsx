"use client";

import { Brain, ChartLine, MessageCircle, Network } from "lucide-react";
import { motion } from "framer-motion";

export function Sidebar() {
  const nav = [
    { label: "Assistant", icon: MessageCircle },
    { label: "Memory Graph", icon: Network },
    { label: "Insights", icon: ChartLine }
  ];

  return (
    <aside className="glass-card w-full max-w-[240px] p-4">
      <div className="mb-8 flex items-center gap-3">
        <Brain className="text-emerald-300" />
        <div>
          <p className="text-sm text-slate-400">System</p>
          <p className="font-semibold tracking-tight">Memory Engine</p>
        </div>
      </div>

      <nav className="flex flex-col gap-2">
        {nav.map((item, idx) => (
          <motion.div
            key={item.label}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: idx * 0.05 }}
            className="flex items-center gap-3 rounded-xl border border-white/10 px-3 py-2 text-sm text-slate-200 hover:bg-white/10"
          >
            <item.icon size={16} />
            {item.label}
          </motion.div>
        ))}
      </nav>
    </aside>
  );
}
