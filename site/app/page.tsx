import { Copy } from "./Copy";
import { Curve } from "./Curves";
import { Pad } from "./Pad";

const REPO = "https://github.com/hp-8/engram";
const INSTALL = `pip install "engram[embeddings] @ git+${REPO}"`;
const CONNECT = "claude mcp add engram -- engram-mcp";

function GitHubMark() {
  return (
    <svg viewBox="0 0 16 16" width="18" height="18" aria-hidden="true">
      <path
        fill="currentColor"
        d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"
      />
    </svg>
  );
}

function SheetHead({ title, n }: { title: string; n: number }) {
  return (
    <header className="padhead padhead--slim">
      <div className="padhead__box">
        <span className="padhead__label">Subject</span>
        <span className="padhead__value">{title}</span>
      </div>
      <div className="padhead__box padhead__box--sheet">
        <span className="padhead__label">Sheet</span>
        <span className="padhead__value">
          {n} of 4
        </span>
      </div>
    </header>
  );
}

export default function Home() {
  return (
    <main className="pad">
      <nav className="topline" aria-label="Main">
        <a className="topline__name" href="#top">
          engram
        </a>
        <div className="topline__links">
          <a href="#forgetting">How it forgets</a>
          <a href="#agents">Any agent</a>
          <a href="#private">Private</a>
          <a className="topline__gh" href={REPO}>
            <GitHubMark /> GitHub
          </a>
        </div>
      </nav>

      <div id="top">
        <Pad>
          <div className="lead">
            <h1 id="headline">Memory for coding agents that forgets on purpose.</h1>
            <p className="lead__sub">
              engram keeps the decisions, learnings and preferences from every session, for any agent. Old
              decisions stay until they are replaced. Stale learnings fade. Nothing is ever deleted. No API keys,
              no model, no server.
            </p>
            <div className="lead__actions">
              <Copy text={INSTALL} label="install command" />
              <a className="btn" href={REPO}>
                <GitHubMark /> View on GitHub
              </a>
            </div>
          </div>
        </Pad>
      </div>

      <section className="sheet" id="forgetting" aria-labelledby="forgetting-h">
        <SheetHead title="How it forgets" n={2} />
        <div className="sheet__body">
          <h2 id="forgetting-h">Each kind of memory ages differently.</h2>
          <p className="prose">
            Forgetting is demotion, never deletion. Every record stays on file. A score decides whether it comes up
            on its own, and every recall that turns out useful pushes it back up.
          </p>
          <div className="kinds">
            <article className="kind">
              <h3>
                <span className="entry__kind kind--decision">Decision</span> Stays until replaced
              </h3>
              <p>
                A two year old reason for avoiding a database can be the most valuable note you have. Decisions never
                decay. When a new one replaces it, the old one is struck through and kept as history.
              </p>
              <Curve kind="Decision" supersededAt={360} />
            </article>
            <article className="kind">
              <h3>
                <span className="entry__kind kind--learning">Learning</span> 90 day half life
              </h3>
              <p>
                Library quirks and version details go stale. Learnings fade unless they keep being recalled, and each
                recall resets the clock.
              </p>
              <Curve kind="Learning" />
            </article>
            <article className="kind">
              <h3>
                <span className="entry__kind kind--preference">Preference</span> 365 day half life
              </h3>
              <p>Taste changes slowly. Preferences fade over a year and apply across every project.</p>
              <Curve kind="Preference" />
            </article>
          </div>
        </div>
      </section>

      <section className="sheet" id="agents" aria-labelledby="agents-h">
        <SheetHead title="Any agent" n={3} />
        <div className="sheet__body split">
          <div>
            <h2 id="agents-h">Your agent does the remembering.</h2>
            <p className="prose">
              The agent was there for the whole session, so it writes the memories itself through two MCP tools,{" "}
              <code>remember</code> and <code>recall</code>. engram stores, ranks and forgets them. Recall mixes
              keyword search with small embeddings that run on a normal CPU.
            </p>
            <p className="prose">
              Works with anything that speaks MCP: Claude Code, Codex, Cursor, Windsurf, Devin, Cline and more.
            </p>
          </div>
          <ol className="steps">
            <li>
              <span className="steps__n">Install</span>
              <Copy text={INSTALL} label="install command" />
            </li>
            <li>
              <span className="steps__n">Connect your agent</span>
              <Copy text={CONNECT} label="connect command" />
              <span className="steps__note">Or add engram-mcp to any MCP client config.</span>
            </li>
            <li>
              <span className="steps__n">Work as usual</span>
              <span className="steps__note">
                The agent recalls when it starts in a project and records when something durable happens.
              </span>
            </li>
          </ol>
        </div>
      </section>

      <section className="sheet" id="private" aria-labelledby="private-h">
        <SheetHead title="Private by design" n={4} />
        <div className="sheet__body">
          <h2 id="private-h">Public tool. Your memory stays yours.</h2>
          <ul className="facts">
            <li>
              <strong>One file on your machine.</strong> Everything lives in <code>~/.engram</code>, never in a repo.
            </li>
            <li>
              <strong>Secrets redacted before saving.</strong> API keys, tokens and passwords never reach storage.
            </li>
            <li>
              <strong>No keys, no model, no server.</strong> Optional Graphiti engine if you want your own LLM.
            </li>
            <li>
              <strong>No telemetry.</strong> Third party tracking is switched off by default.
            </li>
          </ul>
          <div className="close">
            <p className="close__line">Give your agent a memory worth keeping.</p>
            <div className="lead__actions">
              <Copy text={INSTALL} label="install command" />
              <a className="btn" href={REPO}>
                <GitHubMark /> View on GitHub
              </a>
            </div>
          </div>
        </div>
      </section>

      <footer className="foot">
        <span>
          Built by <a href="https://harshpatadia.com">Harsh Patadia</a>
        </span>
        <a href={`${REPO}/blob/main/docs/system-design.md`}>System design</a>
      </footer>
    </main>
  );
}
