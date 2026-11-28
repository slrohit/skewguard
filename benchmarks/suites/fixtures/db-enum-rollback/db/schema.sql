CREATE TABLE refunds (
  id UUID PRIMARY KEY,
  payment_id UUID NOT NULL,
  status TEXT NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
