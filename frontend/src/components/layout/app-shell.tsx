"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";

import { CompanySwitcher } from "@/components/layout/company-switcher";
import { Button } from "@/components/ui/button";
import { useToast } from "@/hooks/use-toast";
import { useAuth } from "@/lib/auth-context";

const links = [
  ["/dashboard", "Dashboard"],
  ["/projects", "Obras"],
  ["/vendors", "Proveedores"],
  ["/categories", "Categorías"],
  ["/invoices", "Facturas"],
  ["/labor/employees", "Empleados"],
  ["/labor/timesheets", "Partes"],
  ["/members", "Miembros"],
  ["/exports", "Exportes"]
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuth();
  const { toast } = useToast();

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="border-b bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-3 px-4 py-3 md:flex-row md:items-center md:justify-between">
          <div className="flex items-center gap-4">
            <Link href="/dashboard" className="text-xl font-bold">
              ObraGastos
            </Link>
            <CompanySwitcher />
          </div>
          <div className="flex items-center gap-2">
            <span className="text-sm text-slate-600">{user?.email}</span>
            <Button
              variant="outline"
              onClick={async () => {
                await logout();
                toast({ title: "Sesión cerrada" });
                router.push("/login");
              }}
            >
              Salir
            </Button>
          </div>
        </div>
        <nav className="mx-auto flex max-w-7xl flex-wrap gap-2 px-4 pb-3">
          {links.map(([href, label]) => (
            <Link
              key={href}
              href={href}
              className={`rounded px-3 py-1 text-sm ${pathname.startsWith(href) ? "bg-slate-900 text-white" : "bg-slate-100"}`}
            >
              {label}
            </Link>
          ))}
        </nav>
      </header>
      <main className="mx-auto max-w-7xl px-4 py-6">{children}</main>
    </div>
  );
}
