"use client";

import { motion } from "framer-motion";
import {
  FileSearch,
  BrainCircuit,
  Quote,
  FileStack,
  ShieldCheck,
  Zap,
} from "lucide-react";
import { useReducedMotion } from "@/lib/hooks/use-reduced-motion";

const FEATURES = [
  {
    icon: Zap,
    title: "Smart document processing",
    body: "PyMuPDF, python-docx, and charset-normalizer handle PDF, DOCX, and TXT cleanly.",
  },
  {
    icon: FileSearch,
    title: "Semantic search",
    body: "Gemini embeddings + pgvector cosine similarity find passages by meaning, not keywords.",
  },
  {
    icon: BrainCircuit,
    title: "Context-aware AI",
    body: "LangGraph routes each question through validation, retrieval, and grounded generation.",
  },
  {
    icon: Quote,
    title: "Source citations",
    body: "Every answer cites document name and page. Click a citation to inspect the source.",
  },
  {
    icon: FileStack,
    title: "Multi-format support",
    body: "PDFs with page fidelity, DOCX with section context, TXT with safe encoding fallback.",
  },
  {
    icon: ShieldCheck,
    title: "Grounded answers",
    body: "If the documents don't contain the answer, we say so instead of inventing one.",
  },
];

export function LandingFeatures() {
  const reduced = useReducedMotion();
  return (
    <section id="features" className="border-b border-border/60 px-4 py-20 sm:px-6">
      <div className="mx-auto max-w-6xl">
        <div className="mb-12 max-w-2xl">
          <p className="mb-2 font-mono text-[11px] uppercase tracking-widest text-accent">
            Features
          </p>
          <h2 className="text-3xl font-semibold tracking-tight sm:text-4xl">
            Built for grounded, cited answers
          </h2>
        </div>

        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((f, i) => {
            const Icon = f.icon;
            return (
              <motion.div
                key={f.title}
                initial={reduced ? false : { opacity: 0, y: 20 }}
                whileInView={reduced ? undefined : { opacity: 1, y: 0 }}
                viewport={{ once: true, margin: "-60px" }}
                transition={{ duration: 0.4, delay: i * 0.04 }}
                className="surface-card p-5"
              >
                <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-lg bg-accent/10">
                  <Icon className="h-4 w-4 text-accent" />
                </div>
                <h3 className="text-sm font-semibold">{f.title}</h3>
                <p className="mt-1.5 text-xs leading-relaxed text-muted">
                  {f.body}
                </p>
              </motion.div>
            );
          })}
        </div>
      </div>
    </section>
  );
}