import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { ProjectsView } from "../projects-view";
import { ToastProvider } from "@/components/ui/toast";

function renderWithProviders(ui: React.ReactElement) {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: { retry: false },
    },
  });
  return render(
    <QueryClientProvider client={queryClient}>
      <ToastProvider>{ui}</ToastProvider>
    </QueryClientProvider>
  );
}

describe("ProjectsView", () => {
  it("loads and renders projects from MSW", async () => {
    renderWithProviders(<ProjectsView />);
    expect(await screen.findByText("Order Service")).toBeInTheDocument();
    expect(screen.getByText("order-service")).toBeInTheDocument();
  });

  it("rejects path-traversal project names before submission", async () => {
    const user = userEvent.setup();
    renderWithProviders(<ProjectsView />);
    await screen.findByText("Order Service");

    await user.click(screen.getByRole("button", { name: /new project/i }));
    await user.type(screen.getByLabelText(/project name/i), "../escape");
    await user.click(screen.getByRole("button", { name: /create project/i }));

    expect(await screen.findByRole("alert")).toHaveTextContent(/path traversal/i);
  });

  it("creates a new project via dialog and displays it in the table", async () => {
    const user = userEvent.setup();
    renderWithProviders(<ProjectsView />);
    await screen.findByText("Order Service");

    await user.click(screen.getByRole("button", { name: /new project/i }));
    await user.type(screen.getByLabelText(/project name/i), "Analytics API");
    await user.type(screen.getByLabelText(/description/i), "Telemetry ingestion service");
    await user.click(screen.getByRole("button", { name: /create project/i }));

    expect(await screen.findByText("Analytics API")).toBeInTheDocument();
    await waitFor(() => {
      expect(screen.getByText("analytics-api")).toBeInTheDocument();
    });
  });
});
