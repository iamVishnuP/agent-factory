import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ProvidersView } from "../providers-view";

function renderWithProviders(ui: React.ReactElement) {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
    },
  });
  return render(<QueryClientProvider client={queryClient}>{ui}</QueryClientProvider>);
}

describe("ProvidersView", () => {
  it("renders provider statuses, cooldown badge, and routing table", async () => {
    renderWithProviders(<ProvidersView />);

    expect(await screen.findByText("gemini")).toBeInTheDocument();
    expect(screen.getByText("groq")).toBeInTheDocument();
    expect(screen.getByText("openrouter")).toBeInTheDocument();
    expect(screen.getByText("ollama")).toBeInTheDocument();
    expect(screen.getByText(/cooldown 32s/i)).toBeInTheDocument();
    expect(screen.getByText("Capability Routing Chains")).toBeInTheDocument();
  });
});
