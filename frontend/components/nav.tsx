"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";

const links = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/login", label: "Login" },
  { href: "/register", label: "Register" }
];

export function NavBar() {
  const path = usePathname();
  const router = useRouter();

  return (
    <header className="border-b border-slate-800 bg-slate-950/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <Link href="/dashboard" className="text-lg font-semibold text-brand-300">
          AegisScan
        </Link>
        <nav className="flex items-center gap-3">
          {links.map((link) => (
            <Link
              key={link.href}
              href={link.href}
              className={`text-sm ${path === link.href ? "text-brand-300" : "text-slate-300 hover:text-white"}`}
            >
              {link.label}
            </Link>
          ))}
          <button
            className="btn-muted"
            onClick={() => {
              localStorage.removeItem("access_token");
              localStorage.removeItem("refresh_token");
              router.push("/login");
            }}
          >
            Logout
          </button>
        </nav>
      </div>
    </header>
  );
}
