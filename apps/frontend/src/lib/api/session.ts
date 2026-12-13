import { apiRequest } from "./client";

let bootstrapped = false;
let inFlight: Promise<void> | null = null;

/**
 * Ensure the anonymous session cookie exists.
 * Idempotent + de-duplicated on the client.
 */
export async function bootstrapSession(): Promise<void> {
  if (bootstrapped) return;
  if (inFlight) return inFlight;

  inFlight = apiRequest<{ session_id: string; created: boolean }>(
    "/api/v1/session/init",
    { method: "POST", csrf: false },
  )
    .then(() => {
      bootstrapped = true;
    })
    .finally(() => {
      inFlight = null;
    });

  return inFlight;
}

export function resetSessionBootstrap() {
  bootstrapped = false;
}