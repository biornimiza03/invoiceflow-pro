"""Unit tests for the cloud finance layer (no remote calls, no SQLite writes)."""
from datetime import date
from types import SimpleNamespace
from unittest.mock import MagicMock
import pytest
from invoiceflow import cloud_finance as cf


def client_for(data=None):
    query=MagicMock()
    for name in ('select','insert','update','eq','order','range','limit'):
        getattr(query,name).return_value=query
    query.execute.return_value=SimpleNamespace(data=[] if data is None else data)
    client=MagicMock()
    client.table.return_value=query
    return client,query


def test_amounts_use_integer_cents_and_rounding():
    assert cf.compute_invoice_amounts('100.00', '20') == (10000,2000,12000)
    assert cf.compute_invoice_amounts('0.05', '10') == (5,1000,6)
    assert cf.compute_invoice_amounts('12.34', '0') == (1234,0,1234)
    with pytest.raises(ValueError):cf.as_cents('-1.00')
    with pytest.raises(ValueError):cf.as_cents('1.235')
    with pytest.raises(ValueError):cf.compute_invoice_amounts('100','101')


def test_balances_calculated_from_payments_not_cached_label():
    rows=cf.compute_balances([{'id':2,'total_cents':24000,'payment_status':'paid'}],
      [{'invoice_id':2,'amount_cents':7000}])
    assert rows[0]['balance_cents']==17000
    assert rows[0]['effective_status']=='partial'
    assert rows[0]['paid_cents']==7000


def test_select_filters_by_user(monkeypatch):
    client,q=client_for([{'id':7}])
    monkeypatch.setattr(cf,'_context',lambda:(client,'userA'))
    assert cf.list_invoices()==[{'id':7}]
    assert ('user_id','userA') in [i.args for i in q.eq.call_args_list]
    assert ('is_active',True) in [i.args for i in q.eq.call_args_list]


def test_archive_invoice_changes_only_active_owner_rows(monkeypatch):
    client,q=client_for([{'id':10}])
    monkeypatch.setattr(cf,'_context',lambda:(client,'userA'))
    cf.set_archived(10,True)
    assert q.update.call_args.args[0] == {'is_active':False}
    assert ('is_active',True) in [i.args for i in q.eq.call_args_list]
    assert ('user_id','userA') in [i.args for i in q.eq.call_args_list]
    q.reset_mock()
    cf.set_archived(10,False)
    assert q.update.call_args.args[0] == {'is_active':True}
    assert ('is_active',False) in [i.args for i in q.eq.call_args_list]


def test_invoice_owner_and_contact_type_checked_before_insert(monkeypatch):
    client,q=client_for([{'id':2,'contact_type':'Supplier'}])
    monkeypatch.setattr(cf,'_context',lambda:(client,'userA'))
    with pytest.raises(ValueError,match='must match'):
        cf.create_invoice('Sale','INV-001',2,date.today(),date.today(),'EUR',100,20)
    assert not q.insert.called
    client,q=client_for([])
    monkeypatch.setattr(cf,'_context',lambda:(client,'userA'))
    with pytest.raises(ValueError,match='not active'):
        cf.create_invoice('Purchase','INV-001',2,date.today(),date.today(),'EUR',100,20)
    assert not q.insert.called


def test_payment_rpc_restricted_to_atomic_function(monkeypatch):
    client,q=client_for()
    rpc=MagicMock();rpc.execute.return_value=SimpleNamespace(data=42)
    client.rpc.return_value=rpc
    monkeypatch.setattr(cf,'_context',lambda:(client,'userA'))
    assert cf.register_payment(2,'20.00',date.today(),'Cash')==42
    assert client.rpc.call_args.args[0]=='register_invoice_payment'
    assert client.rpc.call_args.args[1]['p_amount_cents']==2000
    assert not client.table.called  # Never bypass SQL row lock.


def test_fail_closed_when_rpc_unavailable(monkeypatch):
    client,q=client_for()
    client.rpc.side_effect=RuntimeError('function unavailable')
    monkeypatch.setattr(cf,'_context',lambda:(client,'userA'))
    with pytest.raises(ValueError,match='not recorded'):
        cf.register_payment(2,'10.00',date.today(),'Bank Transfer')
    assert not client.table.called
