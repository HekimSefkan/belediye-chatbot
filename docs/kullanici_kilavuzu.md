# Kullanıcı Kılavuzu

> Bu proje bir staj çalışmasıdır. İçerdiği tüm veriler kurgusal demo verisidir, kurumun resmi verisi değildir.

Bu kılavuz üç bölümden oluşur: **Uygulamayı açma**, **Vatandaş** kullanımı ve **Yönetici (admin)** kullanımı.

---

## Bölüm 0 – Uygulamayı açma ve kapatma

| İşlem | Nasıl? |
|---|---|
| **Açmak** | Proje klasöründeki **`basla.bat`** dosyasına çift tıklayın. Tarayıcı birkaç saniye içinde kendiliğinden açılır. |
| **Kapatmak** | Açılan siyah pencereyi kapatın veya pencerede **Ctrl+C** tuşlarına basın. |
| **Demo öncesi temizlik** | Uygulamayı kapatın, **`sifirla.bat`** dosyasına çift tıklayın, `E` yazıp Enter'a basın. |
| **Testleri çalıştırmak** | **`testleri_calistir.bat`** dosyasına çift tıklayın. |

> Siyah pencere açık kaldığı sürece uygulama çalışır. Pencereyi küçültebilirsiniz ama kapatmayın.
>
> Pencerede her istek `[14:45:03] POST /api/talep 201` gibi tek satır olarak görünür. **400** satırları hata değildir; bir vatandaşın formda eksik alan bıraktığını gösterir ve hemen üstündeki satır hangi alanların reddedildiğini yazar.

---

## Bölüm 1 – Vatandaş

### 1.1 Sohbeti başlatma

1. Tarayıcıda **http://127.0.0.1:5000** adresini açın (`basla.bat` bunu otomatik yapar).
2. Sağ alt köşedeki yuvarlak **sohbet balonuna** ya da sayfadaki **Asistanla Konuş** butonuna tıklayın.
3. Açılan pencerede asistan sizi karşılar ve konu başlıklarını buton olarak gösterir.

Telefonda sohbet penceresi tüm ekranı kaplar. Pencereyi sağ üstteki **×** butonuyla ya da klavyede **Esc** tuşuyla kapatabilirsiniz.

### 1.2 Soru sorma

- Alt kısımdaki kutuya sorunuzu **günlük dilde** yazıp **Enter** tuşuna veya gönder butonuna basın.
  - Örnek: *“Su faturamı nasıl ödeyebilirim?”*, *“nikah için hangi belgeler lazım”*, *“cop toplama gunleri”*
- Türkçe karakter kullanmak zorunlu değildir.
- Cevabın altında hangi **kategori** ve **birim** ile ilgili olduğu yazar.

### 1.2.1 “Bu cevabı neden verdim?”

Her cevabın altında küçük bir **“Bu cevabı neden verdim?”** bağlantısı bulunur. Kapalı gelir; merak ederseniz tıklayın:

- Cevap bulunduğunda: hangi hazır soruyla **yüzde kaç** benzeştiği ve kararı belirleyen kelimeler yazar.
- Cevap bulunamadığında: en yakın sorunun benzerliği ve **cevap verme eşiği** yazar. Böylece asistanın neden sessiz kaldığı anlaşılır.

Altındaki ince çubuk benzerliği gösterir; çubuğun üzerindeki dikey çizgi eşik değeridir.

### 1.2.2 Cevabı oylama

Cevabın altında **“Bu cevap işinize yaradı mı?”** sorusu ve başparmak yukarı/aşağı butonları vardır.

- Bir butona tıklamanız yeterlidir; yerinde **“Teşekkürler”** yazar.
- **Bir cevaba yalnızca bir kez oy verilebilir.**
- Selamlama ve teşekkür mesajları oylanmaz.

Oylar yöneticinin panelinde **memnuniyet oranı** olarak toplanır; “işime yaramadı” denen cevaplar ayrı bir listede görünür ve düzeltilir.

### 1.2.3 Açık / koyu tema

Sayfanın sağ üstündeki **ay / güneş** düğmesi arayüzü açık ve koyu tema arasında değiştirir. Seçiminiz tarayıcınızda saklanır, bir dahaki açılışta hatırlanır. Hiç seçim yapmazsanız bilgisayarınızın teması kullanılır. Aynı düğme admin panelinde de vardır.

### 1.3 Hızlı sorular

- Ana sayfadaki **Hızlı Sorular** bölümünde her kategorinin sık sorulan soruları listelenir. Bir soruya tıklamanız, o soruyu sohbete göndermeniz için yeterlidir.
- Sohbet penceresindeki **Hızlı Sorular** butonu önce konu başlıklarını, konu seçilince de o konunun sorularını gösterir.

### 1.4 Cevap bulunamazsa

Asistan sorunuza uygun bir cevap bulamazsa:

1. *“Bu konuda net bir cevap bulamadım”* der ve sizi **ilgili birime** (bilinmiyorsa Beyaz Masa'ya) yönlendirir.
2. Varsa **“Şunlardan birini mi sormak istediniz?”** başlığıyla benzer soruları gösterir. Birine tıklayarak cevabını görebilirsiniz.
3. **Evet, talep oluştur** veya **Hayır, teşekkürler** seçeneklerini sunar.

**Konu belediyenin görev alanı dışındaysa** (örn. elektrik, doğalgaz, sağlık, eğitim), asistan *“Bu konu belediyemizin hizmet alanı dışında görünüyor”* der. Yanlış bir belediye cevabı vermez. Yine de isterseniz talebinizi Beyaz Masa'ya iletebilirsiniz.

### 1.5 Talep / şikayet oluşturma

Talep formunu üç şekilde açabilirsiniz:
- Cevap bulunamadığında **Evet, talep oluştur** butonuyla. Bu durumda konu ve birim otomatik doldurulur.
- Sohbet penceresindeki **Talep / Şikayet Oluştur** butonuyla.
- Sayfanın üstündeki **Talep / Şikayet** bağlantısıyla.

Formu doldurun (zorunlu alanlar `*` ile işaretlidir):

| Alan | Zorunlu mu? | İpucu |
|---|---|---|
| Ad Soyad | Evet | En az 2 karakter |
| Telefon | Hayır | 10–13 rakam; boşluk, `+`, `-`, nokta ve parantez kullanılabilir (örn. `0555 123 45 67`). Boş bırakılabilir. |
| İlgili Birim | Evet | Chatbot bir birim önerdiyse o seçili gelir; öneri yoksa **Beyaz Masa** seçilidir |
| Konu | Evet | Kısa bir başlık (en fazla 150 karakter) |
| Açıklama | Evet | **Adres ve ayrıntıları** yazmanız talebin hızlı çözülmesini sağlar. Kutudaki soluk metin sadece örnektir, alanı doldurmaz. |

**Gönder** butonuna bastığınızda talebiniz kaydedilir ve size bir **talep numarası** verilir (örn. *#12*).

**Form gönderilmezse:** Hatalı alan kırmızıyla işaretlenir, altında nedeni yazar ve formun altında *“Talebiniz gönderilmedi. Lütfen işaretli alanları düzeltin: …”* özeti görünür. Alanı düzeltip tekrar **Gönder**'e basmanız yeterlidir.

**Aydınlatma notu:** Formun altındaki notta, girilen ad soyad, telefon ve talep metninin yalnızca talebin ilgili birime iletilmesi ve size dönüş yapılması amacıyla kaydedildiği yazar. Bu uygulama bir staj demo çalışması olduğu için **gerçek kişisel bilgilerinizi girmeyin.**

---

## Bölüm 2 – Yönetici (Admin)

### 2.1 Giriş

1. **http://127.0.0.1:5000/admin** adresini açın. Ana sayfanın en altındaki **Yönetici Girişi** bağlantısını da kullanabilirsiniz.
2. Kullanıcı adı ve şifrenizi girin. Varsayılan bilgiler `admin` / `admin123` şeklindedir. **Gerçek kullanımda `.env` dosyasından mutlaka değiştirin.** Varsayılan şifre kullanıldığı sürece panelin üstünde sarı bir uyarı görünür.
   - Güvenlik için **5 hatalı denemeden sonra giriş 5 dakika kilitlenir**.
   - Oturum en fazla **8 saat** açık kalır; sonra yeniden giriş istenir.
3. Çıkmak için sol menünün altındaki **Çıkış Yap** butonunu kullanın.

> Şifreyi değiştirmek için `.env` dosyasındaki `ADMIN_PASSWORD` değerini güncelleyip uygulamayı yeniden başlatmanız yeterlidir.

### 2.2 İstatistikler

Girişten sonra ilk açılan sayfadır.

- **Özet kartları:** toplam soru sayısı, cevaplanamayan soru oranı, talep sayıları (durumlara göre), **memnuniyet oranı** ve SSS kayıt sayısı. Cevaplanamayan oranı %30'u geçerse kart turuncu renkle vurgulanır.
- **Memnuniyet oranı:** vatandaşların verdiği başparmak oylarının yüzdesi (*“23 olumlu, 3 olumsuz oy”*). Hiç oy verilmemişse “—” görünür; oran %50'nin altına düşerse kart turuncuya döner.
- **Grafikler:** en çok sorulan kategoriler, cevaplanan/cevaplanamayan oranı, son 7 günün mesaj sayısı.
- **Son cevaplanamayan sorular:** chatbotun cevap veremediği mesajlar. Bir satırdaki **SSS olarak ekle** bağlantısı, soru alanı doldurulmuş olarak yeni SSS formunu açar.
- **Olumsuz oy alan son 10 cevap:** vatandaşın *“işime yaramadı”* dediği cevaplar. Bu liste, **yanlış** cevapları bulmanın en hızlı yoludur: cevaplanamayan sorular listesi eksik bilgiyi, bu liste ise hatalı eşleşmeyi gösterir. Satırdaki **SSS'yi düzenle** bağlantısı doğrudan ilgili kaydın düzenleme ekranını açar (SSS silinmişse veya cevap bir SSS'den gelmediyse **SSS olarak ekle** çıkar).

### 2.3 SSS yönetimi

**Listeleme ve arama**
- Üstteki açılır menüden kategori seçip ya da arama kutusuna kelime yazıp **Filtrele** butonuna basın.
- Filtreyi kaldırmak için **Temizle** bağlantısına tıklayın.

**Yeni SSS ekleme**
1. **+ Yeni SSS** butonuna tıklayın.
2. **Kategori** ve **Sorumlu departman** alanlarında mevcut değerler öneri olarak çıkar. İsterseniz yeni bir değer de yazabilirsiniz.
3. **Soru** alanına sorunun vatandaşın soracağı şekilde yazılmış hâlini girin.
4. **Cevap** alanına vatandaşa gösterilecek metni girin.
5. **Anahtar kelimeler** alanına aynı konunun farklı ifade biçimlerini ekleyin (örn. *fatura ödeme borç vezne*). Bu alan eşleşme başarısını belirgin şekilde artırır.
6. **SSS Ekle** butonuna basın. Chatbot yeni soruyu **hemen** kullanmaya başlar.

**Düzenleme / silme**
- Satırdaki **Düzenle** butonu formu mevcut değerlerle açar.
- **Sil** butonu onay sorar. Onaylarsanız kayıt kalıcı olarak silinir.

### 2.4 Talep / şikayetler

- Üstteki sekmelerle **Tümü / Beklemede / İşlemde / Tamamlandı** filtrelerini kullanın.
- Her satırın **Durum** kutusundan yeni durumu seçip yanındaki **Kaydet** butonuna basın. Sayfanın üstünde onay mesajı görünür. (Seçim anında otomatik kaydedilmez; klavyeyle gezinirken yanlışlıkla değişiklik yapılmasın diye.)
- Önerilen iş akışı: **Beklemede** (yeni gelen) → **İşlemde** (ilgili birime iletildi) → **Tamamlandı**.

### 2.5 Sohbet geçmişi

- Son 200 mesaj; tarih, vatandaş mesajı, bot cevabı, kategori, benzerlik skoru ve sonuç bilgileriyle listelenir.
- **Cevaplanamayanlar** sekmesi, SSS veritabanında eksik olan konuları bulmak için kullanılır.
- Skoru 0.30–0.35 arasında kalan mesajlar genellikle mevcut bir SSS'ye çok yakındır. Bu SSS'nin anahtar kelimelerine yeni ifadeler eklemek çoğu zaman yeterli olur.
- Yüksek skorla **yanlış** eşleşen cevaplar burada görünmez; onları İstatistikler sayfasındaki *“olumsuz oy alan son 10 cevap”* tablosundan takip edin.

---

## Sık karşılaşılan sorunlar

| Sorun | Çözüm |
|---|---|
| *“Python was not found; run without arguments to install from the Microsoft Store”* | `python` komutu yerine **`basla.bat`** kullanın; venv içindeki Python'u tam yoluyla çalıştırır. Python'u yeni kurduysanız yeni bir terminal penceresi açın. |
| *“Activate.ps1 cannot be loaded because running scripts is disabled”* | **`basla.bat`** aktivasyon kullanmaz. Aktivasyon kullanmak isterseniz bir kez `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` çalıştırın (yönetici yetkisi gerekmez). |
| `basla.bat` *“Python bulunamadı”* diyor | Python 3.11+ kurun, kurulumda **Add python.exe to PATH** seçeneğini işaretleyin |
| *“Address already in use”* / 5000 portu kullanımda | Uygulama zaten açık olabilir; diğer `basla.bat` penceresini kapatın. Ya da `.env` dosyasında `PORT=5001` yapın. |
| `sifirla.bat` *“Veritabanı dosyası silinemedi”* diyor | Uygulama açık. `basla.bat` penceresini kapatıp tekrar deneyin. |
| Admin şifresini unuttum | `.env` dosyasında `ADMIN_PASSWORD` değerini değiştirip uygulamayı yeniden başlatın. `.env` yoksa şifre `admin123`'tür. |
| *“Çok fazla hatalı deneme yapıldı”* | 5 dakika bekleyin ya da uygulamayı kapatıp `basla.bat` ile yeniden açın (sayaç sıfırlanır). |
| Uygulama *“[HATA] Demo SSS dosyası bozuk”* veya *“Veritabanı dosyası bozuk”* diyor | Mesajdaki öneriyi uygulayın. Veritabanı için **`sifirla.bat`**; `seed_data.json` için dosyayı GitHub'daki orijinaliyle değiştirin. |
| Güncellemeden sonra admin panelinden çıkış yapılmış | Oturum anahtarı değiştiğinde açık oturumlar kapanır; yeniden giriş yapmanız yeterli. |
| Demo verilere geri dönmek istiyorum | **`sifirla.bat`** |
