import time

import pytest

from ddgs import DDGS
from ddgs.engines.mojeek import Mojeek
from ddgs.engines.yahoo import Yahoo, extract_url


@pytest.fixture(autouse=True)
def pause_between_tests() -> None:
    time.sleep(2)


def test_context_manager() -> None:
    with DDGS() as ddgs:
        results = ddgs.text("python")
        assert len(results) > 0


def test_text_search() -> None:
    query = "wolf"
    results = DDGS().text(query)
    assert isinstance(results, list)
    assert len(results) > 0


def test_images_search() -> None:
    query = "tiger"
    results = DDGS().images(query)
    assert isinstance(results, list)
    assert len(results) > 0


def test_news_search() -> None:
    query = "rabbit"
    results = DDGS().news(query)
    assert isinstance(results, list)
    assert len(results) > 0


def test_videos_search() -> None:
    query = "monkey"
    results = DDGS().videos(query)
    assert isinstance(results, list)
    assert len(results) > 0


def test_books_search() -> None:
    query = "mouse"
    results = DDGS().books(query)
    assert isinstance(results, list)
    assert len(results) > 0


def test_mojeek_build_payload() -> None:
    """Test Mojeek engine build_payload method."""
    engine = Mojeek()

    # Test basic payload
    payload = engine.build_payload("test query", "us-en", "moderate", None, 1)
    assert payload["q"] == "test query"
    assert "safe" not in payload

    # Test with safesearch on
    payload = engine.build_payload("test query", "us-en", "on", None, 1)
    assert payload["safe"] == "1"

    # Test with page > 1
    payload = engine.build_payload("test query", "us-en", "moderate", None, 2)
    assert payload["s"] == "11"


def test_yahoo_extract_url() -> None:
    """Test Yahoo extract_url function."""
    url = "https://www.bing.com/aclick?ld=e1/RU=https://example.com/RS=^AD"
    extracted = extract_url(url)
    assert extracted == "https://example.com"


def test_yahoo_build_payload() -> None:
    """Test Yahoo engine build_payload method."""
    engine = Yahoo()

    # Test basic payload
    payload = engine.build_payload("test query", "us-en", "moderate", None, 1)
    assert payload["p"] == "test query"
    assert "b" not in payload

    # Test with page > 1
    payload = engine.build_payload("test query", "us-en", "moderate", None, 2)
    assert payload["b"] == "8"

    # Test with timelimit
    payload = engine.build_payload("test query", "us-en", "moderate", "d", 1)
    assert payload["btf"] == "d"


def test_yahoo_post_extract_results() -> None:
    """Test Yahoo engine post_extract_results method."""
    from ddgs.results import TextResult

    engine = Yahoo()

    # Mock results
    results = [
        TextResult(title="Test", href="https://example.com", body="Body"),
        TextResult(title="Bing", href="https://www.bing.com/aclick?ld=e1/RU=https://bing.com/RS=^AD", body="Body"),
        TextResult(title="RU", href="https://example.com/RU=test/RS=other", body="Body"),
    ]

    filtered = engine.post_extract_results(results)
    assert len(filtered) == 2
    assert filtered[0].href == "https://example.com"
    assert filtered[1].href == "test"
