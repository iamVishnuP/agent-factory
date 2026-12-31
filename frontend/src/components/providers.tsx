"use client";

import * as React from "react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { MotionConfig } from "motion/react";
import { ToastProvider } from "@/components/ui/toast";

export type ThemeMode = "dark" | "light";

interface ThemeContextValue {
  theme: ThemeMode;
  setTheme: (theme: ThemeMode) => void;
  toggleTheme: () => void;
}

const ThemeContext = React.createContext<ThemeContextValue | null>(null);

export function useTheme(): ThemeContextValue {
  const ctx = React.useContext(ThemeContext);
  if (!ctx) {
    throw new Error("useTheme must be used within AppProviders");
  }
  return ctx;
}

function MswGate({ children }: { children: React.ReactNode }) {
  const useMsw = process.env.NEXT_PUBLIC_USE_MSW === "true";
  const [ready, setReady] = React.useState(!useMsw);

  React.useEffect(() => {
    if (!useMsw) {
      return;
    }
    let cancelled = false;
    async function startMsw() {
      const { worker } = await import("@/mocks/browser");
      await worker.start({ onUnhandledRequest: "bypass" });
      if (!cancelled) {
        setReady(true);
      }
    }
    void startMsw();
    return () => {
      cancelled = true;
    };
  }, [useMsw]);

  if (!ready) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-canvas text-sm text-secondary-foreground">
        Initializing mock telemetry layer…
      </div>
    );
  }

  return <>{children}</>;
}

export function AppProviders({ children }: { children: React.ReactNode }) {
  const [queryClient] = React.useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            staleTime: 10_000,
            retry: 1,
          },
        },
      })
  );

  const [theme, setThemeState] = React.useState<ThemeMode>("dark");

  React.useEffect(() => {
    const saved = window.localStorage.getItem("ai-factory-theme");
    if (saved === "light" || saved === "dark") {
      setThemeState(saved);
      document.documentElement.setAttribute("data-theme", saved);
    } else {
      document.documentElement.setAttribute("data-theme", "dark");
    }
  }, []);

  const setTheme = React.useCallback((next: ThemeMode) => {
    setThemeState(next);
    document.documentElement.setAttribute("data-theme", next);
    window.localStorage.setItem("ai-factory-theme", next);
  }, []);

  const toggleTheme = React.useCallback(() => {
    setTheme(theme === "dark" ? "light" : "dark");
  }, [theme, setTheme]);

  return (
    <MotionConfig reducedMotion="user">
      <ThemeContext.Provider value={{ theme, setTheme, toggleTheme }}>
        <QueryClientProvider client={queryClient}>
          <ToastProvider>
            <MswGate>{children}</MswGate>
          </ToastProvider>
        </QueryClientProvider>
      </ThemeContext.Provider>
    </MotionConfig>
  );
}
