# Sunum Taslağı – Belediye Chatbot

> Bu proje bir staj çalışmasıdır. İçerdiği tüm veriler kurgusal demo verisidir, kurumun resmi verisi değildir.

**Toplam süre:** yaklaşık 10–12 dakika sunum + 3–4 dakika canlı demo
**Slayt sayısı:** 10

**Sunumdan önce hazırlık:**
1. `sifirla.bat` dosyasını çalıştır (temiz veritabanı).
2. `basla.bat` dosyasını çalıştır, tarayıcıda ana sayfayı ve ikinci bir sekmede `/admin` giriş sayfasını aç.
3. İnternet bağlantısı gerekmez. Sunum bilgisayarında Python kurulu değilse `basla.bat` kurulum ister, bu yüzden **kendi bilgisayarını** kullan.

---

## Slayt 1 – Kapak

**Ekranda:**
- Belediye Chatbot – Belediye Vatandaş Hizmetleri Chatbotu
- Belediye Bilgi İşlem Dairesi Başkanlığı
- Zorunlu Yaz Stajı Bitirme Projesi
- `[Adın Soyadın]` · `[Bölüm / Sınıf]` · `[Tarih]`
- *Not: Projedeki tüm veriler kurgusal demo verisidir.*
- Arka plan görseli önerisi:

![Ana sayfa](ekran_goruntuleri/01_ana_sayfa.png)

**Konuşma notu:**
> “Merhaba, ben [ad]. Stajımı bir belediyenin Bilgi İşlem Dairesi'nde yaptım. Bugün staj süresince geliştirdiğim Belediye Chatbot projesini anlatacağım. Başlamadan belirteyim: Projede kullandığım soru-cevapların hepsi kurgusal, gerçek belediye verisi değil.”

---

## Slayt 2 – Problem

**Ekranda:**
- Belediyeye her gün aynı sorular geliyor:
  - “Su faturamı nasıl öderim?”
  - “Çöpler hangi gün toplanıyor?”
  - “Nikah için hangi belgeler lazım?”
- Sonuç: Çağrı merkezi yükü, mesai dışında bilgiye ulaşamama, yanlış birime başvurma

**Konuşma notu:**
> “Belediyeler telefonla, Beyaz Masa'dan ve CİMER'den çok sayıda soru alıyor. Bunların önemli bir kısmının cevabı hep aynı. Personel bu soruları tek tek cevaplıyor, vatandaş da mesai dışında bilgiye ulaşamıyor. Ayrıca vatandaş çoğu zaman hangi birime gitmesi gerektiğini bilmiyor.”

---

## Slayt 3 – Amaç ve Kısıtlar

**Ekranda:**

| Amaç | Kısıt |
|---|---|
| Sık soruları 7/24 otomatik yanıtlamak | Ücretli API yok |
| Cevap yoksa doğru birime yönlendirmek | İnternet olmadan çalışmalı |
| Talep/şikayet kaydı almak | Tek stajyer, 20 iş günü |
| Personelin bilgi tabanını kolayca güncellemesi | Kod anlaşılır ve savunulabilir olmalı |

**Konuşma notu:**
> “Amacım bu tekrarlayan soruları otomatik yanıtlayan bir sistem yapmaktı. Ama bazı kısıtlarım vardı: Kurum ağında internet kısıtlı olabileceği için sistem offline çalışmalıydı, ücretli bir yapay zeka servisi kullanılmamalıydı ve 20 iş gününde tek başıma bitirebilmeliydim. Bu kısıtlar teknoloji seçimimi doğrudan belirledi.”

---

## Slayt 4 – Kullanılan Teknolojiler

**Ekranda:** (logolar veya ikonlarla)
- **Backend:** Python + Flask · **Sunucu:** waitress
- **Veritabanı:** SQLite
- **Doğal dil eşleştirme:** scikit-learn (TF-IDF + cosine similarity)
- **Arayüz:** HTML, CSS, JavaScript (framework yok) · **Tasarım sistemi:** CSS değişkenleri, açık/koyu tema
- **Grafikler:** Chart.js (yerel dosya)
- **Test:** pytest · **Sürüm kontrolü:** Git / GitHub

**Konuşma notu:**
> “Backend için hafif ve öğrenmesi kolay olduğu için Flask'ı seçtim. Veritabanı olarak kurulum gerektirmeyen SQLite'ı kullandım. Chatbotun beyni scikit-learn kütüphanesindeki TF-IDF yöntemi. Arayüzde hiçbir framework kullanmadım; her satırı açıklayabilmek istedim. Bunun yerine tüm renkleri ve ölçüleri tek bir CSS değişkeni dosyasında topladım; açık ve koyu tema bu sayede tek dosyadan geliyor. Grafik kütüphanesini bile internetten değil projenin içinden yüklüyorum.”

---

## Slayt 5 – Sistem Mimarisi

**Ekranda:** `docs/mimari_diyagram.md` → “Genel yapı” diyagramı (Tarayıcı → Flask → Chatbot modülü → SQLite)

**Konuşma notu:**
> “Sistem üç katmandan oluşuyor. Vatandaş ve yönetici tarayıcıdan bağlanıyor. Flask sunucusu istekleri karşılıyor. Vatandaşın mesajı chatbot modülüne gidiyor; bu modül metni temizliyor, SSS'lerle karşılaştırıyor ve cevabı üretiyor. Tüm SSS'ler, talepler ve sohbet geçmişi SQLite veritabanında tutuluyor. Model uygulama açılırken bir kez eğitiliyor. Yönetici yeni bir soru eklediğinde otomatik yeniden eğitiliyor.”

---

## Slayt 6 – Chatbot Nasıl Düşünüyor?

**Ekranda:**
```
"Su faturamı nasıl ödeyebilirim?"
   ↓ 1. Temizleme   → küçük harf, ç→c, noktalama, "nasıl" atılır
   ↓ 2. Kök bulma   → faturamı → fatur   (ilk 5 harf)
"su fatur odeye"
   ↓ 3. TF-IDF      → kelimelere önem puanı
   ↓ 4. Benzerlik   → 70 SSS ile karşılaştır
En yakın: "Su faturamı nasıl ödeyebilirim?"  skor: 0.66
   ↓ 5. Skor ≥ 0.35 → cevabı göster
```

Sonucun ekrandaki hâli (cevap + ilgili birim):

![Sohbette başarılı cevap](ekran_goruntuleri/02_sohbet_cevap.png)

**Ve chatbot bu kararı vatandaşa açıklıyor.** Cevabın altındaki *“Bu cevabı neden verdim?”* bağlantısı varsayılan olarak kapalıdır; açılınca benzerlik yüzdesini, belirleyici kelimeleri ve eşiği gösterir. Cevap veremediğinde de *“en yakın soru %26 benzerlikti, eşik %35”* der.

| Cevap bulundu | Cevap bulunamadı |
|---|---|
| ![Açıklama bölümü açık](ekran_goruntuleri/11_aciklama_acik.png) | ![Eşik açıklaması](ekran_goruntuleri/12_aciklama_cevap_yok.png) |

**Konuşma notu:**
> “Chatbotun nasıl çalıştığını bir örnekle anlatayım. Önce mesajı temizliyorum: küçük harfe çeviriyorum, Türkçe karakterleri sadeleştiriyorum, ‘nasıl’ gibi anlam taşımayan kelimeleri atıyorum. Türkçe eklemeli bir dil olduğu için ‘faturamı’ ile ‘faturası’nın aynı kelime olduğunu anlaması gerekiyor; bunun için kelimenin ilk 5 harfini alıyorum. Sonra TF-IDF ile her kelimeye bir önem puanı veriyorum: ‘iskan’ gibi nadir kelimeler önemli, ‘belediye’ gibi her yerde geçenler önemsiz. Son olarak mesajı 70 soruyla karşılaştırıp en benzerini buluyorum. Skor 0.35'in üzerindeyse cevabı gösteriyorum, altındaysa vatandaşı ilgili birime yönlendirip talep oluşturmayı teklif ediyorum. Bu kararı gizli tutmuyorum: cevabın altında ‘Bu cevabı neden verdim?’ diye bir bölüm var. Açınca hangi soruyla yüzde kaç benzeştiğini ve hangi kelimelerin belirleyici olduğunu görüyorsunuz. Bence bir kamu kurumunda bu önemli: vatandaş sadece cevabı değil, cevabın nereden geldiğini de görebilmeli.”

---

## Slayt 7 – Veritabanı ve Admin Paneli

**Ekranda:**
- Sol: 4 tablo (faq, talep_sikayet, chat_log, admin)
- Sağ: Admin paneli ekran görüntüsü (istatistik grafikleri)
- Öne çıkan özellikler:
  - **Cevaplanamayan soru → “SSS olarak ekle” → chatbot artık cevaplıyor**
  - **Olumsuz oy alan cevap → “SSS'yi düzenle” → cevap düzeliyor**

![Admin istatistik grafikleri](ekran_goruntuleri/10_admin_istatistik.png)

| SSS yönetimi | Talep / şikayetler |
|---|---|
| ![Admin SSS listesi](ekran_goruntuleri/08_admin_sss_listesi.png) | ![Admin talepler listesi](ekran_goruntuleri/09_admin_talepler.png) |

Vatandaşın oyları iki yerde görünür: **memnuniyet oranı kartı** ve **olumsuz oy alan cevaplar** tablosu.

![Memnuniyet oranı kartı](ekran_goruntuleri/14_admin_memnuniyet_karti.png)

![Olumsuz oy alan cevaplar](ekran_goruntuleri/15_admin_olumsuz_oylar.png)

**Konuşma notu:**
> “Veritabanında dört tablo var: soru-cevaplar, talepler, sohbet geçmişi ve yönetici hesabı. Admin panelinde personel soruları ekleyip düzenleyebiliyor, talepleri takip edebiliyor ve grafiklerle hangi konuların en çok sorulduğunu görebiliyor. En sevdiğim özellik şu: Chatbot bir soruya cevap veremezse bu soru panelde listeleniyor. Personel tek tıkla bunu SSS'ye ekliyor ve chatbot bir sonraki sefere cevap verebiliyor. Aynı şey yanlış cevaplar için de geçerli: vatandaş bir cevaba başparmak aşağı verdiğinde o cevap panelde ayrı bir tabloda listeleniyor ve personel tek tıkla ilgili soruyu düzeltmeye gidiyor. Yani sistem kullanıldıkça gelişiyor.”

---

## Slayt 8 – CANLI DEMO

**Ekranda:** “Canlı Demo” başlığı (tarayıcıya geç)

**Demo akışı (12 adım, 3–4 dakika).** Her adımda ne yazılacağı ve ne görüleceği:
[docs/test_senaryolari.md → “3. Demo akışı”](test_senaryolari.md#3-demo-akışı-12-adım-4-dakika). Özeti:

1. Balona tıkla → karşılama ve konu butonları
2. `çöpler hangi gün toplanıyor` → cevap ve ilgili birim
3. **“Bu cevabı neden verdim?”** → %57 benzerlik, belirleyici kelimeler, eşik çubuğu
4. 👍 → *“Teşekkürler”*
5. `faturami nerden oderim` → *“Türkçe karakter kullanmasam da anlıyor”*
6. `elektrik faturamı nasıl öderim` → *“Kapsam dışı konuları tanıyor, su faturası cevabı vermiyor”*
7. `sokak lambası yanmıyor` → cevap yok; açıklamada *“%26, eşik %35”*; 👎 ver
8. **Evet, talep oluştur** → boş gönder (hatalar) → doldur → talep numarası
9. **Ay düğmesi** → koyu tema; sayfayı yenile → seçim korunuyor
10. Admin sekmesi → giriş → **İstatistikler**: 5 kart, **memnuniyet oranı**, 3 grafik
11. Sayfa sonu → **olumsuz oy alan cevaplar** tablosunda az önceki 👎
12. **SSS olarak ekle** → kaydet → sohbette aynı soruyu sor → **artık cevap veriyor**

(Zaman kalırsa tarayıcıyı daraltarak mobil görünümü göster.)

**Konuşma notu:**
> “Şimdi sistemi canlı göstereyim…” *(Her adımda ne olduğunu kısaca söyle. Bir şey ters giderse sakin kal: “Bu da sınırlılıklardan birine iyi bir örnek” diyebilirsin.)*

**Yedek slayt (demo çalışmazsa bu görüntülerle anlat):**

| 1. Cevap bulunamadı + talep teklifi | 2. Doldurulmuş talep formu ve aydınlatma notu |
|---|---|
| ![Cevap bulunamayan soru](ekran_goruntuleri/03_cevap_bulunamadi.png) | ![Doldurulmuş talep formu](ekran_goruntuleri/04_talep_formu.png) |
| **3. Talep numarası** | **4. Hatalı alanlar net gösteriliyor** |
| ![Talep başarı mesajı](ekran_goruntuleri/05_talep_basari.png) | ![Talep formunda hata mesajları](ekran_goruntuleri/06_talep_hata_mesaji.png) |

<img src="ekran_goruntuleri/07_mobil_sohbet.png" alt="Mobil görünümde sohbet" width="260">

| 5. Geri bildirim butonları ve oy sonrası | 6. Koyu tema |
|---|---|
| ![Geri bildirim](ekran_goruntuleri/13_geri_bildirim.png) | ![Koyu temada sohbet](ekran_goruntuleri/17_koyu_tema_sohbet.png) |

---

## Slayt 9 – Test, Ölçüm ve Sınırlılıklar

**Ekranda:**
- **189 otomatik test**, hepsi başarılı (birim, API, uçtan uca admin senaryosu, güvenlik, açıklanabilirlik, geri bildirim, teslim öncesi kontroller)
- **Güvenlik:** parametreli SQL, hash'li şifre, rastgele oturum anahtarı, giriş denemesi sınırı, CSRF, XSS koruması; talep formunda KVKK aydınlatma notu
- **Proje sonu analizi:** 43 bulgu, 30'u düzeltildi. En kritiği: sabit oturum anahtarıyla şifresiz admin girişi → düzeltildi ve testle kanıtlandı.
- **Doğruluk (ayarlamada kullanılmayan kontrol seti):** %65 → **%75**
- **Sınırlılık:** Anlamı değil kelimeleri karşılaştırıyor
  - “telefon faturamı ödemek istiyorum” → *su faturası* cevabı ❌
  - Bu yüzden açıklama bölümü ve başparmak oyu var: yanlış eşleşme hem vatandaşa görünür oluyor hem de panelde raporlanıyor

**Konuşma notu:**
> “Projeyi 189 otomatik testle doğruladım. Proje bittikten sonra tüm kodu baştan inceledim ve bulguları gerçekten denedim. En ciddisi şuydu: oturum anahtarı kodda sabit yazılıydı, bu yüzden sahte bir çerezle şifre girmeden admin paneline girilebiliyordu. Bunu düzelttim ve testle kanıtladım. Doğruluğu ölçmek için ayrıca bir betik yazdım. İlk sürümde ‘hava durumu nasıl olacak’ sorusu ‘imar durum belgesi’ ile eşleşiyordu, çünkü ikisinde de ‘durum’ kelimesi var. Stopword listesini genişletip kapsam dışı bir kelime listesi ekleyerek bunu düzelttim. Ayarlamada hiç kullanmadığım bir kontrol setinde başarı %65'ten %75'e çıktı. Ama dürüst olmam gerekirse, yöntem anlamı değil kelimeleri karşılaştırıyor: ‘telefon faturası’ sorusu hâlâ ‘su faturası’ ile eşleşiyor. Bu, TF-IDF'in doğal sınırı. Bu sınırı saklamak yerine görünür yaptım: cevabın altındaki açıklama bölümü hangi soruyla eşleştiğini yazıyor, başparmak aşağı oyu da yanlış cevabı panelde listeliyor.”

---

## Slayt 10 – Sonuç ve Gelecek Çalışmalar

**Ekranda:**

**Sonuç**
- Uçtan uca çalışan, offline, ücretsiz bir vatandaş chatbotu
- Yönlendirme + talep kaydı + yönetim paneli
- Her cevabın nedeni açıklanıyor, her cevap oylanabiliyor
- Açık/koyu temalı, mobil uyumlu arayüz
- Kurulum: tek dosyaya çift tıklama

**Geliştirilebilir**
- Gerçek belediye SSS'leriyle bilgi tabanı
- Yazım hatası toleransı, eş anlamlı sözlüğü
- Anlamsal benzerlik (yerel kelime vektörleri)
- Talep durumu sorgulama, e-belediye entegrasyonu

**Teşekkürler – Sorular?**
GitHub: `github.com/HekimSefkan/belediye-chatbot`

**Konuşma notu:**
> “Sonuç olarak internet ve ücretli servis gerektirmeden çalışan, vatandaşı doğru birime yönlendiren ve personelin kolayca yönetebildiği bir chatbot geliştirdim. Gerçek belediye verileriyle doldurulursa ve yazım hatası toleransı gibi özellikler eklenirse gerçek kullanıma yaklaşabilir. Bu projede bir yazılımı analizden teste kadar uçtan uca geliştirmeyi, doğal dil işlemenin temellerini ve web güvenliğini öğrendim. Dinlediğiniz için teşekkürler, sorularınızı alabilirim.”

---

## Sunum ipuçları

- Muhtemel sorular ve cevapları için: `docs/savunma_sorulari.md` (özellikle en alttaki **kısa cevap kartı**)
- Demo sırasında internet bağlantısını kapatıp göstermek, “offline çalışıyor” iddiasını güçlendirir.
- Kod göstermen istenirse en anlaşılır dosyalar: `chatbot/preprocessor.py` → `chatbot/matcher.py` → `routes/api_routes.py`
- Kötü senaryo planı: Demo çalışmazsa Slayt 8'deki yedek ekran görüntüleriyle devam et. Tüm görüntüler `docs/ekran_goruntuleri/` klasöründe; slaytlara oradan ekle.
- Terminalde `POST /api/talep 400` görünürse panik yapma: vatandaşın formda eksik alan bıraktığını gösterir, nedeni hemen üstteki satırda yazar.
