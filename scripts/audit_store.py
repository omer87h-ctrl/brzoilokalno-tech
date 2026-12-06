"""Validate publisher catalog metadata and optionally probe public landing pages.

An HTTP response does not establish licence rights, current version, installer
safety or successful installation. No program is downloaded or redistributed.
"""
import argparse, concurrent.futures, datetime, hashlib, ipaddress, json
import socket, urllib.error, urllib.parse, urllib.request
from pathlib import Path


def canonical(value):
    if not isinstance(value, str) or len(value) > 2048:
        raise ValueError('Invalid URL')
    u = urllib.parse.urlsplit(value)
    if u.scheme != 'https' or not u.hostname or u.username or u.password or u.port:
        raise ValueError('A public HTTPS publisher URL is required')
    host = u.hostname.lower()
    if '.' not in host or host.endswith(('.local', '.internal', '.invalid', '.localhost')):
        raise ValueError('Non-public publisher')
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        raise ValueError('IP address is not a publisher identity')
    return urllib.parse.urlunsplit(('https', host, u.path.rstrip('/') or '/', u.query, ''))


def load_catalog(path):
    raw = path.read_text(encoding='utf-8')
    prefix = 'window.BL_TECH_SOFTWARE_CATALOG='
    # Parse data only. Do not execute imported JavaScript.
    if prefix not in raw:
        raise ValueError('Catalog assignment missing')
    return json.loads(raw.split(prefix, 1)[1].strip().removesuffix(';'))


def validate(rows):
    if not isinstance(rows, list) or len(rows) > 50000:
        raise ValueError('Catalog must contain at most 50000 records')
    ids, urls = set(), set()
    for row in rows:
        for field in ('id', 'name', 'category', 'description', 'platform', 'license', 'url'):
            if not isinstance(row.get(field), str) or not row[field].strip() or len(row[field]) > 2048:
                raise ValueError('Missing or excessive field: ' + field)
        url = canonical(row['url'])
        if row['id'] in ids or url in urls:
            raise ValueError('Duplicate publisher or catalog identity: ' + row['id'])
        ids.add(row['id']); urls.add(url)
    return rows


def public_target(url):
    normalized = canonical(url)
    host = urllib.parse.urlsplit(normalized).hostname
    addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    if not addresses or any(not ipaddress.ip_address(a[4][0]).is_global for a in addresses):
        raise ValueError('Publisher resolves to a non-public network')
    return normalized


class PublicRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        public_target(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def probe(row):
    result = {'id': row['id'], 'canonicalURL': canonical(row['url']),
              'licenseStatus': 'declared-not-independently-verified',
              'versionStatus': 'not-verified', 'installerSafety': 'not-tested'}
    try:
        url = public_target(row['url'])
        opener = urllib.request.build_opener(PublicRedirect())
        request = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'BL-CLEA-TECH-catalog-check/1'})
        with opener.open(request, timeout=12) as response:
            result.update(availability='reachable', httpStatus=response.status,
                          resolvedURL=canonical(response.url))
    except (OSError, ValueError, urllib.error.URLError):
        # A denied HEAD may still work in a browser. Never label it removed or safe.
        result['availability'] = 'not-confirmed'
    return result


def main():
    p = argparse.ArgumentParser(); p.add_argument('--catalog', type=Path, default=Path('_site/store-software.js'))
    p.add_argument('--output', type=Path, required=True); p.add_argument('--check-live', action='store_true')
    args = p.parse_args(); rows = validate(load_catalog(args.catalog))
    if args.check_live:
        if len(rows) > 100:
            raise SystemExit('Live checking more than 100 records requires a separate bounded batch plan')
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(probe, rows))
    else:
        results = [{'id': x['id'], 'canonicalURL': canonical(x['url']), 'availability': 'not-run',
                    'licenseStatus': 'declared-not-independently-verified', 'versionStatus': 'not-verified'} for x in rows]
    report = {'format': 'bl-tech.store-metadata-audit/1',
              'checkedAt': datetime.datetime.now(datetime.timezone.utc).isoformat(),
              'sourceSHA256': hashlib.sha256(args.catalog.read_bytes()).hexdigest(),
              'recordCount': len(rows), 'structuralValidation': 'passed',
              'independentlyVerifiedRecords': 0, 'liveProbe': args.check_live,
              'installersDownloaded': 0, 'published': False, 'records': results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps({k: v for k, v in report.items() if k != 'records'}))


if __name__ == '__main__':
    main()
