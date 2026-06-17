"use client";

import { useMemo } from "react";
import { useChat } from "ai/react";
import { motion } from "framer-motion";

export function ChatPanel() {
  const { messages, input, handleInputChange, handleSubmit, isLoading } = useChat({
    api: "/api/chat"
  });

  const sorted = useMemo(() => messages, [messages]);

  return (
    <section className="glass-card flex h-[72vh] flex-col p-4">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="text-lg font-semibold">Context Chat</h2>
        <div className="flex items-center gap-2 text-xs text-slate-300">
          <span className="pulse-dot" />
          Streaming
        </div>
      </div>

      <div className="flex-1 space-y-3 overflow-y-auto pr-1">
        {sorted.map((message, idx) => (
          <motion.div
            key={message.id}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: idx * 0.02 }}
            className={`rounded-2xl border px-3 py-2 text-sm ${
              message.role === "user"
                ? "ml-auto max-w-[85%] border-emerald-300/30 bg-emerald-400/10"
                : "mr-auto max-w-[85%] border-cyan-300/30 bg-cyan-400/10"
            }`}
          >
            {message.parts?.map((part, partIdx) => {
              if (part.type === "text") {
                return <p key={`${message.id}-${partIdx}`}>{part.text}</p>;
              }
              return null;
            })}
          </motion.div>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="mt-4 flex gap-2">
        <input
          value={input}
          onChange={handleInputChange}
          placeholder="Ask with context..."
          className="w-full rounded-xl border border-white/20 bg-white/5 px-4 py-3 text-sm text-slate-100 outline-none placeholder:text-slate-400"
        />
        <button
          type="submit"
          disabled={isLoading}
          className="rounded-xl bg-emerald-400 px-4 py-2 text-sm font-medium text-slate-900 disabled:opacity-50"
        >
          Send
        </button>
      </form>
    </section>
  );
}
