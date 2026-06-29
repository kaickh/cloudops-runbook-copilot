import type { ExamplePreset } from "../types";

export const EXAMPLE_PRESETS: ExamplePreset[] = [
  {
    id: "checkout-5xx",
    label: "Checkout 5xx",
    description: "Prod checkout errors after deploy",
    request: {
      incident_text:
        "Checkout API returning 5xx errors after deploy v2.14.3 in prod; customers cannot complete purchases.",
      service_hint: "checkout-api",
      environment: "prod",
    },
  },
  {
    id: "payments-deploy",
    label: "Payments regression",
    description: "Prod payments spike after deploy",
    request: {
      incident_text:
        "Payments API error rate spiked to 12% immediately after deploy v3.8.1 in prod; checkout failing.",
      service_hint: "payments-api",
      environment: "prod",
    },
  },
  {
    id: "admin-latency",
    label: "Admin latency",
    description: "Internal dashboard slow in stage",
    request: {
      incident_text:
        "Internal admin dashboard pages loading slowly in stage; p95 latency around 3s, no customer impact.",
      environment: "stage",
    },
  },
  {
    id: "security-leak",
    label: "Token leak",
    description: "Prod API token exposed",
    request: {
      incident_text:
        "Security team reports a leaked production API token for payments-api in a public gist; rotate immediately.",
      service_hint: "payments-api",
      environment: "prod",
    },
  },
];
