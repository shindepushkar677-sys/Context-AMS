"use client";

import dynamic from "next/dynamic";
import { motion } from "framer-motion";
import { useEffect, useMemo, useState } from "react";

import { getMemoryGraph } from "@/lib/api";
import { MemoryGraphPayload } from "@/lib/types";

const ForceGraph2D = dynamic(() => import("react-force-graph-2d"), { ssr: false });

export function MemoryGraphPanel() {
  const [data, setData] = useState<MemoryGraphPayload | null>(null);

  useEffect(() => {
    let alive = true;

    const load = async () => {
      try {
        const graph = await getMemoryGraph();
        if (alive) {
          setData(graph);
        }
      } catch (error) {
        if (alive) {
          setData(null);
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

  const graph = useMemo(() => {
    if (!data) {
      return { nodes: [], links: [] as Array<Record<string, string>> };
    }
    return {
      nodes: data.nodes.map((node) => ({
        id: node.id,
        name: node.content.slice(0, 42),
        val: Math.max(node.importance * 12, 2),
        color: node.importance > 0.5 ? "#36d399" : "#fda4af"
      })),
      links: data.edges.map((edge) => ({
        source: edge.source_id,
        target: edge.target_id
      }))
    };
  }, [data]);

  return (
    <motion.section
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-card h-[36vh] p-4"
    >
      <h3 className="mb-2 text-sm font-semibold uppercase tracking-wide text-slate-300">Memory Graph</h3>
      <div className="h-[29vh] overflow-hidden rounded-xl border border-white/10">
        <ForceGraph2D
          graphData={graph}
          nodeRelSize={6}
          linkColor={() => "rgba(148,163,184,0.35)"}
          backgroundColor="rgba(0,0,0,0)"
          cooldownTicks={80}
        />
      </div>
    </motion.section>
  );
}
