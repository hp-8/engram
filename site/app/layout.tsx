import type { Metadata } from "next";
import { Bricolage_Grotesque, Geist, Geist_Mono } from "next/font/google";
import "./globals.css";

const display = Bricolage_Grotesque({ subsets: ["latin"], weight: ["500", "600"], variable: "--font-display" });
const body = Geist({ subsets: ["latin"], variable: "--font-body" });
const mono = Geist_Mono({ subsets: ["latin"], variable: "--font-mono" });

const DESCRIPTION =
  "Open source memory for any coding agent. engram remembers your decisions, learnings and preferences across sessions, lets old ones fade, and never deletes anything. No API keys, no server.";

export const metadata: Metadata = {
  title: "engram: a memory for your coding agent",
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
  description: DESCRIPTION,
  url: "https://engram.harshpatadia.com",
  codeRepository: "https://github.com/hp-8/engram",
  license: "https://www.apache.org/licenses/LICENSE-2.0",
  offers: { "@type": "Offer", price: "0", priceCurrency: "USD" },
  author: { "@type": "Person", name: "Harsh Patadia", url: "https://harshpatadia.com" },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${display.variable} ${body.variable} ${mono.variable}`}>
      <body>
        <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
        {children}
      </body>
    </html>
  );
}
