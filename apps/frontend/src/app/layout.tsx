import type { Metadata } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import { Providers } from "@/providers";
// import { Toaster } from "@/components/ui/sonner";
import "./globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const jetbrains = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-jetbrains",
  display: "swap",
});

export const metadata: Metadata = {
  title: {
    default: "DocuMind AI — Your Documents. One Intelligent Knowledge Space.",
    template: "%s · DocuMind AI",
  },
  description:
    "Ask questions about your PDF, DOCX, and TXT documents. Get grounded AI answers with page-level citations.",
  metadataBase: new URL(
    process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000",
  ),
  openGraph: {
    title: "DocuMind AI",
    description:
      "Chat with your documents. Grounded, cited, and instant.",
    type: "website",
  },
  icons: { icon: "/favicon.ico" },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={`${inter.variable} ${jetbrains.variable}`}>
      <body className="min-h-screen bg-bg text-fg antialiased">
        <Providers>
          {children}
          {/* <Toaster
            theme="dark"
            position="bottom-right"
            toastOptions={{
              style: {
                background: "#151A27",
                color: "#F8FAFC",
                border: "1px solid #283044",
              },
            }}
          /> */}
        </Providers>
      </body>
    </html>
  );
}