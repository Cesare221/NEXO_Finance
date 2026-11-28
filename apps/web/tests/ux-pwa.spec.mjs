import { expect, test } from "@playwright/test";

const baseURL = process.env.UX_BASE_URL ?? "http://localhost:3010";

async function expectNoHorizontalOverflow(page) {
  const metrics = await page.evaluate(() => ({
    bodyScrollWidth: document.body.scrollWidth,
    clientWidth: document.documentElement.clientWidth,
    scrollWidth: document.documentElement.scrollWidth
  }));

  expect(metrics.scrollWidth, JSON.stringify(metrics)).toBeLessThanOrEqual(metrics.clientWidth + 1);
  expect(metrics.bodyScrollWidth, JSON.stringify(metrics)).toBeLessThanOrEqual(metrics.clientWidth + 1);
}

test.use({ baseURL });

test("PWA manifest exposes installable app metadata and icons", async ({ request }) => {
  const manifestResponse = await request.get("/manifest.webmanifest");
  expect(manifestResponse.ok()).toBeTruthy();

  const manifest = await manifestResponse.json();
  expect(manifest.name).toBe("Nexo - Controle financeiro");
  expect(manifest.short_name).toBe("Nexo");
  expect(manifest.start_url).toBe("/dashboard");
  expect(manifest.display).toBe("standalone");
  expect(manifest.theme_color).toBe("#101a19");
  expect(manifest.icons).toEqual(
    expect.arrayContaining([
      expect.objectContaining({ src: "/icons/nexo-192.png", sizes: "192x192", purpose: "any" }),
      expect.objectContaining({ src: "/icons/nexo-512.png", sizes: "512x512", purpose: "any" }),
      expect.objectContaining({ src: "/icons/nexo-maskable-512.png", sizes: "512x512", purpose: "maskable" })
    ])
  );

  for (const icon of ["/icons/nexo-192.png", "/icons/nexo-512.png", "/icons/nexo-maskable-512.png"]) {
    const response = await request.get(icon);
    expect(response.ok(), icon).toBeTruthy();
    expect(response.headers()["content-type"], icon).toContain("image/png");
  }
});

test("public UX is usable on desktop and mobile without horizontal overflow", async ({ browser }) => {
  const viewports = [
    { label: "desktop", width: 1366, height: 768 },
    { label: "mobile", width: 390, height: 844 }
  ];

  for (const viewport of viewports) {
    const context = await browser.newContext({ baseURL, viewport });
    const page = await context.newPage();

    await page.goto("/login", { waitUntil: "networkidle" });
    await expect(page.getByRole("heading", { name: /entrar no nexo/i })).toBeVisible();
    await expect(page.getByRole("button", { name: /entrar/i })).toBeVisible();
    await expectNoHorizontalOverflow(page);

    await page.goto("/cadastro", { waitUntil: "networkidle" });
    await expect(page.getByRole("heading", { name: /criar cadastro/i })).toBeVisible();
    await expectNoHorizontalOverflow(page);

    await page.goto("/offline", { waitUntil: "networkidle" });
    await expect(page.getByRole("heading", { name: /sem conex/i })).toBeVisible();
    await expectNoHorizontalOverflow(page);

    await page.goto("/dashboard", { waitUntil: "networkidle" });
    await expect(page).toHaveURL(/\/login/);
    await expectNoHorizontalOverflow(page);

    await context.close();
  }
});

test("service worker registers in production and serves the offline fallback", async ({ browser }) => {
  const context = await browser.newContext({
    baseURL,
    serviceWorkers: "allow",
    viewport: { width: 390, height: 844 }
  });
  const page = await context.newPage();

  await page.goto("/login", { waitUntil: "networkidle" });

  const scriptURL = await page.evaluate(async () => {
    if (!("serviceWorker" in navigator)) return null;
    const registration = await navigator.serviceWorker.ready;
    return registration.active?.scriptURL ?? null;
  });
  expect(scriptURL).toContain("/sw.js");

  await page.reload({ waitUntil: "networkidle" });
  await expect
    .poll(() => page.evaluate(() => Boolean(navigator.serviceWorker.controller)), {
      timeout: 10000
    })
    .toBeTruthy();

  await context.setOffline(true);
  await page.goto("/dashboard", { waitUntil: "domcontentloaded" });
  await expect(page.getByRole("heading", { name: /sem conex/i })).toBeVisible();
  await expectNoHorizontalOverflow(page);

  await context.close();
});
