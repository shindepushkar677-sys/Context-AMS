import { openai } from "@ai-sdk/openai";
import { convertToModelMessages, streamText, UIMessage } from "ai";

export const runtime = "nodejs";

const BACKEND_URL = process.env.BACKEND_URL ?? "http://127.0.0.1:8000/api";

type RetrievalResponse = {
  explanation: string;
  memories: Array<{
    id: string;
    content: string;
    score: number;
  }>;
};

async function retrieveMemories(query: string): Promise<RetrievalResponse> {
  const res = await fetch(`${BACKEND_URL}/retrieve_memory`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      query,
      top_k: 5,
      context_tags: []
    })
  });

  if (!res.ok) throw new Error("API failed");

  const data = await res.json();
  return data;
}

async function storeMemory(content: string, context_tags: string[] = []): Promise<void> {
  const res = await fetch(`${BACKEND_URL}/store_memory`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      content,
      context_tags
    })
  });

  if (!res.ok) throw new Error("API failed");

  await res.json();
}

export async function POST(req: Request) {
  const body = (await req.json()) as { messages: UIMessage[] };
  const messages = body.messages ?? [];
  const last = messages.at(-1);
  const userText =
    last?.parts?.find((part) => part.type === "text" && "text" in part)?.text?.trim() ?? "";

  if (userText) {
    await storeMemory(userText, ["user_query"]);
  }

  const memoryContext = userText ? await retrieveMemories(userText) : { explanation: "", memories: [] };
  const citedMemory = memoryContext.memories.map((m) => `- (${m.score.toFixed(2)}) ${m.content}`).join("\n");

  const result = streamText({
    model: openai("gpt-4o-mini"),
    system: [
      "You are Context-Aware Memory Engine assistant.",
      "Ground your answer in retrieved memories when relevant.",
      "Always end with a one-line explanation about which memories influenced the output.",
      `Retrieved memories:\n${citedMemory || "- none"}`,
      `Retrieval note: ${memoryContext.explanation || "none"}.`
    ].join("\n"),
    messages: convertToModelMessages(messages),
    async onFinish(event) {
      if (event.text?.trim()) {
        await storeMemory(event.text, ["assistant_response"]);
      }
    }
  });

  return result.toUIMessageStreamResponse();
}
