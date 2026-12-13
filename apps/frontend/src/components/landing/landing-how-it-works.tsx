"use client";

import { motion } from "framer-motion";
import { Upload, Cpu, MessageSquare, Quote } from "lucide-react";
import { useReducedMotion } from "@/lib/hooks/use-reduced-motion";

const STEPS = [
  {
    icon: Upload,
    title: "Upload documents",
    body: "Drag in PDF, DOCX, or TXT files. We validate, parse, and chunk them automatically.",
  },
  {
    icon: Cpu,
    title: "AI processes content",
    body: "Each chunk is embedded with Gemini and stored in pgvector for semantic search.",
  },
  {
    icon: MessageSquare,
    title: "Ask questions",
    body: "Type a question. Our RAG pipeline retrieves the most relevant passages.",
  },
  {
    icon: Quote,
    title: "Get cited answers",
    body: "Answers cite the exact document, page, and chunk — verifiable, not invented.",
  },
];

export function LandingHowItWorks() {
  const reduced = useReducedMotion();
  return (
    <section
      id="how-it-works"
      className="border-b border-border/60 px-4 py-20 sm:px-6"
    >
      <div className="mx-auto max-w-6xl">
        <div className="mb-12 max-w-2xl">
          <p className="mb-2 font-mono text-[11px] uppercase tracking-widest text-accent">
            How it works
          </p>
          <h2 className="text-3xl font-semibold tracking-tight sm:text-4xl">
            From document to answer in four steps
          </h2>
        </div>

        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          {STEPS.map((step, i) => {
            const Icon = step.icon;
            return (
              <motion.div
                key={step.title}
                initial={reduced ? false : { opacity: 0, y: 20 }}
                whileInView={reduced ? undefined : { opacity: 1, y: 0 }}
                viewport={{ once: true, margin: "-60px" }}
                transition={{ duration: 0.4, delay: i * 0.06 }}
                className="surface-card relative p-5"
              >
                <span className="absolute right-4 top-3 font-mono text-[10px] text-muted">
                  0{i + 1}
                </span>
                <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                  <Icon className="h-5 w-5 text-primary" />
                </div>
                <h3 className="text-sm font-semibold">{step.title}</h3>
                <p className="mt-1.5 text-xs leading-relaxed text-muted">
                  {step.body}
                </p>
              </motion.div>
            );
          })}
        </div>
      </div>
    </section>
  );
}