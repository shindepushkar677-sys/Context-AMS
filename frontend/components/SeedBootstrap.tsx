"use client";

import { useEffect } from "react";

import { seedMemories } from "@/lib/api";

export function SeedBootstrap() {
  useEffect(() => {
    seedMemories().catch(() => null);
  }, []);

  return null;
}
