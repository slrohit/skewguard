interface LoginEvent { user_id: string; ip: string }

export function score(e: LoginEvent): number {
  return model.predict({ ip: e.ip });
}
