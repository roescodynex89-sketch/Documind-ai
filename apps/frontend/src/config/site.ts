export const siteConfig = {
  name: "DocuMind AI",
  tagline: "Your Documents. One Intelligent Knowledge Space.",
  description:
    "Ask questions about your PDF, DOCX, and TXT documents. Grounded AI answers with page-level citations.",
  githubUrl: process.env.NEXT_PUBLIC_GITHUB_URL ?? "#",
  nav: [
    { label: "Overview", href: "/dashboard" },
    { label: "Documents", href: "/documents" },
    { label: "AI Chat", href: "/chat" },
    { label: "Sources", href: "/sources" },
    { label: "Settings", href: "/settings" },
  ],
  landingNav: [
    { label: "Features", href: "#features" },
    { label: "How It Works", href: "#how-it-works" },
    { label: "Demo", href: "#demo" },
  ],
} as const;