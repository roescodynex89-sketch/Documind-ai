export default function HomePage() {
  const swatches: Array<[string, string, string]> = [
    ["Background", "#090B12", "bg-bg"],
    ["Sidebar", "#10131D", "bg-sidebar"],
    ["Card", "#151A27", "bg-card"],
    ["Elevated", "#1B2232", "bg-elevated"],
    ["Primary", "#8B5CF6", "bg-[#8B5CF6]"],
    ["Primary Hover", "#A78BFA", "bg-[#A78BFA]"],
    ["Accent Cyan", "#38BDF8", "bg-[#38BDF8]"],
    ["Success", "#22C55E", "bg-[#22C55E]"],
    ["Warning", "#F59E0B", "bg-[#F59E0B]"],
    ["Error", "#F43F5E", "bg-[#F43F5E]"],
    ["Border", "#283044", "bg-[#283044]"],
    ["Text Primary", "#F8FAFC", "bg-[#F8FAFC]"],
    ["Text Secondary", "#94A3B8", "bg-[#94A3B8]"],
  ];

  return (
    <main className="min-h-screen p-8 md:p-16">
      <div className="mx-auto max-w-5xl space-y-10">
        <header className="space-y-2">
          <p className="font-mono text-xs uppercase tracking-widest text-muted">
            Phase 1 · Design Tokens
          </p>
          <h1 className="text-3xl font-semibold tracking-tight">
            DocuMind AI — Palette
          </h1>
          <p className="text-muted max-w-xl">
            Every token from the design system rendered on its real surface.
            If you see the palette below, Tailwind and the CSS variables are
            wired correctly.
          </p>
        </header>

        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-4">
          {swatches.map(([name, hex, className]) => (
            <div
              key={name}
              className="surface-card overflow-hidden"
            >
              <div className={`h-20 w-full ${className}`} />
              <div className="space-y-0.5 p-3">
                <p className="text-sm font-medium">{name}</p>
                <p className="font-mono text-xs text-muted">{hex}</p>
              </div>
            </div>
          ))}
        </div>

        <section className="surface-card space-y-3 p-6">
          <h2 className="text-lg font-semibold">Buttons</h2>
          <div className="flex flex-wrap gap-3">
            <button className="rounded-md bg-[#8B5CF6] px-4 py-2 text-sm font-medium text-white transition hover:bg-[#A78BFA]">
              Primary
            </button>
            <button className="rounded-md border border-[#283044] bg-[#1B2232] px-4 py-2 text-sm font-medium text-[#F8FAFC] hover:border-[#A78BFA]">
              Secondary
            </button>
            <button className="rounded-md bg-[#38BDF8] px-4 py-2 text-sm font-medium text-[#090B12] hover:opacity-90">
              Accent
            </button>
            <button className="rounded-md bg-[#F43F5E] px-4 py-2 text-sm font-medium text-white">
              Destructive
            </button>
          </div>
        </section>

        <section className="surface-card space-y-2 p-6">
          <h2 className="text-lg font-semibold">Typography</h2>
          <p className="text-2xl font-semibold">
            Inter — headings and body
          </p>
          <p className="text-muted">
            Secondary text renders with the muted token (#94A3B8).
          </p>
          <p className="font-mono text-sm">
            JetBrains Mono — technical metadata &amp; code
          </p>
        </section>
      </div>
    </main>
  );
}