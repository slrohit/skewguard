// Client intentionally tolerates unknown JSON fields.
export function parseProfile(payload: Record<string, unknown>) {
  return { id: String(payload.id), name: String(payload.name) };
}
