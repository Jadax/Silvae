import { expect, test } from "@playwright/test";

test("adds a plant, marks it still moist, and keeps it after an offline reload", async ({ page, context }) => {
  await page.goto("/");

  await expect(page).toHaveURL(/\/onboard$/);
  await expect(page.getByRole("heading", { name: "Where do your plants live?" })).toBeVisible();
  await page.getByRole("button", { name: /Continue/ }).click();
  await expect(page.getByRole("heading", { name: "Do pets live here?" })).toBeVisible();
  await page.getByRole("button", { name: /Continue/ }).click();
  await expect(page.getByRole("heading", { name: "Ready to grow?" })).toBeVisible();
  await page.getByRole("button", { name: /Add my first plant/ }).click();

  await expect(page).toHaveURL(/\/add$/);
  await page.getByLabel("What do you call it?").fill("Momo");
  await page.getByRole("button", { name: /Continue/ }).click();

  await expect(page.getByRole("heading", { name: "What kind of plant is Momo?" })).toBeVisible();
  await page.getByLabel("Search the plant library").fill("Golden pothos");
  await page.getByRole("option", { name: /Golden pothos/ }).first().click();
  await page.getByRole("button", { name: /Continue/ }).click();

  await expect(page.getByRole("heading", { name: "Where will Momo live?" })).toBeVisible();
  await page.getByRole("button", { name: /Continue/ }).click();

  await expect(page.getByRole("heading", { name: "When was Momo last watered?" })).toBeVisible();
  await page
    .getByRole("radiogroup", { name: "When it was last watered" })
    .getByRole("radio", { name: "A month or more", exact: true })
    .click();
  await page.getByRole("button", { name: /Create care plan/ }).click();

  await expect(page).toHaveURL(/\/plants\//);
  await expect(page.getByRole("heading", { name: "Momo", level: 1 })).toBeVisible();

  await page.getByRole("link", { name: "My garden" }).first().click();
  await expect(page).toHaveURL(/\/$/);

  const todayCard = page.locator(".today-card", { hasText: "Momo" });
  await expect(todayCard).toBeVisible();
  await todayCard.getByRole("button", { name: "Still moist" }).click();
  const checkDialog = page.getByRole("dialog", { name: "Still moist" });
  await expect(checkDialog).toBeVisible();
  await checkDialog.getByRole("button", { name: "In 3 days" }).click();
  await checkDialog.getByRole("button", { name: "Set check reminder" }).click();
  await expect(checkDialog).toBeHidden();

  const plantCard = page.locator(".plant-card", { hasText: "Momo" });
  await expect(plantCard).toContainText("Checked today, still damp");
  await expect(plantCard).toContainText("Check soil in 3 days");

  await page.evaluate(async () => {
    if (!("serviceWorker" in navigator)) throw new Error("Service workers are not available");
    const registration = await navigator.serviceWorker.ready;
    if (!registration.active) throw new Error("Service worker has not activated");
  });

  await context.setOffline(true);
  await page.reload();

  await expect(page.getByRole("heading", { name: "Good to see you!" })).toBeVisible();
  await expect(plantCard).toBeVisible();
  await expect(plantCard).toContainText("Checked today, still damp");
});

test("adds a custom plant with watering reminders off and tracks feeding only", async ({ page }) => {
  await page.goto("/");
  await expect(page).toHaveURL(/\/onboard$/);
  await page.getByRole("button", { name: /Continue/ }).click();
  await page.getByRole("button", { name: /Continue/ }).click();
  await page.getByRole("button", { name: /Add my first plant/ }).click();

  await page.getByLabel("What do you call it?").fill("Mystery fern");
  await page.getByRole("button", { name: /Continue/ }).click();
  await page.getByLabel("Search the plant library").fill("Variegated mystery fern");
  await page.getByRole("button", { name: /Use "Variegated mystery fern" as a custom plant/ }).click();
  await page.getByRole("button", { name: /Continue/ }).click();

  await page.getByLabel("Skip watering reminders (I water it automatically)").check();
  await page.getByRole("button", { name: /Continue/ }).click();

  await expect(page.getByRole("heading", { name: /When was Mystery fern last watered/ })).toHaveCount(0);
  await page.getByRole("radiogroup", { name: "When it was last fed" }).getByRole("radio", { name: "Never / not sure", exact: true }).click();
  await page.getByRole("button", { name: /Create care plan/ }).click();

  await expect(page.getByRole("heading", { name: "Mystery fern", level: 1 })).toBeVisible();
  await expect(page.getByText("Feeding only").first()).toBeVisible();
  await expect(page.getByRole("button", { name: /^💧 Water/ })).toHaveCount(0);
  await expect(page.getByRole("button", { name: /fertilize/i })).toBeVisible();

  await page.getByRole("link", { name: "My garden" }).first().click();
  await expect(page.locator(".plant-card", { hasText: "Mystery fern" })).toContainText("Feeding only");
});
