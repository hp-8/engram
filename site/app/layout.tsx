import type { Metadata } from "next";
import { Bricolage_Grotesque, Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const display = Bricolage_Grotesque({ subsets: ["latin"], weight: ["500", "600"], variable: "--font-display" });
const body = Geist({ subsets: ["latin"], variable: "--font-body" });
const mono = Geist_Mono({ subsets: ["latin"], variable: "--font-mono" });

const DESCRIPTION =
  "engram gives Claude Code, Codex, Cursor and any MCP coding agent long-term memory across sessions. Decisions, learnings and preferences, stored locally, old knowledge fades, nothing deleted. Free and open source.";

export const metadata: Metadata = {
  title: "engram: open source memory for your coding agent",
  description: DESCRIPTION,
  metadataBase: new URL("https://engram.harshpatadia.com"),
  alternates: { canonical: "/" },
  openGraph: {
    title: "engram",
    description: "Your coding agent forgets everything. engram helps it remember.",
    url: "https://engram.harshpatadia.com",
    type: "website",
  },
  twitter: { card: "summary", title: "engram", description: "Your coding agent forgets everything. engram helps it remember." },
};

const jsonLd = {
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  name: "engram",
  applicationCategory: "DeveloperApplication",
  operatingSystem: "macOS, Linux, Windows",
  description:
    "Open source long-term memory for AI coding agents. A local MCP server that records decisions, learnings and preferences across sessions, with old knowledge fading from recall and nothing ever deleted.",
  url: "https://engram.harshpatadia.com",
  downloadUrl: "https://github.com/hp-8/engram",
  softwareVersion: "0.1.0",
  programmingLanguage: "Python",
  isAccessibleForFree: true,
  codeRepository: "https://github.com/hp-8/engram",
  license: "https://www.apache.org/licenses/LICENSE-2.0",
  offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
  author: { "@type": "Person", name: "Harsh Patadia", url: "https://harshpatadia.com" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${display.variable} ${body.variable} ${mono.variable}`}>
      <head>
        <link rel="alternate" type="text/plain" href="/llms.txt" title="LLM index" />
        <link rel="alternate" type="text/plain" href="/llms-full.txt" title="Full text for LLMs" />
      </head>
      <body>
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
        {children}
      </body>
    </html>
  );
}
