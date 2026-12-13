import { StatusPill } from "./status-pill";

export function PlaceholderPage({
  title,
  description,
  phase,
  children,
}: {
  title: string;
  description: string;
  phase: string;
  children?: React.ReactNode;
}) {
  return (
    <div className="space-y-6">
      <div className="space-y-2">
        <StatusPill tone="accent">{phase}</StatusPill>
        <h1 className="text-2xl font-semibold tracking-tight">{title}</h1>
        <p className="text-muted max-w-2xl text-sm">{description}</p>
      </div>
      {children}
    </div>
  );
}