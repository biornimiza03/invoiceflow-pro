-- Install only after reviewing in Supabase SQL Editor. Non-destructive.
-- Authenticated invoker + user scoped checks + invoice lock, atomic update.
BEGIN;
CREATE OR REPLACE FUNCTION public.update_invoice_safely(
    p_invoice_id BIGINT,
    p_invoice_number TEXT,
    p_invoice_date DATE,
    p_due_date DATE,
    p_currency TEXT,
    p_subtotal_cents BIGINT,
    p_vat_rate_bps INTEGER,
    p_total_cents BIGINT
) RETURNS BIGINT
LANGUAGE plpgsql SECURITY INVOKER SET search_path=public, pg_temp
AS $$
DECLARE
    v_owner UUID := auth.uid();
    v_old public.invoices%ROWTYPE;
    v_paid BIGINT := 0;
    v_first_payment DATE;
BEGIN
    IF v_owner IS NULL THEN RAISE EXCEPTION 'Authentication required'; END IF;
    IF p_invoice_number IS NULL OR LENGTH(BTRIM(p_invoice_number)) NOT BETWEEN 1 AND 60
       OR p_invoice_date IS NULL OR p_due_date IS NULL OR p_due_date < p_invoice_date
       OR p_currency NOT IN ('EUR','USD','ALL') OR p_currency IS NULL
       OR p_subtotal_cents IS NULL OR p_subtotal_cents <= 0
       OR p_vat_rate_bps IS NULL OR p_vat_rate_bps NOT BETWEEN 0 AND 10000
       OR p_total_cents IS NULL OR p_total_cents < 0
       OR p_total_cents <> ROUND(
           p_subtotal_cents::numeric * (10000 + p_vat_rate_bps)::numeric / 10000
       )::bigint THEN
        RAISE EXCEPTION 'Invalid invoice details';
    END IF;
    SELECT * INTO v_old FROM public.invoices
      WHERE id=p_invoice_id AND user_id=v_owner AND is_active=TRUE FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Active invoice not found'; END IF;
    SELECT COALESCE(SUM(amount_cents),0), MIN(payment_date)
       INTO v_paid, v_first_payment FROM public.payments
       WHERE invoice_id=p_invoice_id AND user_id=v_owner;
    IF p_total_cents < v_paid THEN
      RAISE EXCEPTION 'New invoice total is below registered payments';
    END IF;
    IF v_paid > 0 THEN
       IF p_currency <> v_old.currency OR BTRIM(p_invoice_number) <> v_old.invoice_number THEN
         RAISE EXCEPTION 'Number and currency cannot change after payments';
       END IF;
       IF p_invoice_date > v_first_payment THEN
         RAISE EXCEPTION 'Invoice date cannot be after an existing payment';
       END IF;
    END IF;
    UPDATE public.invoices
      SET invoice_number=BTRIM(p_invoice_number), invoice_date=p_invoice_date,
        due_date=p_due_date, currency=p_currency,
        subtotal_cents=p_subtotal_cents, vat_rate_bps=p_vat_rate_bps,
        total_cents=p_total_cents,
        payment_status=CASE WHEN v_paid=0 THEN 'unpaid'
                            WHEN v_paid=p_total_cents THEN 'paid' ELSE 'partial' END
      WHERE id=p_invoice_id AND user_id=v_owner AND is_active=TRUE;
    RETURN p_invoice_id;
END;
$$;
REVOKE ALL ON FUNCTION public.update_invoice_safely(BIGINT,TEXT,DATE,DATE,TEXT,BIGINT,INTEGER,BIGINT) FROM PUBLIC, anon;
GRANT EXECUTE ON FUNCTION public.update_invoice_safely(BIGINT,TEXT,DATE,DATE,TEXT,BIGINT,INTEGER,BIGINT) TO authenticated;
COMMIT;
