import ipaddress
import socket
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

def _public_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return False
    if parsed.hostname.lower() in {"localhost", "localhost.localdomain"}:
        return False
    try:
        addresses = {item[4][0] for item in socket.getaddrinfo(parsed.hostname, None)}
        for address in addresses:
            ip = ipaddress.ip_address(address)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_multicast:
                return False
        return True
    except socket.gaierror:
        return False

def extract_article(url: str):
    if not _public_url(url):
        raise ValueError("Invalid public URL or the host resolves to a private/network address.")

    response = requests.get(
        url,
        timeout=(5, 12),
        headers={"User-Agent": "Mozilla/5.0 FakeNewsVerifier/1.0"},
        allow_redirects=False,
    )
    if response.status_code >= 400:
        raise ValueError(f"Article URL returned HTTP {response.status_code}.")

    final_url = response.url
    soup = BeautifulSoup(response.text, "lxml")
    for element in soup(["script", "style", "noscript"]):
        element.decompose()

    title = soup.find("meta", attrs={"property": "og:title"})
    headline = title.get("content", "").strip() if title else ""
    if not headline and soup.title:
        headline = soup.title.get_text(" ", strip=True)

    candidates = []
    for selector in ("article", "main"):
        for node in soup.select(selector):
            text = node.get_text("\n", strip=True)
            if len(text) > len("\n".join(candidates)):
                candidates = [text]
    if not candidates:
        body = soup.find("body")
        candidates = [body.get_text("\n", strip=True)] if body else []

    content = candidates[0] if candidates else ""
    if len(content) < 80:
        raise ValueError("Could not extract enough article text from this public URL.")
    return {"headline": headline[:500], "text": content[:100000], "url": final_url}
