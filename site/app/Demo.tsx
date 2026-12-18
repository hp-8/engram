"use client";

import { useEffect, useRef, useState } from "react";
import gsap from "gsap";
import { ENTRIES, stateAt } from "./memory";

const MAX_DAY = 540;
const START_DAY = 260;
const pct = (d: number) => `${(d / MAX_DAY) * 100}%`;

// Moments worth marking on the timeline: when memories were made, recalled or replaced.
const MARKS = ENTRIES.flatMap((e) => [
  { day: e.day, type: "made" as const },
  ...(e.recalls ?? []).map((d) => ({ day: d, type: "recall" as const })),
  ...(e.supersededAt !== undefined ? [{ day: e.supersededAt, type: "replace" as const }] : []),
]);

export function Demo() {
  const [day, setDay] = useState(0);
  const touched = useRef(false);
  const card = useRef<HTMLElement>(null);

  // Run the clock forward once, the first time the card comes into view.
  useEffect(() => {
    const el = card.current;
    if (!el) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setDay(START_DAY);
      return;
    }
    let tween: gsap.core.Tween | undefined;
    const io = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting || touched.current) return;
        io.disconnect();
        const clock = { d: 0 };
        tween = gsap.to(clock, {
          d: START_DAY,
          duration: 2.8,
          delay: 0.3,
          ease: "expo.inOut",
          onUpdate: () => {
            if (!touched.current) setDay(Math.round(clock.d));
          },
        });
      },
      { threshold: 0.35 },
    );
    io.observe(el);
    return () => {
      io.disconnect();
      tween?.kill();
    };
  }, []);

  const shown = ENTRIES.filter((e) => stateAt(e, day).visible);
  const live = shown.filter((e) => stateAt(e, day).surfaced).length;

  return (
    <section className="demo" ref={card} aria-labelledby="demo-h">
      <div className="demo__head">
        <h2 id="demo-h" className="demo__title">
          How memories age
        </h2>
        <p className="demo__caption">Drag the timeline to move through a project's life.</p>
      </div>

      <div className="panel">
        <div className="panel__bar">
          <span className="panel__path">~/.engram / my-app</span>
          <span className="panel__stats">
            <span>{shown.length} stored</span>
            <span className="panel__sep" aria-hidden="true" />
            <span className="panel__live">{live} surfacing</span>
          </span>
        </div>

        <div className="timeline">
          <div className="timeline__track" aria-hidden="true">
            <div className="timeline__fill" style={{ width: pct(day) }} />
            {MARKS.map((m, i) => (
              <span
                key={i}
                className={`timeline__mark timeline__mark--${m.type} ${day >= m.day ? "is-past" : ""}`}
                style={{ left: pct(m.day) }}
              />
            ))}
          </div>
          <input
            className="timeline__input"
            type="range"
            min={0}
            max={MAX_DAY}
            value={day}
            aria-label="Days since the project started"
            aria-valuetext={`Day ${day}`}
            onChange={(e) => {
              touched.current = true;
              setDay(Number(e.target.value));
            }}
          />
          <div className="timeline__labels" aria-hidden="true">
            <span>Day 0</span>
            <span className="timeline__now">Day {day}</span>
            <span>Day {MAX_DAY}</span>
          </div>
        </div>

        <ol className="rows" aria-live="polite">
          {shown.map((entry) => {
            const s = stateAt(entry, day);
            const status = s.superseded ? "replaced" : s.surfaced ? "live" : "faded";
            return (
              <li key={entry.id} className={`row row--${status}`}>
                <span className={`chip chip--${entry.kind.toLowerCase()}`}>{entry.kind}</span>
                <p className="row__fact">
                  <span className="row__text">
                    {entry.fact}
                    <span className="row__strike" aria-hidden="true" />
                  </span>
                  {entry.reason && <span className="row__why">Because {entry.reason}.</span>}
                </p>
                <span className="row__meta">
                  {s.superseded && <span className="tag tag--replaced">Replaced by a newer decision, kept in history</span>}
                  {status === "faded" && <span className="tag">Faded from recall, still stored</span>}
                  {status === "live" && entry.kind === "Decision" && <span className="tag">Kept until replaced</span>}
                  {!s.superseded && s.lastRecall !== null && (
                    <span className="tag tag--recall" key={s.lastRecall}>
                      Recalled day {s.lastRecall}
                    </span>
                  )}
                  <span className="row__bar" title={`Strength ${s.score.toFixed(2)}`} aria-hidden="true">
                    <span style={{ transform: `scaleX(${Math.min(s.score, 1)})` }} />
                  </span>
                </span>
              </li>
            );
          })}
        </ol>

        <dl className="legend">
          <div>
            <dt><span className="legend__bar" aria-hidden="true" /> Strength</dt>
            <dd>How likely a memory comes up on its own. Below the line, it stops surfacing.</dd>
          </div>
          <div>
            <dt><span className="chip chip--decision">Decision</span></dt>
            <dd>Never fades. It only steps aside when a newer decision replaces it.</dd>
          </div>
          <div>
            <dt><span className="chip chip--learning">Learning</span></dt>
            <dd>Fades over about 3 months. Every recall makes it stronger again.</dd>
          </div>
          <div>
            <dt><span className="chip chip--preference">Preference</span></dt>
            <dd>Fades slowly, over about a year.</dd>
          </div>
        </dl>
        <p className="legend__foot">
          Nothing is ever deleted. Faded and replaced memories stay stored, and your agent can still find them when it
          asks directly.
        </p>
      </div>
    </section>
  );
}
