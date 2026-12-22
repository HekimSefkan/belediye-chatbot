"""
Cevap geri bildirimi (başparmak yukarı/aşağı) testleri:
- veritabanı: memnuniyet sütunu, eski veritabanını bozmadan ALTER TABLE ile ekleme
- /api/chat -> mesaj_id, /api/geri-bildirim -> oy kaydı (mesaj başına bir kez)
- admin istatistik sayfası: memnuniyet kartı ve "olumsuz oy alan son 10 cevap" tablosu
- sohbet arayüzü: oylama satırı (JS + CSS)
"""

import os
import re
import sqlite3

import pytest

from database.db import connect, init_db
from tests.conftest import TEST_ADMIN_PASSWORD, TEST_ADMIN_USERNAME

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def query_one(app, sql, params=()):
    conn = connect(app.config["DATABASE_PATH"])
    try:
        return conn.execute(sql, params).fetchone()
    finally:
        conn.close()


def chat(client, message):
    return client.post("/api/chat", json={"message": message}).get_json()


def vote(client, message_id, value):
    return client.post("/api/geri-bildirim", json={"mesaj_id": message_id, "memnuniyet": value})


def chat_log_columns(db_path):
    conn = sqlite3.connect(db_path)
    try:
        return {row[1]: row for row in conn.execute("PRAGMA table_info(chat_log)")}
    finally:
        conn.close()


# ---------------------------------------------------------------------------
# Veritabanı: sütun ve geçiş (migration)
# ---------------------------------------------------------------------------

def test_new_database_has_feedback_columns(app):
    columns = chat_log_columns(app.config["DATABASE_PATH"])
    assert "memnuniyet" in columns and "faq_id" in columns
    # memnuniyet varsayılan olarak NULL (oy yok); SQLite bunu "NULL" metni olarak raporlar
    assert columns["memnuniyet"][4] in (None, "NULL")


OLD_CHAT_LOG_SCHEMA = """
CREATE TABLE chat_log (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    kullanici_mesaji TEXT NOT NULL,
    bot_cevabi       TEXT NOT NULL,
    benzerlik_skoru  REAL NOT NULL DEFAULT 0,
    cevap_bulundu_mu INTEGER NOT NULL DEFAULT 0,
    kategori         TEXT DEFAULT NULL,
    tarih            TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);
"""


def make_old_database(path):
    """Bu özellikten ÖNCEKİ şemaya sahip, içinde sohbet kaydı olan bir veritabanı hazırlar."""
    conn = sqlite3.connect(path)
    conn.executescript(OLD_CHAT_LOG_SCHEMA)
    conn.execute(
        "INSERT INTO chat_log (kullanici_mesaji, bot_cevabi, benzerlik_skoru, cevap_bulundu_mu, kategori) "
        "VALUES ('eski soru', 'eski cevap', 0.8, 1, 'Zabıta')"
    )
    conn.commit()
    conn.close()


def test_old_database_gets_column_without_losing_data(app, tmp_path):
    old_path = str(tmp_path / "eski.db")
    make_old_database(old_path)
    assert "memnuniyet" not in chat_log_columns(old_path)

    init_db({**app.config, "DATABASE_PATH": old_path})

    assert "memnuniyet" in chat_log_columns(old_path)
    conn = sqlite3.connect(old_path)
    row = conn.execute(
        "SELECT kullanici_mesaji, bot_cevabi, benzerlik_skoru, kategori, memnuniyet FROM chat_log"
    ).fetchall()
    conn.close()
    # Eski kayıt aynen duruyor; yeni sütun NULL (oy yok)
    assert row == [("eski soru", "eski cevap", 0.8, "Zabıta", None)]


def test_migration_is_idempotent(app, tmp_path):
    old_path = str(tmp_path / "eski.db")
    make_old_database(old_path)
    config = {**app.config, "DATABASE_PATH": old_path}

    init_db(config)
    init_db(config)   # ikinci açılışta "duplicate column" hatası vermemeli

    assert list(chat_log_columns(old_path)).count("memnuniyet") == 1


def test_old_database_works_end_to_end_after_migration(app, tmp_path):
    """Eski veritabanıyla açılan uygulama sohbet kaydeder ve oy alabilir."""
    from app import create_app

    old_path = str(tmp_path / "eski.db")
    make_old_database(old_path)
    old_app = create_app({
        "TESTING": True, "DATABASE_PATH": old_path, "SECRET_KEY": "x",
        "ADMIN_USERNAME": TEST_ADMIN_USERNAME, "ADMIN_PASSWORD": TEST_ADMIN_PASSWORD,
    })
    client = old_app.test_client()

    reply = chat(client, "otobüs saatleri")
    assert vote(client, reply["mesaj_id"], 1).status_code == 200
    assert query_one(old_app, "SELECT memnuniyet FROM chat_log WHERE id = ?", (reply["mesaj_id"],))["memnuniyet"] == 1


def test_memnuniyet_column_rejects_values_other_than_0_and_1(app):
    conn = connect(app.config["DATABASE_PATH"])
    conn.execute(
        "INSERT INTO chat_log (kullanici_mesaji, bot_cevabi) VALUES ('a', 'b')"
    )
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute("UPDATE chat_log SET memnuniyet = 5")
    conn.close()


# ---------------------------------------------------------------------------
# /api/chat ve /api/geri-bildirim
# ---------------------------------------------------------------------------

def test_chat_returns_message_id_and_logs_the_source_faq(app, client):
    reply = chat(client, "Su faturamı nasıl ödeyebilirim?")
    row = query_one(app, "SELECT * FROM chat_log WHERE id = ?", (reply["mesaj_id"],))

    assert row["kullanici_mesaji"] == "Su faturamı nasıl ödeyebilirim?"
    assert row["memnuniyet"] is None
    faq = query_one(app, "SELECT soru FROM faq WHERE id = ?", (row["faq_id"],))
    assert faq["soru"] == reply["matched_question"]
    # faq_id sadece sunucu içindir, vatandaşa dönen cevapta yer almaz
    assert "faq_id" not in reply


def test_unanswered_chat_has_no_faq_id(app, client):
    reply = chat(client, "sokak lambası yanmıyor")
    assert query_one(app, "SELECT faq_id FROM chat_log WHERE id = ?", (reply["mesaj_id"],))["faq_id"] is None


@pytest.mark.parametrize("value", [1, 0])
def test_feedback_is_saved(app, client, value):
    message_id = chat(client, "otobüs saatleri")["mesaj_id"]

    response = vote(client, message_id, value)

    assert response.status_code == 200
    assert response.get_json() == {"success": True}
    assert query_one(app, "SELECT memnuniyet FROM chat_log WHERE id = ?", (message_id,))["memnuniyet"] == value


def test_a_message_can_be_voted_only_once(app, client):
    message_id = chat(client, "otobüs saatleri")["mesaj_id"]
    assert vote(client, message_id, 1).status_code == 200

    second = vote(client, message_id, 0)

    assert second.status_code == 409
    assert "zaten oy" in second.get_json()["error"]
    # İlk oy korunur, ikinci oy onu değiştiremez
    assert query_one(app, "SELECT memnuniyet FROM chat_log WHERE id = ?", (message_id,))["memnuniyet"] == 1


def test_voting_one_message_does_not_affect_others(app, client):
    first = chat(client, "otobüs saatleri")["mesaj_id"]
    second = chat(client, "çöp ne zaman toplanıyor")["mesaj_id"]
    vote(client, first, 0)

    assert query_one(app, "SELECT memnuniyet FROM chat_log WHERE id = ?", (second,))["memnuniyet"] is None


def test_feedback_for_unknown_message_is_404(client):
    assert vote(client, 99999, 1).status_code == 404


@pytest.mark.parametrize("payload", [
    {},
    {"mesaj_id": 1},
    {"memnuniyet": 1},
    {"mesaj_id": "1", "memnuniyet": 1},
    {"mesaj_id": 1.5, "memnuniyet": 1},
    {"mesaj_id": True, "memnuniyet": 1},
    {"mesaj_id": 0, "memnuniyet": 1},
    {"mesaj_id": -3, "memnuniyet": 1},
    {"mesaj_id": [1], "memnuniyet": 1},
    {"mesaj_id": 1, "memnuniyet": 2},
    {"mesaj_id": 1, "memnuniyet": -1},
    {"mesaj_id": 1, "memnuniyet": "1"},
    {"mesaj_id": 1, "memnuniyet": True},
    {"mesaj_id": 1, "memnuniyet": None},
    {"mesaj_id": 1, "memnuniyet": 1.0},
])
def test_invalid_feedback_is_rejected(app, client, payload):
    message_id = chat(client, "otobüs saatleri")["mesaj_id"]
    assert message_id == 1

    response = client.post("/api/geri-bildirim", json=payload)

    assert response.status_code == 400
    assert response.get_json()["error"]
    assert query_one(app, "SELECT memnuniyet FROM chat_log WHERE id = 1")["memnuniyet"] is None


def test_feedback_rejects_non_json_bodies(client):
    chat(client, "otobüs saatleri")
    assert client.post("/api/geri-bildirim", data="duz metin").status_code == 400
    assert client.post("/api/geri-bildirim", json=[1, 1]).status_code == 400


def test_feedback_only_accepts_post(client):
    assert client.get("/api/geri-bildirim").status_code == 405


def test_sql_injection_in_feedback_fields_is_harmless(app, client):
    chat(client, "otobüs saatleri")
    response = client.post("/api/geri-bildirim", json={"mesaj_id": "1; DROP TABLE chat_log", "memnuniyet": 1})
    assert response.status_code == 400
    assert query_one(app, "SELECT COUNT(*) AS n FROM chat_log")["n"] == 1


# ---------------------------------------------------------------------------
# Admin istatistik sayfası
# ---------------------------------------------------------------------------

def stats_html(client):
    response = client.get("/admin/istatistik")
    assert response.status_code == 200
    return response.get_data(as_text=True)


def test_statistics_without_votes(admin_client):
    client, _ = admin_client
    chat(client, "otobüs saatleri")
    html = stats_html(client)

    assert "Memnuniyet oranı" in html
    assert "Henüz oy verilmedi" in html
    assert "Olumsuz oy alan son 10 cevap" in html
    assert "Olumsuz oy alan cevap yok." in html


def test_satisfaction_rate_card(admin_client):
    client, _ = admin_client
    ids = [chat(client, "otobüs saatleri")["mesaj_id"] for _ in range(4)]
    for message_id, value in zip(ids, [1, 1, 1, 0]):
        vote(client, message_id, value)
    chat(client, "çöp ne zaman toplanıyor")   # oy verilmemiş mesaj oranı etkilemez

    html = stats_html(client)

    assert "%75.0" in html
    assert "3 olumlu, 1 olumsuz oy" in html
    assert "stat-card--success" in html


def test_low_satisfaction_uses_warning_card(admin_client):
    client, _ = admin_client
    ids = [chat(client, "otobüs saatleri")["mesaj_id"] for _ in range(3)]
    for message_id, value in zip(ids, [1, 0, 0]):
        vote(client, message_id, value)

    html = stats_html(client)
    card = html.split("Memnuniyet oranı")[0].rsplit('<div class="stat-card', 1)[1]

    assert "stat-card--warn" in card
    assert "%33.3" in html


def test_negative_feedback_table_links_to_faq_edit_screen(app, admin_client):
    client, _ = admin_client
    reply = chat(client, "Su faturamı nasıl ödeyebilirim?")
    vote(client, reply["mesaj_id"], 0)
    faq_id = query_one(app, "SELECT faq_id FROM chat_log WHERE id = ?", (reply["mesaj_id"],))["faq_id"]

    html = stats_html(client)

    assert "Su faturamı nasıl ödeyebilirim?" in html.split("Olumsuz oy alan son 10 cevap")[1]
    assert f'href="/admin/sss/{faq_id}/duzenle"' in html
    # Linkin gittiği ekran gerçekten açılıyor
    assert client.get(f"/admin/sss/{faq_id}/duzenle").status_code == 200


def test_negative_feedback_table_lists_only_negative_votes(admin_client):
    client, _ = admin_client
    positive = chat(client, "otobüs saatleri")["mesaj_id"]
    negative = chat(client, "çöp ne zaman toplanıyor")["mesaj_id"]
    chat(client, "nikah için hangi belgeler gerekli")   # oy yok
    vote(client, positive, 1)
    vote(client, negative, 0)

    table = stats_html(client).split("Olumsuz oy alan son 10 cevap")[1]

    assert "çöp ne zaman toplanıyor" in table
    assert "otobüs saatleri" not in table
    assert "nikah için hangi belgeler gerekli" not in table


def test_negative_feedback_table_shows_latest_ten_newest_first(admin_client):
    client, _ = admin_client
    for number in range(12):
        reply = chat(client, f"sokak lambası yanmıyor {number}")
        vote(client, reply["mesaj_id"], 0)

    table = stats_html(client).split("Olumsuz oy alan son 10 cevap")[1]

    assert table.count("<tr>") == 1 + 10                # başlık satırı + 10 kayıt
    assert "yanmıyor 11" in table and "yanmıyor 2<" in table
    assert "yanmıyor 1<" not in table and "yanmıyor 0<" not in table
    assert table.index("yanmıyor 11") < table.index("yanmıyor 10")


def test_unanswered_negative_feedback_links_to_new_faq_form(admin_client):
    client, _ = admin_client
    reply = chat(client, "sokak lambası yanmıyor")
    vote(client, reply["mesaj_id"], 0)

    html = stats_html(client)

    assert "SSS olarak ekle" in html.split("Olumsuz oy alan son 10 cevap")[1]
    assert "/admin/sss/yeni?soru=" in html


def test_negative_feedback_for_deleted_faq_falls_back_to_add_link(app, admin_client):
    client, token = admin_client
    reply = chat(client, "Su faturamı nasıl ödeyebilirim?")
    vote(client, reply["mesaj_id"], 0)
    faq_id = query_one(app, "SELECT faq_id FROM chat_log WHERE id = ?", (reply["mesaj_id"],))["faq_id"]
    client.post(f"/admin/sss/{faq_id}/sil", data={"csrf_token": token})

    html = stats_html(client)
    table = html.split("Olumsuz oy alan son 10 cevap")[1]

    assert f"/admin/sss/{faq_id}/duzenle" not in table
    assert "SSS olarak ekle" in table


def test_negative_feedback_table_escapes_html(admin_client):
    client, _ = admin_client
    reply = chat(client, "<script>alert(1)</script> sokak lambası")
    vote(client, reply["mesaj_id"], 0)

    table = stats_html(client).split("Olumsuz oy alan son 10 cevap")[1]

    assert "<script>alert(1)" not in table
    assert "&lt;script&gt;" in table


def test_statistics_page_still_requires_login(client):
    assert client.get("/admin/istatistik").status_code == 302


# ---------------------------------------------------------------------------
# Sohbet arayüzü (tarayıcı gerektirmeyen denetimler)
# ---------------------------------------------------------------------------

@pytest.fixture
def chat_js(client):
    return client.get("/static/js/chat.js").get_data(as_text=True)


@pytest.fixture
def style_css(client):
    return client.get("/static/css/style.css").get_data(as_text=True)


def test_chat_script_has_feedback_row(chat_js):
    assert "Bu cevap işinize yaradı mı?" in chat_js
    assert "/api/geri-bildirim" in chat_js
    assert "mesaj_id: messageId" in chat_js and "memnuniyet: vote" in chat_js
    # İki buton: yukarı = 1, aşağı = 0; erişilebilir adları var
    assert 'makeButton(1, "Evet, işime yaradı")' in chat_js
    assert 'makeButton(0, "Hayır, işime yaramadı")' in chat_js
    # Oydan sonra butonların yerine teşekkür yazılır
    assert "Teşekkürler" in chat_js and "group.replaceWith" in chat_js


def test_feedback_buttons_are_locked_while_sending_to_prevent_double_votes(chat_js):
    send = chat_js.split("async function submitVote")[1].split("return row;")[0]
    # İstekten ÖNCE devre dışı bırakılır; hata olursa tekrar açılır
    assert send.index("disabled = true") < send.index("postJSON")
    assert "disabled = false" in send


def test_greetings_are_not_rated(chat_js):
    guard = re.search(r"if \(data\.mesaj_id[^)]*\)", chat_js).group(0)
    assert '"greeting"' in guard and '"thanks"' in guard


def test_feedback_css_uses_only_design_tokens(style_css):
    rules = [b for b in re.findall(r"[^{}]+\{[^{}]*\}", style_css) if b.strip().startswith(".feedback")]
    joined = "\n".join(rules)

    assert rules and "var(--color-" in joined
    assert re.search(r"#[0-9a-fA-F]{3,8}\b", joined) is None
    assert re.search(r"\b(rgb|rgba|hsl|hsla)\(", joined) is None

    tokens = open(os.path.join(PROJECT_ROOT, "static", "css", "tokens.css"), encoding="utf-8").read()
    light = tokens.split(':root[data-theme="dark"]')[0]
    dark = tokens.split(':root[data-theme="dark"]')[1].split("@media")[0]
    for name in set(re.findall(r"var\((--color-[a-z0-9-]+)\)", joined)):
        assert f"{name}:" in light and f"{name}:" in dark, name


def test_admin_stylesheet_additions_use_only_design_tokens(client):
    css = client.get("/static/css/admin.css").get_data(as_text=True)
    rules = [b for b in re.findall(r"[^{}]+\{[^{}]*\}", css) if "cell-sub" in b.split("{")[0]]
    assert rules
    assert re.search(r"#[0-9a-fA-F]{3,8}\b", "\n".join(rules)) is None
