import { expect, test } from "@playwright/test";

test("command-centre shell renders, navigates to providers, and creates a project", async ({
  page,
}) => {
  await page.goto("/");

  await expect(page.getByRole("heading", { name: "AI Software Factory" })).toBeVisible();
  await expect(page.getByRole("navigation", { name: "Command Centre Navigation" })).toBeVisible();

  // Navigate to Provider Status screen
  await page.getByRole("link", { name: "Model Providers" }).click();
  await expect(page.getByRole("heading", { name: "Model Providers" })).toBeVisible();
  await expect(page.getByText("Capability Routing Chains")).toBeVisible();

  // Navigate to Projects screen and create a unique project
  await page.getByRole("link", { name: "Projects & Creation" }).click();
  await expect(page.getByRole("heading", { name: "Projects" })).toBeVisible();

  const uniqueName = `Smoke Project ${Date.now()}`;
  await page.getByRole("button", { name: /new project/i }).click();
  await page.getByLabel(/project name/i).fill(uniqueName);
  await page.getByLabel(/description/i).fill("Created by Phase 1 Playwright smoke test");
  await page.getByRole("button", { name: /create project/i }).click();

 await expect(
  page.getByText(uniqueName, { exact: true })
).toBeVisible();
});
