"use client";

import { useState } from "react";
import { Copy } from "./Copy";

const CONFIGS = {
  "Claude Code": { file: "Terminal", code: "claude mcp add engram -- engram-mcp" },
  Cursor: {
    file: "~/.cursor/mcp.json",
    code: `{
  "mcpServers": {
    "engram": { "command": "engram-mcp" }
  }
}`,
  },
  Codex: {
    file: "~/.codex/config.toml",
    code: `[mcp_servers.engram]
command = "engram-mcp"`,
  },
  "Any MCP agent": { file: "Your agent's MCP config", code: 'command: "engram-mcp"   # stdio server' },
} as const;

type Agent = keyof typeof CONFIGS;

export function Setup({ install }: { install: string }) {
  const [agent, setAgent] = useState<Agent>("Claude Code");
  const cfg = CONFIGS[agent];
  return (
    <section className="setup" aria-labelledby="setup-h">
      <h2 id="setup-h" className="section__title">
        Set up in 30 seconds
      </h2>
      <ol className="setup__steps">
        <li>
          <span className="setup__label">Install it</span>
          <Copy text={install} />
        </li>
        <li>
          <span className="setup__label">Connect your agent</span>
          <div className="tabs" role="tablist" aria-label="Agent">
            {(Object.keys(CONFIGS) as Agent[]).map((name) => (
              <button
                key={name}
                role="tab"
                aria-selected={agent === name}
                className={`tabs__tab ${agent === name ? "is-active" : ""}`}
                onClick={() => setAgent(name)}
              >
                {name}
              </button>
            ))}
          </div>
          <div className="code" role="tabpanel">
            <div className="code__file">{cfg.file}</div>
            <pre>
              <code>{cfg.code}</code>
            </pre>
          </div>
        </li>
        <li>
          <span className="setup__label">Keep working</span>
          <p className="setup__note">
            Your agent recalls when it starts on a project and saves decisions, learnings and preferences as they come up.
          </p>
        </li>
      </ol>

      <div className="trust">
        <h3 className="trust__title">Where your memories live</h3>
        <p>
          In one SQLite file on your machine, <code>~/.engram/memory.db</code>. No cloud, no account, no API keys, no
          telemetry. API keys, tokens and passwords are stripped out before anything is saved.
        </p>
      </div>
    </section>
  );
}
