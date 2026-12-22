"""
Tasarım değişkenlerindeki metin/arka plan ikililerinin WCAG kontrast oranını hesaplar.

static/css/tokens.css içindeki açık ve koyu tema değişkenlerini okur; yazı için en az 4.5:1
(WCAG AA), kenarlık/ikon gibi arayüz bileşenleri için en az 3:1 oranını arar.
Herhangi bir ikili eşiğin altındaysa çıkış kodu 1 olur.

Kullanım:  python scripts/kontrast_kontrol.py
"""

import os
import re
import sys

TOKENS_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "css", "tokens.css"
)

# (ön plan, arka plan, açıklama, eşik)
TEXT = 4.5
UI = 3.0
PAIRS = [
    ("text", "bg", "Gövde metni / sayfa zemini", TEXT),
    ("text", "surface", "Gövde metni / kart yüzeyi", TEXT),
    ("text", "surface-2", "Gövde metni / ikinci yüzey", TEXT),
    ("text-muted", "bg", "Soluk metin / sayfa zemini", TEXT),
    ("text-muted", "surface", "Soluk metin / kart yüzeyi", TEXT),
    ("text-muted", "surface-2", "Soluk metin / ikinci yüzey", TEXT),
    ("on-primary", "primary", "Birincil düğme ve gönderilen balon", TEXT),
    ("on-primary", "primary-hover", "Birincil düğme (üzerine gelince)", TEXT),
    ("on-primary-muted", "primary", "Sohbet başlığı alt yazısı", TEXT),
    ("primary-ink", "bg", "Bağlantı / teal metin, sayfa zemini", TEXT),
    ("primary-ink", "surface", "Bağlantı / teal metin, yüzey", TEXT),
    ("primary-ink", "surface-2", "Bağlantı / teal metin, ikinci yüzey", TEXT),
    ("primary-ink", "primary-soft", "Teal metin / açık teal zemin (etiket)", TEXT),
    ("on-accent", "accent", "Vurgu zeminli metin (adım numarası)", TEXT),
    ("accent-ink", "accent-soft", "Vurgu metni / açık vurgu zemini", TEXT),
    ("accent-ink", "surface", "Vurgu metni / yüzey", TEXT),
    ("success", "success-soft", "Başarı metni / başarı zemini", TEXT),
    ("warning", "warning-soft", "Uyarı metni / uyarı zemini", TEXT),
    ("error", "error-soft", "Hata metni / hata zemini", TEXT),
    ("error", "surface", "Hata metni / yüzey", TEXT),
    ("info", "info-soft", "Bilgi metni / bilgi zemini", TEXT),
    ("chrome-text", "chrome", "Yan menü ve alt bilgi metni", TEXT),
    ("chrome-muted", "chrome", "Yan menü soluk metin", TEXT),
    ("border-strong", "surface", "Form alanı kenarlığı / yüzey (arayüz öğesi)", UI),
    ("focus", "surface", "Odak halkası / yüzey (arayüz öğesi)", UI),
    ("focus", "bg", "Odak halkası / sayfa zemini (arayüz öğesi)", UI),
    ("focus-on-chrome", "chrome", "Odak halkası / koyu menü (arayüz öğesi)", UI),
    ("chart-1", "surface", "Grafik rengi 1 / yüzey (arayüz öğesi)", UI),
    ("chart-2", "surface", "Grafik rengi 2 / yüzey (arayüz öğesi)", UI),
]


def parse_blocks(css):
    """tokens.css içinden açık ve koyu tema değişkenlerini sözlük olarak çıkarır."""
    light, dark = {}, {}
    # Açık tema: ilk ":root,\n:root[data-theme="light"]" bloğu
    light_block = re.search(r':root,\s*:root\[data-theme="light"\]\s*\{(.*?)\n\}', css, re.S)
    dark_block = re.search(r':root\[data-theme="dark"\]\s*\{(.*?)\n\}', css, re.S)
    fallback_block = re.search(r':root:not\(\[data-theme\]\)\s*\{(.*?)\n    \}', css, re.S)
    for target, block in ((light, light_block), (dark, dark_block)):
        for name, value in re.findall(r"--([\w-]+):\s*([^;]+);", block.group(1)):
            target[name] = value.strip()
    # Sistem tercihi yedek bloğu koyu temayla aynı değerleri taşımalı
    fallback = dict(re.findall(r"--([\w-]+):\s*([^;]+);", fallback_block.group(1)))
    drift = [k for k, v in fallback.items() if dark.get(k) != v.strip()]
    return light, dark, drift


def hex_to_rgb(value):
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))


def luminance(rgb):
    def channel(c):
        c /= 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(fg, bg):
    a, b = luminance(hex_to_rgb(fg)), luminance(hex_to_rgb(bg))
    lighter, darker = max(a, b), min(a, b)
    return (lighter + 0.05) / (darker + 0.05)


def main():
    with open(TOKENS_PATH, encoding="utf-8") as f:
        light, dark, drift = parse_blocks(f.read())

    failures = 0
    for theme_name, theme in (("AÇIK TEMA", light), ("KOYU TEMA", dark)):
        print(f"\n{theme_name}")
        print(f"{'Oran':>7}  {'Eşik':>4}  Sonuç  İkili")
        for fg, bg, label, threshold in PAIRS:
            ratio = contrast(theme["color-" + fg] if "color-" + fg in theme else theme[fg],
                             theme["color-" + bg] if "color-" + bg in theme else theme[bg])
            ok = ratio >= threshold
            failures += 0 if ok else 1
            print(f"{ratio:6.2f}:1  {threshold:>4}  {'GEÇTİ' if ok else 'KALDI'}  "
                  f"{label}  [{fg} / {bg}]")

    if drift:
        failures += 1
        print("\n[!] prefers-color-scheme yedek bloğu koyu temadan farklı: " + ", ".join(drift))

    print(f"\n{'Tüm ikililer eşiği geçti.' if not failures else f'{failures} sorun var.'}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
