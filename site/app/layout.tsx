import type { Metadata } from "next";
import { Barlow_Condensed, Atkinson_Hyperlegible, JetBrains_Mono } from "next/font/google";
import "./globals.css";

const lettering = Barlow_Condensed({ subsets: ["latin"], weight: ["500", "600", "700"], variable: "--font-lettering" });
const body = Atkinson_Hyperlegible({ subsets: ["latin"], weight: ["400", "700"], variable: "--font-body" });
const code = JetBrains_Mono({ subsets: ["latin"], weight: ["400", "500"], variable: "--font-code" });

export const metadata: Metadata = {
  title: "engram: memory for coding agents that forgets on purpose",
  description:
    "Open source long term memory for any coding agent. Decisions, learnings and preferences that persist, fade and get replaced, with no API keys and no server.",
  metadataBase: new URL("https://engram.harshpatadia.com"),
  openGraph: {
    title: "engram",
    description: "Memory for coding agents that forgets on purpose.",
    url: "https://engram.harshpatadia.com",
    type: "website",
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${lettering.variable} ${body.variable} ${code.variable}`}>
      <body>{children}</body>
    </html>
  );
}
