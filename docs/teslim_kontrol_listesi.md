# Teslim Kontrol Listesi

> Bu proje bir staj çalışmasıdır. İçerdiği tüm veriler kurgusal demo verisidir, kurumun resmi verisi değildir.

Teslimden önce maddeleri sırayla uygula ve kutuları işaretle (`[ ]` → `[x]`).

## Uygulama

- [ ] **1. Temiz başlangıç:** Açık `basla.bat` penceresini kapat → `sifirla.bat` → `E` + Enter → *“Veritabanı yeniden oluşturuldu”* mesajı görünüyor.
- [ ] **2. Uygulama açılıyor:** `basla.bat` → konsolda `Sunucu: waitress` yazıyor, tarayıcı http://127.0.0.1:5000 adresinde açılıyor, sekmede sohbet balonu simgesi var.
- [ ] **3. Konsol temiz:** Sayfalar açılınca konsolda `404` veya *development server* uyarısı yok.
- [ ] **4. Testler geçiyor:** `testleri_calistir.bat` → *“189 passed”* ve *“TÜM TESTLER BAŞARIYLA GEÇTİ.”*
- [ ] **5. Admin girişi çalışıyor:** http://127.0.0.1:5000/admin → `admin` / `admin123` → İstatistikler sayfası ve grafikler açılıyor (varsayılan şifre uyarısı normaldir).
- [ ] **5a. Tema düğmesi:** Ana sayfada ve admin panelinde sağ üstteki ay/güneş düğmesi açık ↔ koyu temayı değiştiriyor; sayfa yenilenince seçim korunuyor.

## Demo provası ([12 adımlık demo akışı](test_senaryolari.md#3-demo-akışı-12-adım-4-dakika) · [sunum taslağı](sunum_taslagi.md), Slayt 8)

- [ ] **6. Sohbet:** `çöpler hangi gün toplanıyor` → cevap ve ilgili birim; `faturami nerden oderim` → su faturası cevabı.
- [ ] **7. Kapsam dışı ve cevapsız soru:** `elektrik faturamı nasıl öderim` → *“hizmet alanı dışında”*; `sokak lambası yanmıyor` → Beyaz Masa + **Evet, talep oluştur**.
- [ ] **8. Talep formu:** Açıklamayı boş bırakıp **Gönder** → kırmızı hata ve özet görünüyor; doldurup gönder → talep numarası. Formun altında aydınlatma notu var.
- [ ] **9. Açıklama ve geri bildirim:** Bir cevabın altında **“Bu cevabı neden verdim?”** açılıyor (benzerlik yüzdesi ve eşik çubuğu görünüyor); başparmak yukarı tıklanınca yerinde **“Teşekkürler”** yazıyor.
- [ ] **10. Admin akışı:** Talepler → durumu *İşlemde* seç → **Kaydet**; İstatistikler → **memnuniyet oranı** kartı dolu ve **olumsuz oy alan cevaplar** tablosu görünüyor; *sokak lambası yanmıyor* → **SSS olarak ekle** → kaydet → sohbette aynı soru artık cevaplanıyor.
- [ ] **11. Demo sonrası:** Uygulamayı kapat, `sifirla.bat` ile demo verisini temizle (sunumda tekrar göstereceksen).

## GitHub ve teslim dosyaları

- [ ] **12. GitHub güncel:** Proje klasöründe `git status` → *“nothing to commit, working tree clean”* ve *“up to date with 'origin/main'”*; https://github.com/HekimSefkan/belediye-chatbot sayfası açılıyor ve README'deki ekran görüntüleri görünüyor.
- [ ] **13. Rapor:** [staj_raporu_taslagi.md](staj_raporu_taslagi.md) içindeki `[köşeli parantezli]` yerler (kurum adı, tarihler, gözlemler, kazanımlar) dolduruldu; ekran görüntüleri [ekran_goruntuleri/](ekran_goruntuleri/) klasöründen eklendi.
- [ ] **14. Sunum:** [sunum_taslagi.md](sunum_taslagi.md)'ye göre slaytlar hazır; yedek slayttaki ekran görüntüleri eklendi; [savunma_sorulari.md](savunma_sorulari.md) okundu.
- [ ] **15. Teslim edilecekler:** (1) Staj raporu, (2) sunum dosyası, (3) GitHub bağlantısı. Kaynak kod ZIP olarak istenirse GitHub'da **Code → Download ZIP** (içinde `venv`, `.env`, veritabanı ve `instance/` klasörü **olmamalı**).
- [ ] **16. Son bakış:** Sunumu yapacağın bilgisayarda madde 1–5a'yı bir kez daha uygula (internet bağlantısı gerekmez).
