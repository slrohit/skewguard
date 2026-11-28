// Installed clients are not upgraded atomically with the API.
export function renderCustomer(payload: { id: string; display_name: string }) {
  return `${payload.id}: ${payload.display_name.toUpperCase()}`;
}
