import { StatusPill } from "@/components/shared/status-pill";

const STACK = [
  { name: "Next.js", role: "Frontend" },
  { name: "FastAPI", role: "Backend" },
  { name: "LangChain", role: "RAG framework" },
  { name: "LangGraph", role: "Workflow engine" },
  { name: "Gemini Embedding", role: "Embeddings" },
  { name: "Neon + pgvector", role: "Vector DB" },
];

export function LandingTechStack() {
  return (
    <section className="border-b border-border/60 px-4 py-16 sm:px-6">
      <div className="mx-auto max-w-6xl">
        <div className="mb-8 flex flex-wrap items-end justify-between gap-3">
          <div>
            <p className="mb-2 font-mono text-[11px] uppercase tracking-widest text-accent">
              Technology stack
            </p>
            <h2 className="text-2xl font-semibold tracking-tight sm:text-3xl">
              Production-grade building blocks
            </h2>
          </div>
          <StatusPill tone="muted">Open source &amp; managed</StatusPill>
        </div>

        <div className="grid grid-cols-2 gap-3 md:grid-cols-3 lg:grid-cols-6">
          {STACK.map((s) => (
            <div
              key={s.name}
              className="surface-elevated flex flex-col justify-between p-4"
            >
              <p className="text-sm font-medium">{s.name}</p>
              <p className="mt-1 font-mono text-[10px] uppercase tracking-wider text-muted">
                {s.role}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}