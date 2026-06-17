import { MemoryGraphPayload } from "@/lib/types";

const BACKEND_URL = "http://127.0.0.1:8000/api";

export async function getMemoryGraph(): Promise<MemoryGraphPayload> {
  const res = await fetch(`${BACKEND_URL}/memory_graph`, {
    cache: "no-store"
  });

  if (!res.ok) throw new Error("API failed");

  const data = await res.json();
  return data;
}

export async function seedMemories(): Promise<void> {
  const res = await fetch(`${BACKEND_URL}/seed`, {
    method: "POST"
  });

  if (!res.ok) throw new Error("API failed");

  await res.json();
}
