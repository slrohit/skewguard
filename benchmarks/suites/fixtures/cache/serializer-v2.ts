export function writeUser(user: User) {
  return redis.set(`user:${user.id}`, JSON.stringify({ id: user.id, name: user.fullName }));
}
export function readUser(id: string) {
  const value = JSON.parse(redis.get(`user:${id}`)!);
  return value.name.toUpperCase();
}
