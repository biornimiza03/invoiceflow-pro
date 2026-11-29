-- Execute once in Supabase SQL Editor for the authenticated payment workflow.
-- No existing contacts, invoices or payments are deleted.
BEGIN;
CREATE OR REPLACE FUNCTION public.register_invoice_payment(
    p_invoice_id BIGINT,
    p_amount_cents BIGINT,
    p_payment_date DATE,
    p_method TEXT,
    p_note TEXT DEFAULT ''
) RETURNS BIGINT
LANGUAGE plpgsql SECURITY INVOKER SET search_path = public
AS $$
DECLARE
    v_owner UUID;
    v_total BIGINT;
    v_paid BIGINT;
    v_payment_id BIGINT;
BEGIN
    v_owner := auth.uid();
    IF v_owner IS NULL THEN
        RAISE EXCEPTION 'Authentication required';
    END IF;
    IF p_amount_cents IS NULL OR p_amount_cents <= 0 OR p_payment_date IS NULL
       OR p_method IS NULL OR LENGTH(TRIM(p_method)) = 0 OR LENGTH(p_method) > 60
       OR LENGTH(COALESCE(p_note,'')) > 500 THEN
        RAISE EXCEPTION 'Invalid payment details';
    END IF;
    SELECT total_cents INTO v_total FROM public.invoices
    WHERE id=p_invoice_id AND user_id=v_owner AND is_active=TRUE FOR UPDATE;
    IF NOT FOUND THEN RAISE EXCEPTION 'Invoice not found'; END IF;
    SELECT COALESCE(SUM(amount_cents),0) INTO v_paid
    FROM public.payments WHERE user_id=v_owner AND invoice_id=p_invoice_id;
    IF p_amount_cents > v_total-v_paid THEN
        RAISE EXCEPTION 'Payment exceeds remaining invoice balance';
    END IF;
    INSERT INTO public.payments(user_id,invoice_id,amount_cents,payment_date,method,note)
    VALUES (v_owner,p_invoice_id,p_amount_cents,p_payment_date,TRIM(p_method),COALESCE(p_note,''))
    RETURNING id INTO v_payment_id;
    UPDATE public.invoices
    SET payment_status=CASE WHEN v_paid+p_amount_cents=v_total THEN 'paid' ELSE 'partial' END
    WHERE id=p_invoice_id AND user_id=v_owner;
    RETURN v_payment_id;
END;
$$;
REVOKE ALL ON FUNCTION public.register_invoice_payment(BIGINT,BIGINT,DATE,TEXT,TEXT) FROM PUBLIC;
REVOKE ALL ON FUNCTION public.register_invoice_payment(BIGINT,BIGINT,DATE,TEXT,TEXT) FROM anon;
GRANT EXECUTE ON FUNCTION public.register_invoice_payment(BIGINT,BIGINT,DATE,TEXT,TEXT) TO authenticated;
COMMIT;
