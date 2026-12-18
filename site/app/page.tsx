import { Copy } from "./Copy";
import { Demo } from "./Demo";
import { Hero, INSTALL, REPO } from "./Hero";
import { ArrowIcon, GitHubMark } from "./icons";
import { Loop } from "./Loop";
import { Setup } from "./Setup";

const FACTS = [
  { label: "License", value: "Apache 2.0", href: `${REPO}/blob/main/LICENSE` },
  { label: "Version", value: "0.1.0, early release", href: `${REPO}/blob/main/pyproject.toml` },
  { label: "Runs on", value: "Python 3.11+", href: `${REPO}#quickstart` },
  { label: "Docs", value: "README and system design", href: `${REPO}/blob/main/docs/system-design.md` },
  { label: "Tests", value: "Core policy and redaction", href: `${REPO}/tree/main/tests` },
];

export default function Home() {
  return (
    <main className="page">
      <Hero />

      <section className="block" aria-labelledby="loop-h">
        <h2 id="loop-h" className="section__title">
          Decide once. Your agent remembers next time.
        </h2>
        <Loop />
      </section>

      <Demo />

      <Setup install={INSTALL} />

      <section className="facts" aria-label="Project facts">
        {FACTS.map((f) => (
          <a key={f.label} className="facts__item" href={f.href}>
            <span className="facts__label">{f.label}</span>
            <span className="facts__value">{f.value}</span>
          </a>
        ))}
      </section>

      <section className="close" aria-labelledby="close-h">
        <h2 id="close-h" className="close__title">Give your agent a memory.</h2>
        <div className="hero__actions close__actions">
          <Copy text={INSTALL} />
          <a className="btn" href={REPO}>
            <GitHubMark /> Star on GitHub <ArrowIcon />
          </a>
        </div>
      </section>

      <footer className="foot">
        <span>Free and open source. Works with any agent that supports MCP.</span>
        <span>
          Made by <a href="https://harshpatadia.com">Harsh Patadia</a>
        </span>
      </footer>
    </main>
  );
}
