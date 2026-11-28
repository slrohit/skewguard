import { z } from "zod";

const QuoteRequest = z.object({
  sku: z.string(),
  quantity: z.number().int().positive(),
});

export function quote(req: unknown) {
  const body = QuoteRequest.parse(req);
  return price(body.sku, body.quantity, "USD");
}
