"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { SidebarLayout, Stack, Button, Avatar, Divider, Spinner } from "@/ui-kit";
import { useAuth } from "@/stores/auth";
import SidebarThemeToggle from "@/ui-kit/components/theme/SidebarThemeToggle";
import NotificationBell from "@/components/NotificationBell";
import ChatbotWidget from "@/components/ChatbotWidget";
import Link from "next/link";

function SidebarNav() {
  const user = useAuth((s) => s.user);
  const logout = useAuth((s) => s.logout);

  if (!user) return null;

  const isBuyer = user.role === "buyer";
  const prefix = `/dashboard/${user.role}`;

  const buyerLinks = [
    { href: prefix, label: "Dashboard", icon: "◈" },
    { href: `${prefix}/new-requirement`, label: "New Requirement", icon: "+" },
    { href: `${prefix}/proposals`, label: "Proposals", icon: "◇" },
    { href: `${prefix}/contracts`, label: "Contracts", icon: "◻" },
    { href: `${prefix}/policies`, label: "Policies", icon: "▤" },
  ];

  const sellerLinks = [
    { href: prefix, label: "Dashboard", icon: "◈" },
    { href: `${prefix}/new-service`, label: "New Service", icon: "+" },
    { href: `${prefix}/services`, label: "My Services", icon: "◇" },
    { href: `${prefix}/proposals`, label: "Proposals", icon: "◻" },
    { href: `${prefix}/contracts`, label: "Contracts", icon: "▣" },
    { href: `${prefix}/policies`, label: "Policies", icon: "▤" },
  ];

  const links = isBuyer ? buyerLinks : sellerLinks;

  return (
    <Stack gap="1" className="h-full p-4">
      {/* Brand */}
      <div className="px-2 py-3">
        <p className="heading-lg text-[var(--color-primary)]">B2B Negotiator</p>
        <p className="caption mt-0.5">{isBuyer ? "Buyer Portal" : "Seller Portal"}</p>
      </div>

      <Divider />

      {/* Nav links */}
      <nav className="flex flex-col gap-1 flex-1 mt-2">
        {links.map((link) => (
          <Link
            key={link.href}
            href={link.href}
            className="flex items-center gap-2 px-3 py-2 rounded-[var(--radius-sm)] body-sm text-[var(--color-text)] hover:bg-[var(--color-surface-muted)] transition-colors"
          >
            <span className="w-5 text-center text-[var(--color-primary)]">{link.icon}</span>
            {link.label}
          </Link>
        ))}
      </nav>

      <Divider />

      {/* Bottom section */}
      <Stack gap="2" className="mt-auto pt-2">
        <div className="flex items-center gap-2 px-2">
          <Avatar size="sm" initials={user.name.slice(0, 2).toUpperCase()} />
          <div className="flex-1 min-w-0">
            <p className="body-sm font-medium text-[var(--color-text)] truncate">{user.name}</p>
            <p className="caption truncate">{user.email}</p>
          </div>
          <SidebarThemeToggle />
        </div>

        <Button variant="ghost" size="sm" onClick={logout} className="w-full">
          Sign Out
        </Button>
      </Stack>
    </Stack>
  );
}

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const { user, loading, loadUser } = useAuth();
  const router = useRouter();

  useEffect(() => {
    loadUser();
  }, [loadUser]);

  useEffect(() => {
    if (!loading && !user) {
      router.push("/login");
    }
  }, [loading, user, router]);

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Spinner size="lg" />
      </div>
    );
  }

  if (!user) return null;

  return (
    <SidebarLayout sidebar={<SidebarNav />}>
      {/* Top bar with notifications */}
      <div className="flex items-center justify-end gap-2 px-6 pt-4 pb-0">
        <NotificationBell />
      </div>
      <div className="p-6 pt-2 max-w-7xl mx-auto">{children}</div>
      <ChatbotWidget />
    </SidebarLayout>
  );
}
