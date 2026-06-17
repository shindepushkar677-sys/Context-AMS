import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Context-Aware Memory Engine",
  description: "AI memory system that remembers, reasons, and forgets contextually."
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
