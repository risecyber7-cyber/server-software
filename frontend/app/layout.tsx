import type { ReactNode } from "react";

import "./globals.css";
import { QueryProvider } from "@/components/query-provider";
import { NavBar } from "@/components/nav";

export const metadata = {
  title: "AegisScan",
  description: "AI-powered defensive web vulnerability scanner"
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <QueryProvider>
          <NavBar />
          <main className="mx-auto max-w-6xl px-4 py-6">{children}</main>
        </QueryProvider>
      </body>
    </html>
  );
}
