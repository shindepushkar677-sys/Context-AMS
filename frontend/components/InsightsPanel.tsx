"use client";

import { motion } from "framer-motion";
import { useEffect, useState } from "react";

import { getMemoryGraph } from "@/lib/api";
import { MemoryInsights } from "@/lib/types";

export function InsightsPanel() {
  const [insights, setInsights] = useState<MemoryInsights | null>(null);

  useEffect(() => {
    let alive = true;

    const load = async () => {
      try {
        const graph = await getMemoryGraph();
        if (alive) {
          setInsights(graph.insights);
        }
      } catch {
        if (alive) {
          setInsights(null);
        }
      }
    };

    load();
    const interval = setInterval(load, 5000);
    return () => {
      alive = false;
      clearInterval(interval);
    };
  }, []);

  return (
    <motion.section
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-card h-[36vh] p-4"
    >
      <h3 className="mb-3 text-sm font-semibold uppercase tracking-wide text-slate-300">Memory Insights</h3>
      <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
        <article className="rounded-xl border border-white/15 bg-white/5 p-3">
          <p className="text-xs text-slate-400">Total Memories</p>
          <p className="text-2xl font-semibold">{insights?.total_memories ?? 0}</p>
        </article>
        <article className="rounded-xl border border-white/15 bg-white/5 p-3">
          <p className="text-xs text-slate-400">Most Used</p>
          <p className="text-sm">
            {insights?.most_used?.[0]?.content?.slice(0, 64) ?? "No memory access yet."}
          </p>
        </article>
        <article className="rounded-xl border border-white/15 bg-white/5 p-3">
          <p className="text-xs text-slate-400">Decaying Memories</p>
          <p className="text-2xl font-semibold">{insights?.decaying_memories?.length ?? 0}</p>
        </article>
      </div>

      <div className="mt-3 rounded-xl border border-white/15 bg-white/5 p-3">
        <p className="mb-2 text-xs text-slate-400">Clusters</p>
        <div className="flex flex-wrap gap-2">
          {insights?.cluster_summary?.map((cluster) => (
            <span
              key={cluster.cluster_id}
              className="rounded-full border border-cyan-200/40 bg-cyan-200/10 px-3 py-1 text-xs text-cyan-100"
            >
              C{cluster.cluster_id}: {cluster.size} ({cluster.avg_importance})
            </span>
          )) ?? <span className="text-xs text-slate-400">No clusters yet.</span>}
        </div>
      </div>
    </motion.section>
  );
}
