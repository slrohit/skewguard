package indexer

type InvoiceEvent struct {
	InvoiceID string  `json:"invoice_id"`
	TenantID  string  `json:"tenant_id"`
	Total     float64 `json:"total"`
}

func Handle(raw []byte) error {
	var e InvoiceEvent
	if err := json.Unmarshal(raw, &e); err != nil {
		return err
	}
	if e.TenantID == "" {
		return fmt.Errorf("invoice %s: missing tenant_id", e.InvoiceID)
	}
	return index.Put(e.TenantID, e.InvoiceID, e.Total)
}
