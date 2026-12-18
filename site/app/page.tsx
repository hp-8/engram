import { Demo } from "./Demo";
import { Hero } from "./Hero";

export default function Home() {
  return (
    <main className="page">
      <Hero />
      <Demo />
      <footer className="foot">
        <span>Free and open source. Works with any agent that supports MCP.</span>
        <span>
          Made by <a href="https://harshpatadia.com">Harsh Patadia</a>
        </span>
      </footer>
    </main>
  );
}
