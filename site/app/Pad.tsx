"use client";

import { useEffect, useRef, useState } from "react";
import { ENTRIES, stateAt } from "./memory";

const MAX_DAY = 540;
const START_DAY = 260;

export function Pad({ children }: { children: React.ReactNode }) {
  const [day, setDay] = useState(0);
  const touched = useRef(false);

  // One authored moment: the DATE box runs the pad forward on load, then hands over.
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setDay(START_DAY);
      return;
    }
    const start = performance.now();
    const duration = 2600;
    let frame = 0;
    const tick = (now: number) => {
      if (touched.current) return;
      const t = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(2, -10 * t);
      setDay(Math.round(START_DAY * (t === 1 ? 1 : eased)));
      if (t < 1) frame = requestAnimationFrame(tick);
    };
    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, []);

  const shown = ENTRIES.filter((e) => stateAt(e, day).visible);

  return (
    <section className="sheet sheet--first" aria-labelledby="headline">
      <header className="padhead">
        <div className="padhead__box">
          <span className="padhead__label">Project</span>
          <span className="padhead__value">engram</span>
        </div>
        <div className="padhead__box padhead__box--date">
          <label className="padhead__label" htmlFor="day">
            Date
          </label>
          <div className="date">
            <input
              id="day"
              type="range"
              min={0}
              max={MAX_DAY}
              value={day}
              aria-valuetext={`Day ${day}`}
              onChange={(e) => {
                touched.current = true;
                setDay(Number(e.target.value));
              }}
            />
            <output className="padhead__value date__out" htmlFor="day">
              Day {day}
            </output>
          </div>
        </div>
        <div className="padhead__box padhead__box--sheet">
          <span className="padhead__label">Sheet</span>
          <span className="padhead__value">1 of 4</span>
        </div>
      </header>

      <div className="sheet__body">
        {children}

        <div className="log" aria-live="polite">
          <p className="log__caption">
            Example memories from one project. Drag the date and watch them age.
          </p>
          <ol className="entries">
            {shown.map((entry) => {
              const s = stateAt(entry, day);
              const status = s.superseded ? "superseded" : s.surfaced ? "live" : "faded";
              return (
                <li key={entry.id} className={`entry entry--${status}`}>
                  <span className="entry__day">D{entry.day}</span>
                  <span className={`entry__kind kind--${entry.kind.toLowerCase()}`}>{entry.kind}</span>
                  <p className="entry__fact">
                    <span className="entry__text">{entry.fact}</span>
                    {entry.reason && <span className="entry__why"> Because {entry.reason}.</span>}
                    {entry.rejected && <span className="entry__why"> Rejected: {entry.rejected}.</span>}
                  </p>
                  <span className="entry__meta">
                    {s.superseded && <span className="mark mark--red">Replaced, kept as history</span>}
                    {!s.superseded && s.lastRecall !== null && (
                      <span className="stamp">Recalled D{s.lastRecall}</span>
                    )}
                    {status === "faded" && <span className="mark">Demoted, still stored</span>}
                    {status !== "superseded" && <span className="entry__score">{s.score.toFixed(2)}</span>}
                  </span>
                </li>
              );
            })}
          </ol>
        </div>
      </div>
    </section>
  );
}
