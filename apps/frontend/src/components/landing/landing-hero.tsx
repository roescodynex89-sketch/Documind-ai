"use client";

import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowRight, Sparkles, FileText, Quote } from "lucide-react";
import { useReducedMotion } from "@/lib/hooks/use-reduced-motion";
import { StatusPill } from "@/components/shared/status-pill";

export function LandingHero() {
  const reduced = useReducedMotion();
  const container = reduced
    ? {}
    : {
        initial: "hidden",
        animate: "visible",
        variants: {
          hidden: { opacity: 0 },
          visible: { opacity: 1, transition: { staggerChildren: 0.08 } },
        },
      };
  const item = reduced
    ? {}
    : {
        variants: {
          hidden: { opacity: 0, y: 16 },
          visible: { opacity: 1, y: 0, transition: { duration: 0.5 } },
        },
      };

  return (
    <section className="relative overflow-hidden border-b border-border/60">
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 bg-[radial-gradient(ellipse_at_top,rgba(139,92,246,0.15),transparent_60%)]"
      />
      <motion.div
        {...container}
        className="relative mx-auto max-w-6xl px-4 py-20 sm:px-6 md:py-28 lg:py-32"
      >
        <motion.div {...item} className="flex justify-center">
          <StatusPill tone="accent" dot>
            Shared Demo Workspace · No login required
          </StatusPill>
        </motion.div>

        <motion.h1
          {...item}
          className="mx-auto mt-6 max-w-3xl text-center text-4xl font-semibold tracking-tight sm:text-5xl md:text-6xl"
        >
          Chat With Your Documents.{" "}
          <span className="bg-gradient-to-r from-[#8B5CF6] to-[#38BDF8] bg-clip-text text-transparent">
            Understand Everything.
          </span>
        </motion.h1>

        <motion.p
          {...item}
          className="mx-auto mt-5 max-w-2xl text-center text-base text-muted sm:text-lg"
        >
          Upload PDF, DOCX, or TXT files. Ask questions in plain English. Get
          grounded answers with page-level citations — no hallucinations, no
          guesswork.
        </motion.p>

        <motion.div
          {...item}
          className="mt-8 flex flex-col items-center justify-center gap-3 sm:flex-row"
        >
          <Link
            href="/dashboard"
            className="inline-flex items-center gap-2 rounded-lg bg-[#8B5CF6] px-5 py-2.5 text-sm font-medium text-white transition hover:bg-[#A78BFA]"
          >
            Explore Demo Workspace
            <ArrowRight className="h-4 w-4" />
          </Link>
          <a
            href="#how-it-works"
            className="inline-flex items-center gap-2 rounded-lg border border-border bg-elevated px-5 py-2.5 text-sm font-medium text-fg transition hover:border-[#A78BFA]"
          >
            See How It Works
          </a>
        </motion.div>

        {/* Product preview card */}
        <motion.div
          {...item}
          className="mx-auto mt-14 max-w-4xl overflow-hidden rounded-2xl border border-border bg-card shadow-2xl"
        >
          <div className="flex h-9 items-center gap-2 border-b border-border bg-sidebar px-4">
            <span className="h-2.5 w-2.5 rounded-full bg-error/60" />
            <span className="h-2.5 w-2.5 rounded-full bg-warning/60" />
            <span className="h-2.5 w-2.5 rounded-full bg-success/60" />
            <span className="ml-2 font-mono text-[10px] text-muted">
              documind.ai / chat
            </span>
          </div>
          <div className="grid gap-4 p-6 md:grid-cols-3">
            <div className="space-y-2 md:col-span-2">
              <div className="flex items-center gap-2 rounded-lg bg-elevated p-3">
                <FileText className="h-4 w-4 text-accent" />
                <span className="text-xs text-muted">
                  How does authentication work?
                </span>
              </div>
              <div className="space-y-2 rounded-lg border border-border bg-bg/50 p-3">
                <div className="flex items-center gap-1.5">
                  <Sparkles className="h-3 w-3 text-primary" />
                  <span className="font-mono text-[10px] uppercase tracking-wider text-muted">
                    Answer
                  </span>
                </div>
                <p className="text-xs leading-relaxed text-muted">
                  Requests are authenticated with signed session cookies. The
                  CSRF token must be echoed on state-changing writes
                  <span className="ml-1 inline-flex items-center gap-1 rounded border border-accent/30 bg-accent/10 px-1.5 py-0.5 font-mono text-[10px] text-accent">
                    <Quote className="h-2.5 w-2.5" />
                    technical_docs.txt p.1
                  </span>
                </p>
              </div>
            </div>
            <div className="space-y-2">
              <p className="font-mono text-[10px] uppercase tracking-wider text-muted">
                Sources
              </p>
              {[
                { n: "technical_docs.txt", p: "p.1", s: "0.87" },
                { n: "rag_docs.txt", p: "p.1", s: "0.71" },
              ].map((s) => (
                <div
                  key={s.n}
                  className="rounded border border-border bg-elevated p-2 text-[11px]"
                >
                  <p className="font-medium">{s.n}</p>
                  <p className="text-muted font-mono text-[10px]">
                    {s.p} · sim {s.s}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </motion.div>
      </motion.div>
    </section>
  );
}