"""
TF-IDF + Cosine Similarity ile soru eşleştirme modülü.

NASIL ÇALIŞIR?
--------------
1) TF-IDF (Term Frequency - Inverse Document Frequency):
   Her SSS kaydı (soru + anahtar kelimeler) sayılardan oluşan bir vektöre çevrilir.
   - TF : Kelime o soruda ne kadar sık geçiyor?
   - IDF: Kelime tüm sorular arasında ne kadar nadir? Nadir kelimeler ("iskan",
          "nikah") daha ayırt edicidir, bu yüzden daha yüksek ağırlık alır.

2) Cosine Similarity (kosinüs benzerliği):
   Kullanıcının mesajı da aynı şekilde vektöre çevrilir ve her SSS vektörüyle
   arasındaki açının kosinüsü hesaplanır.
   - 1.0 -> tamamen aynı kelimeler
   - 0.0 -> hiç ortak kelime yok

3) En yüksek skoru alan SSS seçilir. Skor eşik değerinin (varsayılan 0.35)
   üzerindeyse cevap "bulundu" kabul edilir.

4) Kapsam dışı kontrolü: Mesajda "elektrik", "doğalgaz" gibi belediyenin görev
   alanı dışındaki bir kelime varsa ve bu kelime eşleşen SSS'de geçmiyorsa,
   skor yüksek olsa bile eşleşme reddedilir.
"""

from collections import namedtuple

from flask import current_app
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from chatbot.preprocessor import OUT_OF_SCOPE_STEMS, clean_text, display_words

# Açıklamada en fazla kaç belirleyici kelime gösterileceği
EXPLAIN_WORD_LIMIT = 3


# Eğitilmiş modelin tüm parçaları tek bir nesnede tutulur (bkz. FAQMatcher.fit):
#   faqs       : SSS kayıtları (sözlük listesi)
#   vectorizer : scikit-learn TF-IDF nesnesi (SSS yoksa None)
#   matrix     : Tüm SSS'lerin TF-IDF vektörleri (satır = SSS)
#   words      : Her SSS dokümanındaki kelime kökleri (kapsam dışı kontrolü için)
TrainedModel = namedtuple("TrainedModel", "faqs vectorizer matrix words")
EMPTY_MODEL = TrainedModel(faqs=[], vectorizer=None, matrix=None, words=[])


class FAQMatcher:
    """SSS kayıtları üzerinde TF-IDF modeli kurar ve mesajlara en yakın soruyu bulur."""

    def __init__(self, threshold=0.35):
        self.threshold = threshold
        self.model = EMPTY_MODEL

    @property
    def faqs(self):
        return self.model.faqs

    def fit(self, faqs):
        """
        Modeli verilen SSS listesiyle (yeniden) eğitir.
        Admin panelinden SSS eklendiğinde/silindiğinde tekrar çağrılır.

        Yeni model önce ayrı değişkenlerde hazırlanır, en sonda TEK atamayla devreye alınır.
        Böylece admin SSS güncellerken aynı anda gelen bir vatandaş mesajı,
        yarısı eski yarısı yeni (tutarsız) bir modelle karşılaşmaz.
        """
        faqs = list(faqs)

        # Her SSS için "soru + anahtar kelimeler" metnini temizleyerek doküman oluştur
        documents = [
            clean_text(f"{faq['soru']} {faq.get('anahtar_kelimeler') or ''}")
            for faq in faqs
        ]
        words = [set(doc.split()) for doc in documents]

        # Hiç SSS yoksa veya tüm dokümanlar boşsa TF-IDF modeli kurulamaz
        if not any(documents):
            self.model = TrainedModel(faqs, None, None, words)
            return

        vectorizer = TfidfVectorizer(
            # Ön işlemeyi kendimiz yaptık; burada sadece boşluktan bölüyoruz.
            # Varsayılan desen 1 harfli kelimeleri atar, bu desen hepsini tutar.
            token_pattern=r"(?u)\b\w+\b",
            # Aynı kelime çok tekrar etse bile etkisini logaritmik olarak sınırla
            sublinear_tf=True,
        )
        matrix = vectorizer.fit_transform(documents)
        self.model = TrainedModel(faqs, vectorizer, matrix, words)

    @staticmethod
    def _scores(model, cleaned):
        """
        Temizlenmiş mesajı modeldeki tüm SSS'lerle karşılaştırır.
        (skor, sss_sıra_no) ikililerini skora göre büyükten küçüğe sıralı döndürür.
        """
        if model.vectorizer is None or not cleaned:
            return []

        message_vector = model.vectorizer.transform([cleaned])
        # scores: her SSS için 0-1 arası benzerlik skoru
        scores = cosine_similarity(message_vector, model.matrix)[0]

        ranked = sorted(enumerate(scores), key=lambda pair: pair[1], reverse=True)
        return [(float(score), index) for index, score in ranked]

    @staticmethod
    def _shared_keywords(model, cleaned, index, message, limit=EXPLAIN_WORD_LIMIT):
        """
        Mesaj ile eşleşen SSS'nin ORTAK kelimelerini ve bu kelimelerin benzerliğe katkısını döndürür:
            [{"word": "fatura", "weight": 0.4123}, ...]   (katkısı en yüksek 'limit' kelime)

        Kosinüs benzerliği, iki vektörün aynı kelimedeki TF-IDF ağırlıklarının çarpımlarının
        toplamıdır (vektörler birim uzunlukta olduğu için). Yani her ortak kelimenin çarpımı,
        o kelimenin toplam skora kattığı puandır; en yüksek olanlar "belirleyici kelimelerdir".
        Nadir kelimeler (IDF yüksek) doğal olarak üstte çıkar.
        """
        if model.vectorizer is None or not cleaned:
            return []

        message_vector = model.vectorizer.transform([cleaned])
        # Elemanlar tek tek çarpılır; sadece iki vektörde de sıfırdan büyük olan kelimeler kalır
        shared = message_vector.multiply(model.matrix[index]).tocoo()
        names = model.vectorizer.get_feature_names_out()

        # Kök yerine vatandaşın okuyabileceği kelime göster: önce SSS'nin anahtar kelimeleri,
        # sonra SSS sorusu, en son vatandaşın kendi yazdığı kelime
        faq = model.faqs[index]
        readable = {}
        for source in (message, faq["soru"], faq.get("anahtar_kelimeler") or ""):
            readable.update(display_words(source))
        # Anahtar kelimeler genelde yalın hâlde yazılır ("fatura"); onlar önceliklidir
        readable.update(display_words(faq.get("anahtar_kelimeler") or ""))

        pairs = sorted(zip(shared.col, shared.data), key=lambda pair: pair[1], reverse=True)
        return [
            {"word": readable.get(names[col], names[col]), "weight": round(float(weight), 4)}
            for col, weight in pairs[:limit] if weight > 0
        ]

    def rank(self, message):
        """(skor, sss) ikililerinden oluşan, skora göre sıralı liste döndürür."""
        model = self.model  # İşlem boyunca aynı model kullanılsın
        return [(score, model.faqs[index]) for score, index in self._scores(model, clean_text(message))]

    def find_best_match(self, message):
        """
        En iyi eşleşmeyi döndürür:
            {"faq": sss_kaydı veya None, "score": 0.0-1.0,
             "found": True/False, "out_of_scope": True/False,
             "keywords": [{"word": ..., "weight": ...}],   # eşleşmeyi sağlayan ortak kelimeler
             "out_of_scope_words": ["elektrik"]}           # eşleşmeyi reddettiren kelimeler

        out_of_scope=True: Mesajda belediyenin görev alanı dışındaki bir kelime
        (elektrik, doğalgaz, hastane...) var ve bu kelime eşleşen SSS'de geçmiyor.
        """
        model = self.model  # İşlem boyunca aynı model kullanılsın
        cleaned = clean_text(message)
        # Mesajdaki kapsam dışı kelimeler (kök hâlinde)
        out_of_scope_words = set(cleaned.split()) & OUT_OF_SCOPE_STEMS

        ranked = self._scores(model, cleaned)
        if not ranked or ranked[0][0] <= 0:
            readable = display_words(message)
            return {"faq": None, "score": 0.0, "found": False,
                    "out_of_scope": bool(out_of_scope_words), "keywords": [],
                    "out_of_scope_words": sorted(readable.get(w, w) for w in out_of_scope_words)}

        best_score, best_index = ranked[0]
        # SSS'nin kendisi bu kelimeyi içeriyorsa (örn. "pasaport") engel yok
        blocking = out_of_scope_words - model.words[best_index]
        out_of_scope = bool(blocking)
        readable = display_words(message)

        return {
            "faq": model.faqs[best_index],
            "score": round(best_score, 4),
            "found": best_score >= self.threshold and not out_of_scope,
            "out_of_scope": out_of_scope,
            "keywords": self._shared_keywords(model, cleaned, best_index, message),
            "out_of_scope_words": sorted(readable.get(w, w) for w in blocking),
        }

    def suggestions(self, message, min_score, limit=3):
        """
        Cevap bulunamadığında "Bunu mu demek istediniz?" için
        skoru min_score üzerinde olan en fazla 'limit' adet SSS döndürür.
        """
        return [faq for score, faq in self.rank(message)[:limit] if score >= min_score]


# ---------------------------------------------------------------------------
# Flask uygulaması içinde kullanılan tek (paylaşılan) matcher örneği
# ---------------------------------------------------------------------------

def get_matcher():
    """app.py içinde oluşturulan matcher nesnesini döndürür."""
    return current_app.extensions["faq_matcher"]


def reload_matcher():
    """SSS tablosu değiştiğinde modeli veritabanındaki güncel verilerle yeniden eğitir."""
    # Döngüsel import olmaması için burada import ediyoruz
    from database.db import fetch_all_faqs, get_db

    get_matcher().fit(fetch_all_faqs(get_db()))
