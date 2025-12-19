-- Dabuka Village PostgreSQL RLS
ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;
ALTER TABLE subscriptions ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_isolation_invoices
ON invoices
USING (tenant_id = current_setting('app.current_tenant'));

CREATE POLICY tenant_isolation_subscriptions
ON subscriptions
USING (tenant_id = current_setting('app.current_tenant'));
