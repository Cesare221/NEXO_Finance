import * as Sentry from "@sentry/nextjs";
import { scrubEvent } from "./lib/sentry-scrub";

const isDemo = () => typeof window !== "undefined" && /^\/demo(?:\/|$)/.test(window.location.pathname);

Sentry.init({
  dsn: process.env.NEXT_PUBLIC_SENTRY_DSN,
  environment: process.env.SENTRY_ENVIRONMENT || "development",
  release: process.env.SENTRY_RELEASE || undefined,
  sendDefaultPii: false,
  tracesSampleRate: parseFloat(process.env.SENTRY_TRACES_SAMPLE_RATE || "0.0"),
  beforeSend: (event, hint) => isDemo() ? null : scrubEvent(event, hint),
  beforeSendTransaction: (event) => isDemo() ? null : event,
  beforeBreadcrumb: (breadcrumb) => isDemo() ? null : breadcrumb,
  enabled: Boolean(process.env.NEXT_PUBLIC_SENTRY_DSN) && !isDemo(),
  replaysSessionSampleRate: 0,
  replaysOnErrorSampleRate: 0,
});

export const onRouterTransitionStart = (...args: Parameters<typeof Sentry.captureRouterTransitionStart>) => {
  if (!isDemo() && !/^\/demo(?:\/|$)/.test(args[0])) Sentry.captureRouterTransitionStart(...args);
};
