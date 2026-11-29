r"""Restore EXACT local InvoiceFlow page UI while keeping authenticated Supabase APIs.

Usage (from the W01-InvoiceFlow project root):
  .\.venv\Scripts\python.exe restore_original_ui.py --check
  .\.venv\Scripts\python.exe restore_original_ui.py --apply

IMPORTANT: This works from YOUR original page files, not reconstructed AI layouts.
It preserves originals, creates backups for cloud versions, and never copies SQLite
storage into a cloud page. It does not touch data/invoiceflow.db or secrets.
"""
from __future__ import annotations

import argparse
import ast
from datetime import datetime
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parent
MAPPING = {
    Path('pages/dashboard.py'): Path('pages/cloud_dashboard.py'),
    Path('pages/invoices.py'): Path('pages/cloud_invoices.py'),
    Path('pages/saved_invoices.py'): Path('pages/cloud_saved_invoices.py'),
    Path('pages/payments.py'): Path('pages/cloud_payments.py'),
    Path('pages/contacts.py'): Path('pages/cloud_contacts.py'),
    Path('legacy_app.py'): Path('pages/cloud_upload.py'),
}
REWRITE_MODULES = {
    'invoiceflow.database': 'invoiceflow.cloud_contacts',
    'invoiceflow.invoice_store': 'invoiceflow.cloud_saved_compat',
    'invoiceflow.payments': 'invoiceflow.cloud_payments_compat',
    'invoiceflow.financial_insights': 'invoiceflow.cloud_financial_insights',
    'invoiceflow.saved_analytics': 'invoiceflow.cloud_dashboard_compat',
    'invoiceflow.dashboard_financial': 'invoiceflow.cloud_dashboard_financial',
    'invoiceflow.invoice_details': 'invoiceflow.cloud_invoice_details',
}
REWRITE_PATHS = {
    'legacy_app.py':'pages/cloud_upload.py',
    'pages/dashboard.py':'pages/cloud_dashboard.py',
    'pages/invoices.py':'pages/cloud_invoices.py',
    'pages/saved_invoices.py':'pages/cloud_saved_invoices.py',
    'pages/payments.py':'pages/cloud_payments.py',
    'pages/contacts.py':'pages/cloud_contacts.py',
}


def is_streamlit_call(node, attr):
    return isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and isinstance(node.func.value,ast.Name) and node.func.value.id=='st' and node.func.attr==attr


def strip_page_config(source):
    tree=ast.parse(source)
    removals=[]
    for node in tree.body:
        if isinstance(node,ast.Expr) and is_streamlit_call(node.value,'set_page_config'):
            removals.append((node.lineno,node.end_lineno))
    if not removals:
        return source
    lines=source.splitlines(keepends=True)
    for first,last in removals:
        for n in range(first-1,last):
            lines[n]='\n'
    return ''.join(lines)


def rewrite(source, *, path):
    if path.name in {'cloud_upload.py','cloud_invoices.py'}:
        # Session-only CSV/Excel pages are allowed; never share local SQLite data.
        tree=ast.parse(source)
        forbidden=[]
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                forbidden.extend(a.name for a in node.names if a.name.startswith('sqlite3') or a.name.startswith('sqlalchemy'))
            if isinstance(node,ast.ImportFrom):
                if node.module and any(x in node.module for x in ('database','invoice_store','payments','saved_analytics','financial_insights')):
                    forbidden.append(node.module)
        if forbidden:
            raise RuntimeError(f'{path}: unexpected persistence imports: {forbidden}. Refusing to publish a cloud copy.')
    source=strip_page_config(source)
    for a,b in REWRITE_MODULES.items():
        source=source.replace('from '+a+' import','from '+b+' import')
        source=source.replace('import '+a+'\n','import '+b+'\n')
    for a,b in REWRITE_PATHS.items():
        source=source.replace('"'+a+'"','"'+b+'"').replace("'"+a+"'","'"+b+"'")
    ast.parse(source,filename=str(path))
    # No old DB-imports must remain after rewriting.
    tree=ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node,ast.ImportFrom) and node.module in REWRITE_MODULES:
            raise RuntimeError(f'Unadapted local data import in {path}: {node.module}')
        if isinstance(node,ast.Import):
            for alias in node.names:
                if alias.name in REWRITE_MODULES or alias.name in {'sqlite3','sqlalchemy'}:
                    raise RuntimeError(f'Unsafe local data import in cloud page {path}: {alias.name}')
    return source


def extracted_app_css(source):
    tree=ast.parse(source)
    blocks=[]
    for node in tree.body:
        if not isinstance(node,ast.Expr) or not is_streamlit_call(node.value,'html'):
            continue
        if node.value.args and isinstance(node.value.args[0],ast.Constant) and isinstance(node.value.args[0].value,str):
            val=node.value.args[0].value
            if '<style' in val and '</style>' in val:
                blocks.append(val)
    if not blocks:
        raise RuntimeError('Cannot find original app.py global CSS; do not fake its design.')
    return '\n'.join(blocks)


def add_global_styles(source):
    marker='apply_sidebar_styles()'
    if marker not in source:
        raise RuntimeError('app_cloud.py structure changed: missing sidebar style marker.')
    if 'apply_original_global_styles()' in source:
        return source
    addition='from invoiceflow.cloud_original_global_css import apply_original_global_styles\napply_original_global_styles()\n'
    # Render after authentication gate, before the sidebar/navigation.
    needle='navigation=st.navigation('
    if needle not in source:
        raise RuntimeError('app_cloud.py structure changed: navigation marker missing.')
    return source.replace(needle,addition+'\n'+needle,1)


def secured_logout(source):
    # Session values such as validated_invoices must NOT survive account switching.
    tree=ast.parse(source)
    fn=next((n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='clear_login'),None)
    if fn is None:
        raise RuntimeError('Could not find clear_login in auth_gateway.py')
    head=source.splitlines(keepends=True)
    body='''def clear_login():
    """Discard ALL state from the previous authenticated browser session.

    Includes temporary spreadsheet uploads, filters, user-scoped Supabase clients,
    page state and password reset inputs, not only if_cloud_* keys.
    """
    epoch = st.session_state.get('if_auth_epoch', 0) + 1
    for key in list(st.session_state.keys()):
        st.session_state.pop(key, None)
    st.session_state['if_auth_epoch'] = epoch

'''
    return ''.join(head[:fn.lineno-1])+body+''.join(head[fn.end_lineno:])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check',action='store_true',help='validate originals and show the proposed changes')
    mode.add_argument('--apply',action='store_true',help='back up and apply the true UI restoration')
    args=parser.parse_args()
    required=list(MAPPING)+[
        Path('app.py'),Path('app_cloud.py'),Path('invoiceflow/auth_gateway.py'),
        Path('invoiceflow/dashboard_financial.py'),
        Path('invoiceflow/cloud_finance.py'),Path('invoiceflow/cloud_contacts.py'),
        Path('invoiceflow/financial_visuals.py'),Path('invoiceflow/dashboard_skin.py'),
        Path('invoiceflow/payment_status.py'),
    ]
    missing=[str(p) for p in required if not (ROOT/p).is_file()]
    if missing:
        print('[BLOCKED] Missing original files: '+', '.join(missing))
        return 1
    transforms={}
    for original,target in MAPPING.items():
        src=(ROOT/original).read_text(encoding='utf-8-sig')
        transforms[target]=rewrite(src,path=target)
        print(f'[SOURCE] {original}: {len(src.splitlines())} lines -> {target}')
    old_financial=(ROOT/'invoiceflow/dashboard_financial.py').read_text(encoding='utf-8-sig')
    transforms[Path('invoiceflow/cloud_dashboard_financial.py')]=rewrite(old_financial,path=Path('invoiceflow/cloud_dashboard_financial.py'))
    css=extracted_app_css((ROOT/'app.py').read_text(encoding='utf-8-sig'))
    transforms[Path('invoiceflow/cloud_original_global_css.py')]=(
        '"""Original main-application CSS; cosmetic only."""\n'
        'import streamlit as st\n'
        'ORIGINAL_CSS = '+repr(css)+'\n'
        'def apply_original_global_styles():\n    st.html(ORIGINAL_CSS)\n'
    )
    transforms[Path('app_cloud.py')]=add_global_styles((ROOT/'app_cloud.py').read_text(encoding='utf-8-sig'))
    transforms[Path('invoiceflow/auth_gateway.py')]=secured_logout((ROOT/'invoiceflow/auth_gateway.py').read_text(encoding='utf-8-sig'))
    if args.check:
        print(f'\n[CHECK OK] {len(transforms)} target files prepared. No files changed.')
        print('Next: run with --apply. Backup will be created first.')
        return 0
    backup=ROOT/'temp'/('cloud_ui_backup_v4_'+datetime.now().strftime('%Y%m%d_%H%M%S'))
    backup.mkdir(parents=True,exist_ok=False)
    for target,content in transforms.items():
        dest=ROOT/target
        if dest.exists():
            existing=backup/target
            existing.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(dest,existing)
    for target,content in transforms.items():
        dest=ROOT/target
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_text(content,encoding='utf-8')
    print(f'\n[APPLIED] {len(transforms)} updated files. Backup: {backup}')
    print('No original local pages or SQLite database were modified.')
    return 0


if __name__=='__main__':
    raise SystemExit(main())
