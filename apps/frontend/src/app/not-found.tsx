import Link from "next/link";

export default function NotFound() {
  return (
    <main className="flex min-h-screen items-center justify-center p-8">
      <div className="surface-card max-w-md space-y-4 p-8 text-center">
        <p className="font-mono text-xs uppercase tracking-widest text-muted">
          404
        </p>
        <h1 className="text-2xl font-semibold">Page not found</h1>
        <p className="text-muted text-sm">
          The page you're looking for doesn't exist or has moved.
        </p>
        <Link
          href="/"
          className="inline-block rounded-md bg-[#8B5CF6] px-4 py-2 text-sm font-medium text-white hover:bg-[#A78BFA]"
        >
          Back to home
        </Link>
      </div>
    </main>
  );
}