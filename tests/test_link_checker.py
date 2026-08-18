from link_checker import classify_status, extract_links, normalize_page_url


def test_normalize_page_url_adds_https():
    assert normalize_page_url("example.com") == "https://example.com"


def test_extract_links_resolves_relative_and_removes_duplicates():
    html = """
    <a href="/duyurular">Duyurular</a>
    <a href="/duyurular#son">Tekrar</a>
    <a href="mailto:bilgi@example.com">E-posta</a>
    <a href="https://example.org/belge.pdf">Belge</a>
    """

    assert extract_links(html, "https://universite.edu.tr/") == [
        ("Duyurular", "https://universite.edu.tr/duyurular"),
        ("Belge", "https://example.org/belge.pdf"),
    ]


def test_classify_status():
    assert classify_status(200) == "Çalışıyor"
    assert classify_status(302) == "Çalışıyor"
    assert classify_status(403) == "Manuel kontrol gerekli"
    assert classify_status(404) == "Kırık olabilir"
