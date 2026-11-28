// Proposed scorer (deploys today).
interface LoginEvent { user_id: string; ip: string; device_fingerprint: string }

export function score(e: LoginEvent): number {
  const fp = e.device_fingerprint.toLowerCase();
  return model.predict({ ip: e.ip, fp });
}
