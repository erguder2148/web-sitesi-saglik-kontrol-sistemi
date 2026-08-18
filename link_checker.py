"""Bir web sayfasındaki bağlantıları bulma ve kontrol etme işlemleri."""

from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup


USER_AGENT = "UniversityBrokenLinkChecker/1.0"


@dataclass
class LinkResult:
    source_url: str
    link_text: str
    url: str
    status_code: int | None
    status: str
    response_time_ms: int | None
    error: str | None

    def to_dict(self) -> dict:
        return asdict(self)


def normalize_page_url(url: str) -> str:
    """Eksikse https:// ekler ve yalnızca HTTP(S) adreslerini kabul eder."""
    cleaned_url = url.strip()
    if not cleaned_url:
        raise ValueError("Lütfen bir web adresi girin.")

    if "://" not in cleaned_url:
        cleaned_url = f"https://{cleaned_url}"

    parsed = urlparse(cleaned_url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Geçerli bir HTTP veya HTTPS adresi girin.")

    return cleaned_url


def extract_links(html: str, page_url: str) -> list[tuple[str, str]]:
    """HTML içindeki bağlantıları mutlak URL biçiminde ve tekrarsız döndürür."""
    soup = BeautifulSoup(html, "html.parser")
    links: list[tuple[str, str]] = []
    seen_urls: set[str] = set()

    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href or href.startswith(("#", "mailto:", "tel:", "javascript:")):
            continue

        absolute_url = urljoin(page_url, href)
        parsed = urlparse(absolute_url)
        if parsed.scheme not in {"http", "https"}:
            continue

        # Sayfa içi #bolum parçaları aynı kaynağı gösterdiği için kaldırılır.
        normalized_url = parsed._replace(fragment="").geturl()
        if normalized_url in seen_urls:
            continue

        seen_urls.add(normalized_url)
        link_text = anchor.get_text(" ", strip=True) or "(Bağlantı metni yok)"
        links.append((link_text, normalized_url))

    return links


def classify_status(status_code: int) -> str:
    if 200 <= status_code < 400:
        return "Çalışıyor"
    if status_code in {401, 403, 405, 429}:
        return "Manuel kontrol gerekli"
    return "Kırık olabilir"


def check_link(
    source_url: str,
    link_text: str,
    url: str,
    timeout: int = 8,
) -> LinkResult:
    """Tek bağlantıyı kontrol eder ve sonucu anlaşılır biçimde döndürür."""
    started_at = time.perf_counter()
    try:
        response = requests.get(
            url,
            timeout=timeout,
            allow_redirects=True,
            headers={"User-Agent": USER_AGENT},
            stream=True,
        )
        elapsed_ms = round((time.perf_counter() - started_at) * 1000)
        response.close()
        return LinkResult(
            source_url=source_url,
            link_text=link_text,
            url=url,
            status_code=response.status_code,
            status=classify_status(response.status_code),
            response_time_ms=elapsed_ms,
            error=None,
        )
    except requests.Timeout:
        return LinkResult(
            source_url, link_text, url, None, "Zaman aşımı", None, "Sunucu zamanında yanıt vermedi."
        )
    except requests.RequestException as error:
        return LinkResult(
            source_url, link_text, url, None, "Bağlantı hatası", None, str(error)
        )


def scan_page(page_url: str, timeout: int = 8) -> list[LinkResult]:
    """Sayfayı indirir, bağlantıları bulur ve sırayla kontrol eder."""
    normalized_url = normalize_page_url(page_url)
    response = requests.get(
        normalized_url,
        timeout=timeout,
        headers={"User-Agent": USER_AGENT},
    )
    response.raise_for_status()

    links = extract_links(response.text, response.url)
    return [
        check_link(response.url, link_text, url, timeout)
        for link_text, url in links
    ]
