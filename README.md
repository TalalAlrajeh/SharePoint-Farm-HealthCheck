# SharePoint Farm HealthCheck

A read-only Windows/SharePoint inventory collector and offline HTML report renderer. This initial version checks the local server's service states and certificate expiry, with optional farm server and registered database inventory. It does not repair services, alter IIS, modify databases, or send reports anywhere.

## Run
On a Windows Server, use Windows PowerShell 5.1 under an authorized account. For farm inventory, run on a SharePoint server with the SharePoint PowerShell snap-in and appropriate farm read privileges.

```powershell
.\Collect-Health.ps1 -OutputPath .\health.json
.\Collect-Health.ps1 -IncludeSharePoint -OutputPath .\farm-health.json
```

With Python 3.10+ on any supported platform, render locally:

```sh
python render_report.py health.json health.html
python -m unittest discover -s tests -v
```

`review` is not necessarily an outage: expected services vary by farm role. Certificate inventory is not a binding or TLS-chain test. Registered database status is not a connectivity probe. No remote scanning is performed. Run the collector on each intended host separately. Reports may contain sensitive internal names and thumbprints; do not publish them, attach them to public issues or commit them. The collector overwrites the specified JSON file; the renderer refuses to overwrite HTML.

## Status
Initial implementation. The HTML renderer has offline unit tests; Windows collection requires validation on the target farm. Future work: role-aware checks, authorized remote collection, SQL connectivity and HTTPS-binding checks.

## بالعربية
أداة جرد وفحص أولية للقراءة فقط لخدمات Windows وSharePoint وانتهاء الشهادات، مع تقرير HTML محلي. لا تعيد تشغيل الخدمات أو تعدل الخادم. التقارير قد تحتوي أسماء داخلية ويجب حفظها في مكان آمن.
