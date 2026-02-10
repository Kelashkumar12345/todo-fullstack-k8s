import type { Metadata } from "next";
// import { Inter } from "next/font/google";
import "./globals.css";
import { ThemeProvider } from "@/components/providers/theme-provider";
import { Toaster } from "@/components/ui/sonner";
import ChatIcon from "@/components/ChatIcon";

// Temporarily using system fonts due to network restrictions
// const inter = Inter({
//   subsets: ["latin"],
//   variable: "--font-inter",
//   fallback: ["system-ui", "arial"],
//   display: "swap",
// });

export const metadata: Metadata = {
  title: "Todo App - Modern Task Management",
  description: "A modern, premium todo application with secure authentication and real-time updates.",
  keywords: ["todo", "task management", "productivity", "tasks", "organize"],
  authors: [{ name: "Todo App Team" }],
  icons: {
    icon: [
      { url: "/icon.svg", type: "image/svg+xml" },
      { url: "/favicon.ico", sizes: "32x32" },
    ],
    apple: [
      { url: "/apple-touch-icon.png", sizes: "180x180", type: "image/png" },
    ],
  },
  manifest: "/manifest.json",
};

export const viewport = {
  width: "device-width",
  initialScale: 1,
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#ffffff" },
    { media: "(prefers-color-scheme: dark)", color: "#0a0a0a" },
  ],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="font-sans antialiased transition-colors duration-300">
        <ThemeProvider
          attribute="class"
          defaultTheme="system"
          enableSystem
          disableTransitionOnChange={false}
        >
          {children}
          <ChatIcon />
          <Toaster
            position="top-right"
            toastOptions={{
              classNames: {
                toast: "backdrop-blur-xl bg-card/95 border-border/50 shadow-xl",
                title: "text-foreground",
                description: "text-muted-foreground",
              },
            }}
          />
        </ThemeProvider>
      </body>
    </html>
  );
}
