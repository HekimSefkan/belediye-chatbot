# Savunma Soruları ve Cevapları

> Bu proje bir staj çalışmasıdır. İçerdiği tüm veriler kurgusal demo verisidir, kurumun resmi verisi değildir.

Komisyonun veya danışman öğretmenin sorabileceği sorular ve kısa, savunulabilir cevapları. Cevapları ezberlemek yerine **mantığını** anlamak daha faydalıdır. Her cevabın sonunda, gerekirse gösterebileceğin dosya belirtilmiştir.

---

### 1. Neden TF-IDF kullandın?

Üç nedeni var:

- **Açıklanabilir:** Chatbot bir cevap verdiğinde bunun nedenini bir sayıyla (benzerlik skoru) gösterebiliyorum. Hangi kelimelerin eşleştiği de görülebiliyor. Bu bilgi sadece kayıtlarda kalmıyor: cevabın altındaki **“Bu cevabı neden verdim?”** bölümünde vatandaşa da gösteriliyor. Kamu kurumunda vatandaşa verilen cevabın nedeninin izlenebilmesi önemli.
- **Hafif ve hızlı:** 70 soruluk bir bilgi tabanında cevap milisaniyeler içinde dönüyor. GPU veya güçlü sunucu gerekmiyor.
- **Veri ihtiyacı az:** Derin öğrenme modelleri binlerce etiketli örnek ister. TF-IDF sadece SSS listesiyle çalışıyor. Admin yeni soru eklediğinde model saniyeden kısa sürede yeniden eğitiliyor.

Stajyer ölçeğinde, 20 günde bitirilebilecek ve baştan sona anlatılabilecek bir yöntem olması da seçimde etkili oldu.
📄 `chatbot/matcher.py`

### 2. Neden yapay zeka API'si (ChatGPT, Claude vb.) kullanmadın?

- **Maliyet:** Bu API'ler mesaj başına ücretlidir. Proje şartlarında ücretli servis kullanılmaması istendi.
- **İnternet erişimi:** Belediye kurumsal ağında internet erişimi kısıtlı olabilir. Proje tamamen offline çalışıyor.
- **Kişisel veri (KVKK):** Vatandaş mesajları ad, adres, telefon içerebilir. Bunları yurt dışındaki bir şirketin sunucusuna göndermek KVKK açısından risklidir. Bu projede tüm veri belediyenin kendi bilgisayarında kalıyor.
- **Kontrol:** LLM'ler bazen var olmayan bilgi uydurabilir (halüsinasyon). Resmi bir kurumda yanlış ücret veya prosedür söylemek sorun olur. Bu sistem sadece belediyenin onayladığı SSS cevaplarını veriyor, kendi cümle üretmiyor.

Gelecekte isteğe bağlı bir katman olarak eklenebileceğini sınırlılıklar bölümünde belirttim.

### 3. Kök bulmayı (stemming) nasıl yaptın?

Türkçe eklemeli bir dil: *fatura, faturam, faturamı, faturası, faturanızı*. Bunların hepsinin aynı kelime olarak algılanması gerekiyor.

Kelimenin **ilk 5 harfini** aldım (F5 yöntemi): *faturamı → fatur*, *faturası → fatur*. Bu, Türkçe bilgi erişimi çalışmalarında kullanılan, basit ama etkili bir yöntem. Zemberek gibi tam bir morfolojik analizci Java tabanlı ve kurulumu karmaşık; stajyer projesi için gereksiz ağırlık getirirdi.

Dezavantajı: Bazen farklı kelimeler aynı köke düşebiliyor (*kesinti / kesin*). Testlerde bu önemli bir soruna yol açmadı.
📄 `chatbot/preprocessor.py` → `stem()` fonksiyonu, testi: `test_clean_text_same_root_for_different_suffixes`

### 4. Eşik değerini neden 0.35 seçtin?

Deneme yoluyla, ölçüme dayanarak seçtim:

- Doğru eşleşmesi gereken 40 farklı ifadede **en düşük skor 0.36** çıktı (*“trafik lambası bozuk”*). Eşiği 0.40 yapsaydım bu tür doğru cevapları kaybedecektim.
- Alakasız sorular çoğunlukla 0.00–0.32 arasında kaldı. 0.35, iki grubu ayıran makul bir sınır oldu.

Ayrıca **0.30–0.35** arası bir “emin değilim” bandı var. Bu bantta cevap verilmiyor ama vatandaş en yakın SSS'nin birimine yönlendiriliyor. Eşik `.env` dosyasından değiştirilebiliyor. Belediye gerçek verilerle kullandığında yeniden ayarlanabilir.
📄 `docs/dogruluk_olcumu.md`, `config.py`

### 5. Chatbot bir soruyu yanlış anlarsa ne oluyor? Bunu nasıl ölçtün?

Ölçmek için `scripts/dogruluk_olcumu.py` betiğini yazdım. Üç soru seti var: ilgili, alakasız ve **ayarlamada hiç kullanmadığım bir kontrol seti**. Kontrol setinde başarı %65'ten %75'e çıktı.

Hatalı cevabın etkisini azaltmak için:
- Her cevabın altında **hangi kategori ve birimden** geldiği yazıyor. Vatandaş yanlış konuda olduğunu fark edebiliyor.
- Cevap bulunamayan her soru kaydediliyor ve admin panelinde **“SSS olarak ekle”** bağlantısıyla bilgi tabanına ekleniyor. Sistem kullanıldıkça gelişiyor.
- Vatandaş her cevabı **başparmak yukarı/aşağı** ile oylayabiliyor. “İşime yaramadı” denen cevaplar admin panelinde ayrı bir tabloda listeleniyor; böylece yanlış eşleşen cevap, skoru yüksek olsa bile fark ediliyor.
- Cevabın altındaki **“Bu cevabı neden verdim?”** bölümü, hangi soruyla kaç yüzde benzeştiğini yazıyor. Vatandaş eşleşmenin tuttuğunu kendisi görebiliyor.

Yöntemin anlamı değil kelimeleri karşılaştırdığını açıkça biliyorum. Örneğin *“telefon faturamı ödemek istiyorum”* sorusu hâlâ su faturasıyla eşleşiyor. Bunu README'de sınırlılık olarak yazdım.

### 6. “Hava durumu” gibi alakasız soruları nasıl engelledin?

İki basit yöntemle:

1. **Stopword listesini genişlettim:** *durum, gün, zaman, olacak* gibi konu belirtmeyen kelimeleri çıkardım. Böylece *“hava durumu”* sorusu artık *“imar durum belgesi”* ile “durum” kelimesi üzerinden eşleşmiyor.
2. **Kapsam dışı kelime listesi ekledim:** *elektrik, doğalgaz, hastane, okul…* Bu kelimeler mesajda geçiyor ama eşleşen SSS'de geçmiyorsa eşleşmeyi reddediyorum. *“Doğalgaz faturası çok yüksek geldi”* sorusu 0.73 gibi yüksek bir skor almasına rağmen su faturası cevabını vermiyor.

Önce/sonra ölçümü `docs/dogruluk_olcumu.md` dosyasında.

### 7. Güvenlik için neler yaptın?

- **SQL injection:** Tüm sorgular parametreli (`?` yer tutucu). `x'); DROP TABLE faq; --` mesajının tabloyu silmediğini doğrulayan bir test var.
- **Şifre:** Admin şifresi veritabanında hash olarak saklanıyor (Werkzeug). Veritabanı ele geçirilse bile şifre okunamıyor.
- **CSRF:** Admin formlarında oturuma özel gizli token var. Başka bir sitenin, admin adına sahte form göndermesi engelleniyor.
- **XSS:** Vatandaş mesajları ekrana `textContent` ile yazılıyor. `<script>` yazılsa bile kod olarak çalışmıyor; bunu tarayıcıda da denedim.
- **Girdi doğrulama:** Alan türü, uzunluk sınırları, telefon formatı ve departman listesi sunucu tarafında kontrol ediliyor. İstek boyutu en fazla 64 KB.
- **Oturum:**
  - Oturum anahtarı her kurulumda rastgele üretiliyor.
  - 5 hatalı denemeden sonra giriş 5 dakika kilitleniyor.
  - Oturum 8 saat sonra kapanıyor.
- **Debug modu kapalı:** Hata olursa kullanıcıya kaynak kodu veya dosya yolu gösterilmiyor.

**Analizde bulduğum kritik açık:** İlk sürümde oturum anahtarı kodda sabit yazılıydı ve kod GitHub'da herkese açıktı. Bu anahtarla sahte bir çerez imzalayıp **şifre girmeden** admin paneline girilebildiğini kendim denedim ve gösterdim. Anahtarı rastgele üretilen, GitHub'a yüklenmeyen bir dosyaya taşıdım ve bunu doğrulayan bir test yazdım. Bu bana “güvenliği iddia etmek değil, denemek gerekir” dersini verdi.

📄 `tests/test_guvenlik_ve_hatalar.py`, `docs/proje_analizi.md`

### 8. Neden SQLite? Belediye gerçekten kullansa yeterli olur mu?

Demo ve pilot kullanım için yeterli. Kurulum gerektirmiyor, tek dosya, yedeklemesi kopyalamak kadar kolay. SQLite okuma ağırlıklı ve orta trafikli uygulamalarda sorunsuz çalışır.

Çok sayıda eş zamanlı kullanıcı olursa PostgreSQL gibi bir sunucu veritabanına geçmek gerekir. Sorgular standart SQL ile yazıldığı için geçiş mümkün. Ancak sorgular hem `database/db.py` hem de rota dosyalarında (`routes/`) bulunuyor; önce hepsinin tek bir veri erişim katmanında toplanması gerekir. Uygulama zaten Flask'ın geliştirme sunucusu yerine waitress ile çalışıyor; gerçek yayında önüne HTTPS sağlayan bir web sunucusu (IIS/nginx) konulmalı.

### 9. Projeyi nasıl test ettin?

Yedi grupta:

1. **Birim testleri:** Ön işleme ve eşleştirme fonksiyonları (`tests/test_matcher.py`, 34)
2. **API ve entegrasyon testleri:** Uç noktalar, doğrulama, güvenlik (`tests/test_api.py`, 22)
3. **Uçtan uca senaryo testi:** Adminin giriş yapıp cevapsız bir sorudan SSS oluşturması, düzenlemesi, silmesi, talep durumunu güncellemesi ve çıkış yapması (`tests/test_admin_akisi.py`, 1)
4. **Güvenlik ve hata testleri:** Sahte oturum çerezi, bozuk istekler, emoji/İngilizce mesajlar, bozuk veritabanı dosyası gibi uç durumlar (`tests/test_guvenlik_ve_hatalar.py`, 52)
5. **Açıklanabilirlik testleri:** “Bu cevabı neden verdim?” metinleri, belirleyici kelimelerin ağırlıkları, bölümün varsayılan kapalı olması (`tests/test_aciklanabilirlik.py`, 21)
6. **Geri bildirim testleri:** Eski veritabanına sütun ekleme, mesaj başına tek oy, memnuniyet kartı ve olumsuz oy tablosu (`tests/test_geri_bildirim.py`, 45)
7. **Teslim öncesi testler:** Favicon, talep red mesajları ve konsol kaydı, aydınlatma notu, waitress sunucusu (`tests/test_teslim_oncesi.py`, 14)

Toplam **189 test**; hepsi geçiyor. 4. ve 7. gruplar, projeyi baştan sona analiz ettiğimde ve demo için çalıştırdığımda bulduğum sorunların tekrar ortaya çıkmaması için eklendi. Testler geçici bir veritabanında çalışıyor. Bunlara ek olarak tarayıcıda masaüstü ve mobil görünümde manuel senaryoları uyguladım (`docs/test_senaryolari.md`).

### 10. Bu proje gerçekte belediyeye ne kazandırır? Nasıl geliştirilir?

**Kazanımlar:**
- Çağrı merkezi ve Beyaz Masa'ya gelen tekrarlayan soruların (çöp günleri, fatura ödeme, nikah belgeleri) bir kısmı otomatik cevaplanır. Personel karmaşık işlere zaman ayırır.
- 7/24 hizmet verir.
- Sohbet geçmişi, **vatandaşların en çok neyi merak ettiğini** gösteren bir veri kaynağı olur. Hangi konularda duyuru yapılması gerektiği anlaşılır.

**Geliştirme yönleri:**
- Gerçek belediye SSS'leriyle bilgi tabanının genişletilmesi (en etkili iyileştirme)
- Yazım hatası toleransı (Levenshtein mesafesi)
- Eş anlamlı kelime sözlüğü
- Anlamı dikkate alan, yerel çalışan bir kelime vektörü modeli
- Vatandaşın talep numarasıyla durum sorgulayabilmesi
- Belediye web sitesine ve e-belediyeye entegrasyon

### 11. Açıklanabilirlik neden önemli? Vatandaş bunu neden görsün?

Chatbot bir cevap verdiğinde vatandaşın aklındaki ilk soru şu: *“Bu gerçekten benim sorumun cevabı mı?”* Sistem içeride bir benzerlik skoru hesaplıyor zaten; bunu saklamak için bir neden yok.

- **Güven:** Cevabın altında *“Sorunuzu 'Mahallemde çöpler hangi günler toplanıyor?' sorusuyla %57 benzer buldum”* yazıyor. Vatandaş eşleşmenin tutup tutmadığını kendisi görüyor.
- **Yanlış cevabı fark etme:** Yöntemin en büyük zayıflığı kelime benzerliği. *“Telefon faturası”* sorusu su faturasıyla eşleşirse, açıklama bunu açık ediyor. Hata gizlenmiyor.
- **Sessizliğin de bir nedeni var:** Cevap verilmediğinde *“en yakın soru %26 benzerlikti, eşik %35 olduğu için cevap vermedim”* diyor. “Bilmiyorum” demekten daha dürüst ve daha bilgilendirici.
- **Kamu kurumu:** Vatandaşa verilen bir cevabın gerekçesinin gösterilebilmesi, idari işlemlerde zaten beklenen bir şey.

Arayüzü kalabalıklaştırmamak için bölüm **varsayılan olarak kapalı**; merak eden tıklıyor.
📄 `chatbot/responses.py` → `build_explanation()`, `tests/test_aciklanabilirlik.py`

### 12. Neden LLM kullanmadın? Yerel çalışan bir model de kurabilirdin.

Ücretli API tarafını 2. soruda anlattım (maliyet, internet, KVKK, bilgi uydurma). *Yerel* bir açık kaynak LLM sorusu ayrı; onu da düşündüm:

- **Donanım:** İşe yarar bir modelin makul hızda çalışması için ekran kartı gerekiyor. Elimdeki ofis bilgisayarında cevap saniyeler sürerdi; şu an milisaniye.
- **Bilgi uydurma riski devam ediyor:** Model yerelde çalışsa da cümleyi kendisi üretir. Bir belediyede *“nikah ücreti 500 lira”* gibi uydurulmuş bir bilgi gerçek bir sorun olur. Bu sistem yalnızca personelin onayladığı SSS cevabını gösteriyor, kendi cümle kurmuyor.
- **Açıklanabilirlik:** LLM'in neden o cevabı verdiğini bir sayıyla gösteremem. TF-IDF'te gösterebiliyorum, hatta ekranda gösteriyorum.
- **Savunulabilirlik:** 20 günlük bir stajyer projesinde, her satırını anlatabildiğim bir yöntem tercih ettim.

Bunun doğru yolu bence şu: LLM'i **cevap üreten** değil, **arama yapan** katman olarak kullanmak (SSS'leri bulup olduğu gibi göstermek). Bunu README'de geliştirme fikri olarak yazdım.

### 13. Geri bildirim verisini ne için kullanıyorsun?

Tek bir iş için: **yanlış cevapları bulmak.**

Daha önce sadece *cevaplanamayan* soruları görebiliyordum. Oysa asıl tehlikeli olan, yüksek skorla verilmiş **yanlış** cevap: istatistikte başarı gibi görünüyor ama vatandaşın işine yaramıyor. Başparmak aşağı oyu bunu görünür yapıyor.

- Oy `chat_log` tablosundaki `memnuniyet` sütununa yazılıyor (NULL oy yok, 1 olumlu, 0 olumsuz).
- Admin panelinde iki yerde çıkıyor: **memnuniyet oranı kartı** ve **“olumsuz oy alan son 10 cevap”** tablosu.
- Tablodaki her satırdan tek tıkla ilgili SSS'nin düzenleme ekranına gidiliyor. Yani veri rapor olarak kalmıyor, doğrudan bir düzeltme işine dönüşüyor.

Oy dışında hiçbir şey toplamıyorum: kimlik, çerez, IP yok. Bu aynı zamanda sınırlılığı: oylar kimliksiz olduğu için kişi başına tek oyu garanti edemiyorum, sadece **mesaj başına** tek oyu garanti ediyorum.
📄 `routes/api_routes.py` → `/api/geri-bildirim`, `tests/test_geri_bildirim.py`

### 14. Açık/koyu temayı nasıl yaptın?

İki stil dosyası yazmadım; **aynı değişkenlere ikinci bir değer kümesi** verdim.

1. Tüm renkler `static/css/tokens.css` dosyasında CSS değişkeni olarak duruyor (örn. `--yuzey`, `--metin`, `--vurgu`).
2. Koyu tema, `html[data-theme="dark"]` seçicisi altında aynı değişkenlere koyu değerler atıyor. Başka hiçbir dosya değişmiyor.
3. `theme.js` düğmeye basılınca `<html>` etiketine `data-theme` yazıyor ve seçimi `localStorage`'a kaydediyor. Seçim yoksa işletim sisteminin tercihi (`prefers-color-scheme`) kullanılıyor.
4. Bu betik `<head>` içinde, sayfa çizilmeden **önce** çalışıyor; yoksa açılışta bir an beyaz ekran görünür (“tema titremesi”).

Renklerin okunabilir olduğunu tahminle değil ölçerek kontrol ettim: `scripts/kontrast_kontrol.py` her renk çifti için WCAG kontrast oranını hesaplıyor.
📄 `static/css/tokens.css`, `static/js/theme.js`

### 15. “Tasarım sistemi” ne demek? Projede ne işe yaradı?

Tasarım sistemi, arayüzün **ortak kararlarını tek yerde toplamak** demek: hangi renkler, hangi boşluk ölçüleri, hangi köşe yarıçapları, hangi yazı boyutları kullanılacak.

Önce renkler üç CSS dosyasına dağılmıştı ve aynı yeşilin birkaç farklı tonu vardı. Şimdi hepsi `tokens.css` içinde değişken; diğer dosyalar sabit renk yazmıyor, bu değişkenleri çağırıyor.

Kazancı somut:
- **Koyu tema bir günde bitti.** Tek dosyada ikinci bir değer kümesi yazmak yetti.
- Bir rengi değiştirmek için tek satır düzenlemek yeterli; arayüzün tamamı birlikte değişiyor.
- Kartlar, butonlar ve tablolar aynı ölçüleri kullandığı için ekranlar tutarlı duruyor.
- Bunu bozmamak için test yazdım: yeni stillerde sabit renk kodu (`#1a1a1a` gibi) bulunursa test başarısız oluyor.

Kısacası küçük bir projede bile “renk ve ölçüleri tek yerden yönetmek”, sonradan gelen bir isteği (koyu tema) ucuza yapmamı sağladı.

### Ek soru: Terminalde “WARNING: This is a development server” uyarısı neydi? Konsoldaki 400 satırları hata mı?

Flask'ın kendi sunucusu (`app.run`) her açılışta *“This is a development server. Do not use it in a production deployment.”* uyarısını verir. Bu bir hata değil, o sunucunun kod yazarken kolaylık için tasarlandığını, aynı anda çok kullanıcıya hizmet vermek ve güvenlik sertleştirmesi için yapılmadığını hatırlatan bir nottur. Uygulamamı bu yüzden Windows'ta sorunsuz çalışan, saf Python ile yazılmış tek paketlik bir üretim (WSGI) sunucusu olan **waitress** ile başlatıyorum; uyarı artık çıkmıyor. Gerçek yayında waitress'in önüne HTTPS sağlayan IIS veya nginx gibi bir web sunucusu konulmalıdır. Konsoldaki `POST /api/talep 400` satırları da hata değildir: vatandaşın formda eksik veya hatalı alan bıraktığını gösterir. Hemen üstündeki satır hangi alanın reddedildiğini yazar, vatandaş aynı nedeni ekranda kırmızıyla görür ve düzeltince `201` (kaydedildi) döner.

---

## Kısa cevap kartı (sunumdan önce göz gezdir)

| Soru | Tek cümlelik cevap |
|---|---|
| Neden TF-IDF? | Açıklanabilir, hızlı, az veriyle çalışıyor ve offline. |
| Neden API yok? | Ücretli, internet ister, vatandaş verisini dışarı gönderir (KVKK) ve bilgi uydurabilir. |
| Kök bulma? | Kelimenin ilk 5 harfi (F5): *faturamı → fatur*. |
| Neden 0.35? | Doğru eşleşmelerin en düşüğü 0.36, alakasızlar çoğunlukla 0.32'nin altında. |
| En büyük zayıflık? | Anlamı değil kelimeleri karşılaştırıyor: *“telefon faturası”* hâlâ *“su faturası”* ile eşleşiyor. |
| Doğruluk? | Kontrol setinde %75. İlgili soruların hepsi doğru; alakasızların yarısı yanlış eşleşiyor. |
| Güvenlik? | Parametreli SQL, hash'li şifre, rastgele oturum anahtarı, giriş denemesi sınırı, CSRF token, XSS'e karşı textContent. |
| Test? | 189 otomatik test: birim, API, uçtan uca admin senaryosu, güvenlik, açıklanabilirlik, geri bildirim ve teslim öncesi kontroller. |
| Development server uyarısı? | Flask'ın geliştirme sunucusunun notu; uygulama waitress ile çalıştığı için artık çıkmıyor. |
| Açıklanabilirlik neden önemli? | Vatandaş cevabın hangi soruyla yüzde kaç eşleştiğini görüyor; yanlış eşleşme saklanmıyor, cevap verilmediğinde de nedeni yazıyor. |
| Neden LLM yok? | Ücretli/internet/KVKK'nın yanında: yerel model bile donanım ister, cümleyi kendi uydurur ve kararını sayıyla açıklayamaz. |
| Geri bildirim ne işe yarıyor? | Yüksek skorla verilmiş **yanlış** cevapları bulmak; panelde olumsuz oy tablosundan tek tıkla SSS düzeltiliyor. |
| Koyu tema nasıl? | Renkler `tokens.css` içinde değişken; koyu tema aynı değişkenlere ikinci bir değer kümesi veriyor, `theme.js` seçimi saklıyor. |
| Tasarım sistemi ne? | Renk, boşluk ve ölçülerin tek dosyada toplanması; koyu temayı ve tutarlı ekranları ucuza getirdi. |
| KVKK? | Talep formunda aydınlatma notu var, konsola kişisel veri yazılmıyor; saklama süresi kurumla belirlenmeli. |
| Bulduğun en ciddi hata? | Kodda sabit oturum anahtarı → şifresiz admin girişi. Kendim denedim, düzelttim, testle kanıtladım. |
