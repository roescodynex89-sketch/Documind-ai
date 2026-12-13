import {
  LayoutDashboard,
  FileText,
  MessageSquare,
  Layers,
  Settings,
  type LucideIcon,
} from "lucide-react";

export interface NavItem {
  label: string;
  href: string;
  icon: LucideIcon;
  description: string;
}

export const WORKSPACE_NAV: NavItem[] = [
  {
    label: "Overview",
    href: "/dashboard",
    icon: LayoutDashboard,
    description: "Workspace summary",
  },
  {
    label: "Documents",
    href: "/documents",
    icon: FileText,
    description: "Upload and manage",
  },
  {
    label: "AI Chat",
    href: "/chat",
    icon: MessageSquare,
    description: "Ask questions",
  },
  {
    label: "Sources",
    href: "/sources",
    icon: Layers,
    description: "Inspect citations",
  },
  {
    label: "Settings",
    href: "/settings",
    icon: Settings,
    description: "Configuration",
  },
];

export function pageTitleFor(pathname: string): string {
  if (pathname === "/") return "Home";
  const item = WORKSPACE_NAV.find(
    (n) => pathname === n.href || pathname.startsWith(n.href + "/"),
  );
  return item?.label ?? "Workspace";
}