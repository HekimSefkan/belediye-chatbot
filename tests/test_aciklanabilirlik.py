"""
"Bu cevabı neden verdim?" (açıklanabilirlik) özelliğinin testleri:
- matcher: ortak kelimeler ve TF-IDF ağırlıkları
- /api/chat: "explanation" alanı (cevap bulundu / bulunamadı / kapsam dışı / selamlama)
- arayüz: açılır bölümün JS ve CSS tarafı (varsayılan kapalı, tema değişkenleri)
"""

import os
import re

import pytest

from chatbot.matcher import EXPLAIN_WORD_LIMIT, FAQMatcher
from chatbot.preprocessor import display_words

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FAQS = [
    {"kategori": "Su", "departman": "Su Dairesi", "cevap": "Çevrim içi ödenir.",
     "soru": "Su faturamı nasıl ödeyebilirim?", "anahtar_kelimeler": "fatura ödeme su borcu"},
    {"kategori": "Ulaşım", "departman": "Ulaşım Dairesi", "cevap": "Uygulamadan bakın.",
     "soru": "Otobüs saatlerini nereden öğrenebilirim?", "anahtar_kelimeler": "otobüs hat sefer saat"},
    {"kategori": "Nikah", "departman": "Nikah Dairesi", "cevap": "Randevu alın.",
     "soru": "Nikah için hangi belgeler gerekli?", "anahtar_kelimeler": "evlilik belge randevu"},
]


@pytest.fixture
def small_matcher():
    matcher = FAQMatcher(threshold=0.35)
    matcher.fit(FAQS)
    return matcher


# ---------------------------------------------------------------------------
# preprocessor.display_words
# ---------------------------------------------------------------------------

def test_display_words_maps_stems_to_readable_words():
    words = display_words("Su faturamı nasıl ödeyebilirim?")
    # "nasıl" stopword'dür, kökler vatandaşın yazdığı (Türkçe karakterli) kelimeye çevrilir
    assert words == {"su": "su", "fatur": "faturamı", "odeye": "ödeyebilirim"}


def test_display_words_handles_empty_input():
    assert display_words("") == {}
    assert display_words(None) == {}


# ---------------------------------------------------------------------------
# matcher: eşleşmeyi sağlayan kelimeler
# ---------------------------------------------------------------------------

def test_match_returns_shared_words_with_weights(small_matcher):
    match = small_matcher.find_best_match("Su faturamı nasıl ödeyebilirim?")
    words = [item["word"] for item in match["keywords"]]

    assert match["found"] is True
    assert set(words) == {"fatura", "ödeyebilirim", "su"}
    assert all(item["weight"] > 0 for item in match["keywords"])


def test_keywords_are_sorted_by_weight_and_limited_to_three(small_matcher):
    match = small_matcher.find_best_match("su faturası ödeme borcu fatura su")
    weights = [item["weight"] for item in match["keywords"]]

    assert len(match["keywords"]) <= EXPLAIN_WORD_LIMIT == 3
    assert weights == sorted(weights, reverse=True)


def test_keyword_weights_add_up_to_the_similarity_score(small_matcher):
    """Kosinüs benzerliği ortak kelimelerin katkılarının toplamıdır; açıklama bununla tutarlı olmalı."""
    match = small_matcher.find_best_match("Su faturamı nasıl ödeyebilirim?")
    assert sum(item["weight"] for item in match["keywords"]) == pytest.approx(match["score"], abs=0.001)


def test_rarer_word_gets_higher_weight():
    """IDF: çok SSS'de geçen kelime ("fatura") az geçenden ("iskan") daha az belirleyicidir."""
    matcher = FAQMatcher(threshold=0.1)
    matcher.fit([
        {"kategori": "A", "departman": "D", "cevap": "c", "soru": "iskan fatura belgesi", "anahtar_kelimeler": ""},
        {"kategori": "B", "departman": "D", "cevap": "c", "soru": "su fatura ödeme", "anahtar_kelimeler": ""},
        {"kategori": "C", "departman": "D", "cevap": "c", "soru": "çöp fatura günü", "anahtar_kelimeler": ""},
    ])
    keywords = matcher.find_best_match("iskan fatura")["keywords"]

    assert [item["word"] for item in keywords] == ["iskan", "fatura"]
    assert keywords[0]["weight"] > keywords[1]["weight"]


def test_no_shared_words_gives_empty_keywords(small_matcher):
    match = small_matcher.find_best_match("xyzqq")
    assert match["keywords"] == []
    assert match["faq"] is None


def test_out_of_scope_match_reports_blocking_word(small_matcher):
    match = small_matcher.find_best_match("elektrik faturası çok yüksek geldi")
    assert match["out_of_scope"] is True
    assert match["out_of_scope_words"] == ["elektrik"]


def test_empty_matcher_does_not_break_keywords():
    matcher = FAQMatcher()
    matcher.fit([])
    match = matcher.find_best_match("herhangi bir şey")
    assert match["keywords"] == [] and match["out_of_scope_words"] == []


# ---------------------------------------------------------------------------
# /api/chat: explanation alanı
# ---------------------------------------------------------------------------

def chat(client, message):
    response = client.post("/api/chat", json={"message": message})
    assert response.status_code == 200
    return response.get_json()


def test_answer_has_explanation_with_question_score_and_words(client):
    data = chat(client, "Su faturamı nasıl ödeyebilirim?")
    info = data["explanation"]

    assert info["reason"] == "match"
    assert info["matched_question"] == "Su faturamı nasıl ödeyebilirim?"
    assert info["score"] == data["score"]
    assert info["score_percent"] == round(data["score"] * 100)
    assert info["threshold_percent"] == 35
    assert 1 <= len(info["keywords"]) <= 3
    assert info["show_bar"] is True
    # Sade Türkçe özet: eşleşen soru, yüzde ve belirleyici kelimeler
    assert "'Su faturamı nasıl ödeyebilirim?' sorusuyla" in info["text"]
    assert f"%{info['score_percent']} benzer buldum" in info["text"]
    assert "Belirleyici kelimeler: " in info["text"]
    assert "fatura" in info["text"]


def test_explanation_text_avoids_technical_jargon(client):
    for message in ["Su faturamı nasıl ödeyebilirim?", "sokak lambası yanmıyor", "doğalgaz faturası"]:
        text = chat(client, message)["explanation"]["text"].lower()
        for jargon in ("tf-idf", "tfidf", "kosinüs", "cosine", "vektör", "idf"):
            assert jargon not in text


def test_not_found_explains_closest_score_and_threshold(client):
    data = chat(client, "sokak lambası yanmıyor")
    info = data["explanation"]

    assert data["found"] is False
    assert info["reason"] == "below"
    assert info["score"] == data["score"]
    assert info["threshold"] == 0.35
    assert f"En yakın soru %{info['score_percent']} benzerlikti, eşik %35 olduğu için cevap vermedim." in info["text"]
    assert info["matched_question"] in info["text"]
    assert info["show_bar"] is True


def test_not_found_without_any_shared_word(client):
    info = chat(client, "xyzqq")["explanation"]
    assert info["reason"] == "no_match"
    assert info["matched_question"] is None
    assert info["show_bar"] is False
    assert info["text"]


def test_out_of_scope_explains_the_blocking_word(client):
    info = chat(client, "doğalgaz faturası çok yüksek geldi")["explanation"]
    assert info["reason"] == "out_of_scope"
    assert "doğalgaz" in info["text"]
    assert "görev alanı dışında" in info["text"]


def test_greeting_has_short_explanation_without_bar(client):
    info = chat(client, "merhaba")["explanation"]
    assert info["reason"] == "smalltalk"
    assert info["show_bar"] is False
    assert "selamlama" in info["text"]


def test_explanation_uses_configured_threshold(app, client):
    app.extensions["faq_matcher"].threshold = 0.9
    info = chat(client, "sokak lambası yanmıyor")["explanation"]
    assert info["threshold_percent"] == 90
    assert "eşik %90" in info["text"]


def test_every_reply_type_carries_an_explanation(client):
    for message in ["merhaba", "teşekkürler", "Su faturamı nasıl ödeyebilirim?",
                    "sokak lambası yanmıyor", "elektrik kesintisi", "xyzqq"]:
        info = chat(client, message)["explanation"]
        assert info and info["text"], message


# ---------------------------------------------------------------------------
# Arayüz: JS ve CSS (tarayıcı gerektirmeyen denetimler)
# ---------------------------------------------------------------------------

@pytest.fixture
def chat_js(client):
    return client.get("/static/js/chat.js").get_data(as_text=True)


@pytest.fixture
def style_css(client):
    return client.get("/static/css/style.css").get_data(as_text=True)


def test_chat_script_renders_explanation_section(chat_js):
    assert "Bu cevabı neden verdim?" in chat_js
    assert "data.explanation" in chat_js
    # Bölüm native <details> ile yapılır: varsayılan KAPALI, "open" hiç atanmaz
    assert 'el("details", "why")' in chat_js
    assert re.search(r"details\.open\s*=\s*true", chat_js) is None
    assert ".open = true" not in chat_js
    # Skor çubuğu ve eşik çizgisi
    assert "why__fill" in chat_js and "why__tick" in chat_js


def test_explanation_texts_are_written_with_textcontent(chat_js):
    """Açıklama SSS sorusunu içerir (admin yazar); innerHTML ile yazılırsa XSS riski doğar."""
    assert "innerHTML" not in chat_js.replace("innerHTML ile değil", "")


def _css_rules(css, prefix):
    """Verilen önekle başlayan seçicilerin kurallarını (gövde dahil) toplar."""
    return [block for block in re.findall(r"[^{}]+\{[^{}]*\}", css) if block.strip().startswith(prefix)]


def test_explanation_css_exists_and_uses_only_design_tokens(style_css):
    rules = _css_rules(style_css, ".why")
    assert rules, "açıklama bölümü için CSS bulunamadı"
    joined = "\n".join(rules)

    assert "var(--color-" in joined
    # Sabit renk kodu yok (tokens.css dışında renk yazılmaz)
    assert re.search(r"#[0-9a-fA-F]{3,8}\b", joined) is None
    assert re.search(r"\b(rgb|rgba|hsl|hsla)\(", joined) is None


def test_explanation_css_has_light_and_dark_safe_colors(style_css):
    """Kullanılan her renk değişkeni hem açık hem koyu temada tanımlı olmalı."""
    tokens = open(os.path.join(PROJECT_ROOT, "static", "css", "tokens.css"), encoding="utf-8").read()
    light = tokens.split(':root[data-theme="dark"]')[0]
    dark = tokens.split(':root[data-theme="dark"]')[1].split("@media")[0]

    used = set(re.findall(r"var\((--color-[a-z0-9-]+)\)", "\n".join(_css_rules(style_css, ".why"))))
    assert used
    for name in used:
        assert f"{name}:" in light, f"{name} açık temada tanımlı değil"
        assert f"{name}:" in dark, f"{name} koyu temada tanımlı değil"
