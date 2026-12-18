// Same policy as src/engram/forgetting.py, so the demo behaves like the real thing.
export type Kind = "Decision" | "Learning" | "Preference";

const POLICY: Record<Kind, { base: number; halfLife: number | null }> = {
  Decision: { base: 1.0, halfLife: null },
  Learning: { base: 0.9, halfLife: 90 },
  Preference: { base: 0.8, halfLife: 365 },
};
export const SURFACE = 0.25;

export function salience(kind: Kind, daysSinceUse: number, uses: number): number {
  const p = POLICY[kind];
  const decay = p.halfLife === null ? 1 : Math.pow(0.5, Math.max(daysSinceUse, 0) / p.halfLife);
  return p.base * decay * (1 + Math.log1p(uses) * 0.25);
}

export type Entry = {
  id: string;
  kind: Kind;
  day: number;
  fact: string;
  reason?: string;
  rejected?: string;
  recalls?: number[];
  supersededAt?: number;
  supersedes?: string;
};

// Example memories for the demo. Not real user data.
export const ENTRIES: Entry[] = [
  { id: "a3f9", kind: "Decision", day: 0, fact: "Use Redis for the job queue.", reason: "it was quick to set up", supersededAt: 210 },
  { id: "b71c", kind: "Learning", day: 12, fact: "Supabase RLS returns empty rows, not an error, when a policy blocks a read.", recalls: [70, 160, 290, 410] },
  { id: "c204", kind: "Preference", day: 30, fact: "No emojis in UI copy or commit messages." },
  { id: "d88e", kind: "Learning", day: 45, fact: "The staging database resets every Sunday night." },
  { id: "e5b2", kind: "Decision", day: 210, fact: "Use Postgres for the job queue.", reason: "it's one less thing to run", rejected: "Redis", supersedes: "a3f9" },
  { id: "f016", kind: "Learning", day: 300, fact: "Webhook retries arrive out of order; dedupe on event id." },
];

export type EntryState = { visible: boolean; score: number; surfaced: boolean; superseded: boolean; lastRecall: number | null };

export function stateAt(entry: Entry, today: number): EntryState {
  const visible = today >= entry.day;
  const past = (entry.recalls ?? []).filter((d) => d <= today);
  const lastUse = past.length ? past[past.length - 1] : entry.day;
  const superseded = entry.supersededAt !== undefined && today >= entry.supersededAt;
  const score = superseded ? 0 : salience(entry.kind, today - lastUse, past.length);
  return { visible, score, surfaced: !superseded && score >= SURFACE, superseded, lastRecall: past.length ? lastUse : null };
}
