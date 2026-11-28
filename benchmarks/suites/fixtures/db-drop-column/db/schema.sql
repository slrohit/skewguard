CREATE TABLE orders (
  id BIGINT PRIMARY KEY,
  customer_id BIGINT NOT NULL,
  total_minor BIGINT NOT NULL,
  shipping_notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
