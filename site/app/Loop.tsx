"use client";

import { useRef } from "react";
import gsap from "gsap";
import { useGSAP } from "@gsap/react";

gsap.registerPlugin(useGSAP);

// The actual loop a developer buys: one session saves, a later session recalls.
export function Loop() {
  const root = useRef<HTMLDivElement>(null);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add("(prefers-reduced-motion: no-preference)", () => {
        const lines = gsap.utils.toArray<HTMLElement>(".term__line");
        gsap.set(lines, { opacity: 0, y: 6 });
        const io = new IntersectionObserver(
          ([e]) => {
            if (!e.isIntersecting) return;
            io.disconnect();
            gsap.to(lines, { opacity: 1, y: 0, duration: 0.6, ease: "expo.out", stagger: 0.32 });
          },
          { threshold: 0.4 },
        );
        if (root.current) io.observe(root.current);
        return () => io.disconnect();
      });
    },
    { scope: root },
  );

  return (
    <div className="loop" ref={root}>
      <div className="term">
        <div className="term__head">
          <span>Session 1</span>
          <span className="term__when">Monday</span>
        </div>
        <p className="term__line term__line--you">You: Redis or Postgres for the job queue?</p>
        <p className="term__line term__line--you">You: Let's go Postgres, it's one less thing to run.</p>
        <p className="term__line term__line--tool">
          <span className="term__fn">remember</span>(Decision, &quot;Use Postgres for the job queue&quot;, reason=&quot;one less
          thing to run&quot;, rejected=&quot;Redis&quot;)
        </p>
        <p className="term__line term__line--ok">Saved to ~/.engram on your machine</p>
      </div>

      <div className="loop__arrow" aria-hidden="true">
        <span>3 weeks later</span>
      </div>

      <div className="term">
        <div className="term__head">
          <span>Session 14, new chat</span>
          <span className="term__when">3 weeks later</span>
        </div>
        <p className="term__line term__line--you">You: Add a background job for sending invoices.</p>
        <p className="term__line term__line--tool">
          <span className="term__fn">recall</span>(&quot;background jobs&quot;, project=&quot;my-app&quot;)
        </p>
        <p className="term__line term__line--ok">Decision: Use Postgres for the job queue. Because it&apos;s one less thing to run.</p>
        <p className="term__line term__line--agent">Agent: Adding it to the Postgres queue you set up, not a new service.</p>
      </div>
    </div>
  );
}
