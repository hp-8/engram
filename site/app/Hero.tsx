"use client";

import { Fragment, useEffect, useRef } from "react";
import gsap from "gsap";
import { useGSAP } from "@gsap/react";
import { Copy, type CopyHandle } from "./Copy";
import { ArrowIcon, GitHubMark } from "./icons";

gsap.registerPlugin(useGSAP);

export const REPO = "https://github.com/hp-8/engram";
export const INSTALL = `pip install "agent-engram[embeddings] @ git+${REPO}"`;
const HEADLINE = "Your coding agent forgets everything.";

export function Hero() {
  const root = useRef<HTMLElement>(null);
  const copyRef = useRef<CopyHandle>(null);
  const gh = useRef<HTMLAnchorElement>(null);

  useGSAP(
    () => {
      const mm = gsap.matchMedia();
      mm.add("(prefers-reduced-motion: no-preference)", () => {
        const tl = gsap.timeline({ defaults: { ease: "expo.out" } });
        tl.from(".hero__word", { yPercent: 70, opacity: 0, filter: "blur(10px)", duration: 1.2, stagger: 0.06 })
          .from(".hero__sub", { y: 14, opacity: 0, duration: 1 }, "-=0.85")
          .from(".hero__actions > *", { y: 12, opacity: 0, duration: 0.9, stagger: 0.08 }, "-=0.8")
          .from(".nav > *", { opacity: 0, duration: 1 }, "-=1");
      });
    },
    { scope: root },
  );

  // Magnetic GitHub button: follows the pointer a few pixels, springs back.
  useEffect(() => {
    const el = gh.current;
    if (!el || window.matchMedia("(pointer: coarse), (prefers-reduced-motion: reduce)").matches) return;
    const xTo = gsap.quickTo(el, "x", { duration: 0.5, ease: "power3.out" });
    const yTo = gsap.quickTo(el, "y", { duration: 0.5, ease: "power3.out" });
    const move = (e: PointerEvent) => {
      const r = el.getBoundingClientRect();
      xTo((e.clientX - (r.left + r.width / 2)) * 0.18);
      yTo((e.clientY - (r.top + r.height / 2)) * 0.28);
    };
    const leave = () => {
      xTo(0);
      yTo(0);
    };
    el.addEventListener("pointermove", move);
    el.addEventListener("pointerleave", leave);
    return () => {
      el.removeEventListener("pointermove", move);
      el.removeEventListener("pointerleave", leave);
    };
  }, []);

  // Press C anywhere to copy the install command. And a hello for anyone in devtools.
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const t = e.target as HTMLElement;
      if (e.key.toLowerCase() !== "c" || e.metaKey || e.ctrlKey || e.altKey) return;
      if (t.closest("input, textarea, [contenteditable]")) return;
      copyRef.current?.copy();
    };
    window.addEventListener("keydown", onKey);
    console.log(
      "%cengram%c\nYou opened devtools, so you're our kind of person.\nIt's open source: " + REPO,
      "font: 600 20px system-ui; color: #f4f2ee",
      "font: 13px ui-monospace, monospace; color: #9aa0a6",
    );
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  return (
    <header className="hero" ref={root}>
      <nav className="nav" aria-label="Main">
        <span className="nav__mark">
          <span className="nav__dot" aria-hidden="true" />
          engram
        </span>
        <a className="nav__link" href={REPO}>
          <GitHubMark size={15} /> GitHub
        </a>
      </nav>

      <h1 className="hero__title" aria-label={HEADLINE}>
        {HEADLINE.split(" ").map((w, i) => (
          <Fragment key={i}>
            <span className="hero__wordwrap" aria-hidden="true">
              <span className="hero__word">{w}</span>
            </span>{" "}
          </Fragment>
        ))}
      </h1>
      <p className="hero__sub">
        engram helps it remember the stuff that matters, like why you made a call or what tripped you up last time.
        Old stuff fades from recall but stays stored, so nothing is ever deleted.
      </p>

      <div className="hero__actions">
        <Copy ref={copyRef} text={INSTALL} />
        <a className="btn" href={REPO} ref={gh}>
          <GitHubMark /> Star on GitHub <ArrowIcon />
        </a>
      </div>
      <p className="hero__hint">
        Press <kbd>C</kbd> to copy
      </p>
    </header>
  );
}
