"""Render a local health-check JSON report as a standalone HTML file."""
import argparse
import html
import json
from pathlib import Path

STATUSES = {'ok', 'review', 'critical', 'unknown'}

def render(data):
    if not isinstance(data, dict) or data.get('schema') != 1 or not isinstance(data.get('checks'), list):
        raise ValueError('Unsupported report format')
    rows = []
    for check in data['checks']:
        if not isinstance(check, dict) or check.get('status') not in STATUSES:
            raise ValueError('Invalid check status')
        status = check['status']
        cells = [html.escape(str(check.get(key, ''))) for key in ('name', 'status', 'detail')]
        rows.append(f'<tr class="{status}">' + ''.join(f'<td>{cell}</td>' for cell in cells) + '</tr>')
    when = html.escape(str(data.get('collected_utc','unknown')))
    return '''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Farm health report</title><style>body{font:16px system-ui;margin:2rem auto;max-width:1000px;padding:0 1rem}table{border-collapse:collapse;width:100%}td,th{padding:.7rem;border-bottom:1px solid #bbb;text-align:left;overflow-wrap:anywhere}.critical{background:#ffe6e6}.review{background:#fff3d6}.unknown{background:#eee}.ok{background:#edf8ed}</style>''' + f'<h1>Farm health report</h1><p>Collected UTC: {when}</p><p>Inventory only; review expected service roles and certificate bindings before acting.</p><table><thead><tr><th>Check</th><th>Status</th><th>Detail</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></html>'

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    try:
        text=render(json.loads(args.input.read_text(encoding='utf-8-sig')))
        with args.output.open('x',encoding='utf-8') as f: f.write(text)
    except (OSError,ValueError) as exc:
        parser.exit(1,f'Error: {exc}\n')

if __name__=='__main__': main()
