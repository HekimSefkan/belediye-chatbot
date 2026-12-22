/* =====================================================================
   Açık / koyu tema yönetimi (vanilla JavaScript, harici kütüphane yok)

   - Bu dosya <head> içinde, sayfa çizilmeden ÖNCE çalışır; böylece kayıtlı veya sistem
     teması ilk boyamada uygulanır ve açılışta tema titremesi (flash) olmaz.
   - Tercih sırası: localStorage'daki kullanıcı seçimi -> işletim sistemi (prefers-color-scheme).
   - Tema değişince document üzerinde "themechange" olayı yayılır; grafikler bu olayla yeniden çizilir.
   ===================================================================== */

(function () {
    "use strict";

    const STORAGE_KEY = "bc-theme";
    const root = document.documentElement;
    const media = window.matchMedia("(prefers-color-scheme: dark)");

    /** localStorage kapalıysa (gizli mod, kısıtlı ortam) hata vermeden devam edilir. */
    function readStored() {
        try {
            const value = localStorage.getItem(STORAGE_KEY);
            return value === "light" || value === "dark" ? value : null;
        } catch (error) {
            return null;
        }
    }

    function writeStored(theme) {
        try { localStorage.setItem(STORAGE_KEY, theme); } catch (error) { /* yoksay */ }
    }

    function systemTheme() {
        return media.matches ? "dark" : "light";
    }

    /** Temayı html elemanına yazar ve ilgili düğmelerin etiketini günceller. */
    function applyTheme(theme, announce) {
        root.setAttribute("data-theme", theme);
        syncButtons(theme);
        if (announce) {
            document.dispatchEvent(new CustomEvent("themechange", { detail: { theme: theme } }));
        }
    }

    function syncButtons(theme) {
        const next = theme === "dark" ? "Açık temaya geç" : "Koyu temaya geç";
        document.querySelectorAll("[data-theme-toggle]").forEach(function (button) {
            button.setAttribute("aria-label", next);
            button.setAttribute("title", next);
        });
    }

    // İlk boyamadan önce: kayıtlı tercih yoksa sistem temasını uygula
    applyTheme(readStored() || systemTheme(), false);

    // Kullanıcı elle seçim yapmadıysa işletim sistemi teması değişince arayüz de değişir
    function onSystemChange() {
        if (!readStored()) applyTheme(systemTheme(), true);
    }
    if (media.addEventListener) media.addEventListener("change", onSystemChange);
    else if (media.addListener) media.addListener(onSystemChange);

    document.addEventListener("DOMContentLoaded", function () {
        syncButtons(root.getAttribute("data-theme"));
        document.querySelectorAll("[data-theme-toggle]").forEach(function (button) {
            button.addEventListener("click", function () {
                const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
                writeStored(next);
                applyTheme(next, true);
            });
        });
    });
})();
