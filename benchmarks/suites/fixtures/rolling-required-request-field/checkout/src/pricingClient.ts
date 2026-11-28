// checkout-service (separate repo, vendored here for reference). Current release.
export async function getQuote(sku: string, quantity: number) {
  return http.post("http://pricing/quote", { sku, quantity });
}
