# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: tests\ux-pwa.spec.mjs >> service worker registers in production and serves the offline fallback
- Location: tests\ux-pwa.spec.mjs:74:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByRole('heading', { name: /sem conex/i })
Expected: visible
Timeout: 5000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" with timeout 5000ms
  - waiting for getByRole('heading', { name: /sem conex/i })

```

```yaml
- heading "Algo deu errado" [level=1]
- paragraph: Ocorreu um erro inesperado. Nossa equipe foi notificada e está investigando.
- button "Tentar novamente"
```

# Test source

```ts
  1   | import { expect, test } from "@playwright/test";
  2   | 
  3   | const baseURL = process.env.UX_BASE_URL ?? "http://localhost:3010";
  4   | 
  5   | async function expectNoHorizontalOverflow(page) {
  6   |   const metrics = await page.evaluate(() => ({
  7   |     bodyScrollWidth: document.body.scrollWidth,
  8   |     clientWidth: document.documentElement.clientWidth,
  9   |     scrollWidth: document.documentElement.scrollWidth
  10  |   }));
  11  | 
  12  |   expect(metrics.scrollWidth, JSON.stringify(metrics)).toBeLessThanOrEqual(metrics.clientWidth + 1);
  13  |   expect(metrics.bodyScrollWidth, JSON.stringify(metrics)).toBeLessThanOrEqual(metrics.clientWidth + 1);
  14  | }
  15  | 
  16  | test.use({ baseURL });
  17  | 
  18  | test("PWA manifest exposes installable app metadata and icons", async ({ request }) => {
  19  |   const manifestResponse = await request.get("/manifest.webmanifest");
  20  |   expect(manifestResponse.ok()).toBeTruthy();
  21  | 
  22  |   const manifest = await manifestResponse.json();
  23  |   expect(manifest.name).toBe("Nexo - Controle financeiro");
  24  |   expect(manifest.short_name).toBe("Nexo");
  25  |   expect(manifest.start_url).toBe("/dashboard");
  26  |   expect(manifest.display).toBe("standalone");
  27  |   expect(manifest.theme_color).toBe("#101a19");
  28  |   expect(manifest.icons).toEqual(
  29  |     expect.arrayContaining([
  30  |       expect.objectContaining({ src: "/icons/nexo-192.png", sizes: "192x192", purpose: "any" }),
  31  |       expect.objectContaining({ src: "/icons/nexo-512.png", sizes: "512x512", purpose: "any" }),
  32  |       expect.objectContaining({ src: "/icons/nexo-maskable-512.png", sizes: "512x512", purpose: "maskable" })
  33  |     ])
  34  |   );
  35  | 
  36  |   for (const icon of ["/icons/nexo-192.png", "/icons/nexo-512.png", "/icons/nexo-maskable-512.png"]) {
  37  |     const response = await request.get(icon);
  38  |     expect(response.ok(), icon).toBeTruthy();
  39  |     expect(response.headers()["content-type"], icon).toContain("image/png");
  40  |   }
  41  | });
  42  | 
  43  | test("public UX is usable on desktop and mobile without horizontal overflow", async ({ browser }) => {
  44  |   const viewports = [
  45  |     { label: "desktop", width: 1366, height: 768 },
  46  |     { label: "mobile", width: 390, height: 844 }
  47  |   ];
  48  | 
  49  |   for (const viewport of viewports) {
  50  |     const context = await browser.newContext({ baseURL, viewport });
  51  |     const page = await context.newPage();
  52  | 
  53  |     await page.goto("/login", { waitUntil: "networkidle" });
  54  |     await expect(page.getByRole("heading", { name: /entrar no nexo/i })).toBeVisible();
  55  |     await expect(page.getByRole("button", { name: /entrar/i })).toBeVisible();
  56  |     await expectNoHorizontalOverflow(page);
  57  | 
  58  |     await page.goto("/cadastro", { waitUntil: "networkidle" });
  59  |     await expect(page.getByRole("heading", { name: /criar cadastro/i })).toBeVisible();
  60  |     await expectNoHorizontalOverflow(page);
  61  | 
  62  |     await page.goto("/offline", { waitUntil: "networkidle" });
  63  |     await expect(page.getByRole("heading", { name: /sem conex/i })).toBeVisible();
  64  |     await expectNoHorizontalOverflow(page);
  65  | 
  66  |     await page.goto("/dashboard", { waitUntil: "networkidle" });
  67  |     await expect(page).toHaveURL(/\/login/);
  68  |     await expectNoHorizontalOverflow(page);
  69  | 
  70  |     await context.close();
  71  |   }
  72  | });
  73  | 
  74  | test("service worker registers in production and serves the offline fallback", async ({ browser }) => {
  75  |   const context = await browser.newContext({
  76  |     baseURL,
  77  |     serviceWorkers: "allow",
  78  |     viewport: { width: 390, height: 844 }
  79  |   });
  80  |   const page = await context.newPage();
  81  | 
  82  |   await page.goto("/login", { waitUntil: "networkidle" });
  83  | 
  84  |   const scriptURL = await page.evaluate(async () => {
  85  |     if (!("serviceWorker" in navigator)) return null;
  86  |     const registration = await navigator.serviceWorker.ready;
  87  |     return registration.active?.scriptURL ?? null;
  88  |   });
  89  |   expect(scriptURL).toContain("/sw.js");
  90  | 
  91  |   await page.reload({ waitUntil: "networkidle" });
  92  |   await expect
  93  |     .poll(() => page.evaluate(() => Boolean(navigator.serviceWorker.controller)), {
  94  |       timeout: 10000
  95  |     })
  96  |     .toBeTruthy();
  97  | 
  98  |   await context.setOffline(true);
  99  |   await page.goto("/dashboard", { waitUntil: "domcontentloaded" });
> 100 |   await expect(page.getByRole("heading", { name: /sem conex/i })).toBeVisible();
      |                                                                   ^ Error: expect(locator).toBeVisible() failed
  101 |   await expectNoHorizontalOverflow(page);
  102 | 
  103 |   await context.close();
  104 | });
  105 | 
```