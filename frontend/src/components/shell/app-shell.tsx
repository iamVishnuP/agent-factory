"use client";

import * as React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Menu, Moon, PanelLeftClose, PanelLeftOpen, Sun, Terminal, X } from "lucide-react";
import { COMMAND_CENTRE_SCREENS } from "./nav-items";
import { useTheme } from "@/components/providers";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { useHealth } from "@/lib/api/hooks";
import { cn } from "@/lib/utils";

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { theme, toggleTheme } = useTheme();
  const { data: health, isError: healthError } = useHealth();
  const [collapsed, setCollapsed] = React.useState(false);
  const [mobileOpen, setMobileOpen] = React.useState(false);

  const apiBadge = healthError ? (
    <Badge variant="failed">API Offline</Badge>
  ) : health ? (
    <Badge variant="passed">API Online</Badge>
  ) : (
    <Badge variant="muted">Connecting…</Badge>
  );

  const navContent = (
    <nav aria-label="Command Centre Navigation" className="flex-1 space-y-1 overflow-y-auto px-2 py-3">
      {COMMAND_CENTRE_SCREENS.map((item) => {
        const Icon = item.icon;
        const active =
          item.href === "/" ? pathname === "/" : pathname === item.href || pathname.startsWith(`${item.href}/`);
        return (
          <Link
            key={item.href}
            href={item.href}
            onClick={() => setMobileOpen(false)}
            className={cn(
              "group flex items-center justify-between gap-2 rounded-md px-2.5 py-2 text-sm transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent",
              active
                ? "bg-accent/15 font-medium text-accent"
                : "text-secondary-foreground hover:bg-elevated hover:text-foreground"
            )}
            title={collapsed ? item.label : undefined}
          >
            <span className="flex min-w-0 items-center gap-2.5">
              <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
              {!collapsed ? <span className="truncate">{item.label}</span> : null}
            </span>
            {!collapsed && !item.implemented ? (
              <span className="rounded border border-border-subtle px-1.5 py-0.5 font-mono text-[10px] text-muted-foreground">
                {item.phase}
              </span>
            ) : null}
          </Link>
        );
      })}
    </nav>
  );

  return (
    <div className="flex min-h-screen bg-canvas text-foreground">
      {/* Desktop Sidebar */}
      <aside
        className={cn(
          "hidden border-r border-border-subtle bg-surface transition-[width] duration-200 md:flex md:flex-col",
          collapsed ? "w-16" : "w-64"
        )}
      >
        <div className="flex h-14 items-center justify-between border-b border-border-subtle px-3">
          <Link href="/" className="flex items-center gap-2 font-semibold tracking-tight">
            <span className="flex h-7 w-7 items-center justify-center rounded-md bg-accent/20 text-accent">
              <Terminal className="h-4 w-4" aria-hidden="true" />
            </span>
            {!collapsed ? <span className="text-sm">AI Software Factory</span> : null}
          </Link>
          <Button
            type="button"
            variant="ghost"
            size="icon"
            onClick={() => setCollapsed((c) => !c)}
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            {collapsed ? (
              <PanelLeftOpen className="h-4 w-4" />
            ) : (
              <PanelLeftClose className="h-4 w-4" />
            )}
          </Button>
        </div>
        {navContent}
        <div className="border-t border-border-subtle p-3 text-xs text-muted-foreground">
          {!collapsed ? (
            <div className="flex items-center justify-between">
              <span className="font-mono">Phase 1 · v0.1.0</span>
              <span className="font-mono">$0 Budget</span>
            </div>
          ) : (
            <span className="block text-center font-mono">P1</span>
          )}
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen ? (
        <div className="fixed inset-0 z-40 flex md:hidden">
          <div
            className="fixed inset-0 bg-black/60"
            onClick={() => setMobileOpen(false)}
            aria-hidden="true"
          />
          <aside className="relative z-50 flex w-72 flex-col border-r border-border-subtle bg-surface">
            <div className="flex h-14 items-center justify-between border-b border-border-subtle px-4">
              <span className="text-sm font-semibold">AI Software Factory</span>
              <Button
                type="button"
                variant="ghost"
                size="icon"
                onClick={() => setMobileOpen(false)}
                aria-label="Close navigation menu"
              >
                <X className="h-4 w-4" />
              </Button>
            </div>
            {navContent}
          </aside>
        </div>
      ) : null}

      {/* Main Column */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="sticky top-0 z-30 flex h-14 items-center justify-between border-b border-border-subtle bg-surface/90 px-4 backdrop-blur-xs">
          <div className="flex items-center gap-3">
            <Button
              type="button"
              variant="ghost"
              size="icon"
              className="md:hidden"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation menu"
            >
              <Menu className="h-4 w-4" />
            </Button>
            <span className="text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Command Centre
            </span>
          </div>
          <div className="flex items-center gap-3">
            {process.env.NEXT_PUBLIC_USE_MSW === "true" ? (
              <Badge variant="hitl">MSW Mock Mode</Badge>
            ) : null}
            {apiBadge}
            <Button
              type="button"
              variant="outline"
              size="sm"
              onClick={toggleTheme}
              aria-label={`Switch to ${theme === "dark" ? "light" : "dark"} theme`}
            >
              {theme === "dark" ? (
                <>
                  <Sun className="h-3.5 w-3.5" aria-hidden="true" />
                  <span className="hidden sm:inline">Light</span>
                </>
              ) : (
                <>
                  <Moon className="h-3.5 w-3.5" aria-hidden="true" />
                  <span className="hidden sm:inline">Dark</span>
                </>
              )}
            </Button>
          </div>
        </header>

        <main className="flex-1 p-4 md:p-6">{children}</main>
      </div>
    </div>
  );
}
