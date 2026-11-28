// Shipped in mobile app release 1.x.
export function renderCustomer(payload: { id: string; display_name: string }) {
  return `${payload.id}: ${payload.display_name.toUpperCase()}`;
}
