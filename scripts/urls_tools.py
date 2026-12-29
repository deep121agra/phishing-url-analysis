import re
from urllib.parse import urlsplit
import tldextract                                      # NEW

EMAIL = re.compile(r"[\w.+-]+(?:@|%40)[\w-]+(?:\.[\w-]+)+")

def clean(url):
    # 1. Repair the text
    url = str(url).strip()
    url = url.replace("hxxp", "http").replace("[.]", ".").replace("&amp;", "&")

    # 2. Skip ftp links
    if url.lower().startswith("ftp:"):
        return None

    # 3. Remove http://, https:// and www.
    url = re.sub(r"^https?://", "", url, flags=re.I)
    url = re.sub(r"^www\.", "", url, flags=re.I)

    # 4. Find the website name. Skip the URL if it is broken
    try:
        host = urlsplit("//" + url).hostname
    except ValueError:
        return None
    if not host or "." not in host:
        return None

    # 5. Hide email addresses and join the parts again
    rest = url[re.match(r"[^/?#]*", url).end():]
    return host + EMAIL.sub("[email]", rest).rstrip("/")


# NEW: find the main website of a URL
extract = tldextract.TLDExtract(include_psl_private_domains=True)

def site(url):
    # login.shop.example.com/a -> example.com
    parts = extract(urlsplit("//" + url).hostname)
    if parts.suffix:
        return parts.domain + "." + parts.suffix
    return parts.domain




# Turn a URL into columns
KEYWORDS = r"login|signin|verify|secure|account|update|bank"
SENSITIVE = r"[?&](email|user|username|password|token|session|login|key)="
LONG_CODE = r"[0-9a-f]{32,}"

# Brand name -> its real websites
REAL_SITES = {
    "amazon": ["amazon.com", "amazon.in", "amazon.co.uk", "amazon.ca", "amazon.de", "amazon.fr",
               "amazon.it", "amazon.es", "amazon.co.jp", "amazonaws.com"],
    "facebook": ["facebook.com", "facebook.net"],
    "paypal": ["paypal.com", "paypal.me", "paypalobjects.com"],
    "netflix": ["netflix.com"],
    "instagram": ["instagram.com"],
    "whatsapp": ["whatsapp.com", "whatsapp.net"],
    "microsoft": ["microsoft.com", "microsoftonline.com"],
    "coinbase": ["coinbase.com"],
    "wellsfargo": ["wellsfargo.com"],
    "bankofamerica": ["bankofamerica.com"],
}

extract_domain = tldextract.TLDExtract(include_psl_private_domains=False)

def features(url):
    low = url.lower()
    parts = urlsplit("//" + url)
    host = parts.hostname
    e = extract_domain(host)
    domain = e.domain + "." + e.suffix if e.suffix else host
    folders = [x for x in parts.path.split("/") if x]
    fake = any(brand in host and domain not in real for brand, real in REAL_SITES.items())

    return {
        "host": host,
        "domain": domain,
        "tld": e.suffix or "none",
        "has_ip": int(bool(re.fullmatch(r"\d+(\.\d+){3}", host))),
        "host_length": len(host),
        "subdomains": len(e.subdomain.split(".")) if e.subdomain else 0,
        "hyphens": host.count("-"),
        "digits": sum(c.isdigit() for c in host),
        "has_path": int(len(folders) > 0),
        "path_depth": len(folders),
        "has_keyword": int(bool(re.search(KEYWORDS, low))),
        "fake_brand": int(fake),
        "sensitive_field": int(bool(re.search(SENSITIVE, low))),
        "long_code": int(bool(re.search(LONG_CODE, low))),
    }