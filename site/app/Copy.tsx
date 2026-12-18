"use client";

import { forwardRef, useImperativeHandle, useRef, useState } from "react";
import gsap from "gsap";
import { CheckIcon, CopyIcon } from "./icons";

export type CopyHandle = { copy: () => void };

export const Copy = forwardRef<CopyHandle, { text: string; prompt?: string }>(function Copy({ text, prompt = "$" }, ref) {
  const [done, setDone] = useState(false);
  const box = useRef<HTMLDivElement>(null);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      return;
    }
    setDone(true);
    if (box.current) {
      gsap.fromTo(box.current, { "--flash": 1 }, { "--flash": 0, duration: 0.9, ease: "power2.out" });
    }
    window.setTimeout(() => setDone(false), 1600);
  };

  useImperativeHandle(ref, () => ({ copy }));

  return (
    <div className="cmd" ref={box}>
      <span className="cmd__prompt" aria-hidden="true">
        {prompt}
      </span>
      <code className="cmd__text">{text}</code>
      <button type="button" className="cmd__btn" onClick={copy} aria-label={done ? "Copied" : "Copy install command"}>
        <span className={`cmd__icon ${done ? "is-done" : ""}`}>{done ? <CheckIcon /> : <CopyIcon />}</span>
      </button>
      <span className="sr-only" aria-live="polite">
        {done ? "Copied to clipboard" : ""}
      </span>
    </div>
  );
});
