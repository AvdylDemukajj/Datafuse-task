import { expect, test } from "@playwright/test";

test.beforeEach(() => {
  test.skip(!process.env.RUN_E2E, "Set RUN_E2E=1 and run the full docker compose stack (api + worker + web).");
});

test("user submits a job and sees final result", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("numbers-input").fill("1,2,3");
  await page.getByTestId("submit-job").click();
  await expect(page.getByTestId("job-status-badge")).toContainText("succeeded");
});

test("last job persists after page refresh", async ({ page }) => {
  await page.goto("/");
  await page.getByTestId("numbers-input").fill("2,4,6,8");
  await page.getByTestId("submit-job").click();
  await expect(page.getByTestId("job-status-badge")).toContainText(/queued|running|succeeded/);

  await page.reload();
  await expect(page.getByTestId("job-status")).toBeVisible();
  await expect(page.getByText("Job ID")).toBeVisible();
  await expect(page.getByTestId("job-status-badge")).toContainText(/queued|running|succeeded/);
});
