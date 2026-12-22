/* =====================================================================
   Admin istatistik sayfası grafikleri (Chart.js - yerel dosya)
   Veriler sayfaya window.CHART_DATA olarak gömülür (bkz. istatistik.html).

   Renkler koda yazılmaz; tokens.css'teki CSS değişkenlerinden getComputedStyle ile okunur.
   Tema değişince (theme.js "themechange" olayı) grafikler yeni renklerle yeniden çizilir.
   ===================================================================== */

(function () {
    "use strict";

    if (typeof Chart === "undefined" || !window.CHART_DATA) return;

    const data = window.CHART_DATA;
    let charts = [];   // Çizilmiş grafikler; yeniden çizmeden önce yok edilir

    /** Aktif temanın CSS değişkenlerini okur. */
    function readTheme() {
        const style = getComputedStyle(document.documentElement);
        const read = function (name) { return style.getPropertyValue(name).trim(); };
        return {
            primary: read("--chart-1"),
            accent: read("--chart-2"),
            grid: read("--chart-grid"),
            text: read("--color-text-muted"),
            surface: read("--color-surface"),
            font: read("--font-sans"),
        };
    }

    function build() {
        charts.forEach(function (chart) { chart.destroy(); });
        charts = [];

        const colors = readTheme();
        const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

        Chart.defaults.font.family = colors.font;
        Chart.defaults.color = colors.text;
        // "Animasyonları azalt" açıksa grafik de animasyonsuz çizilir
        Chart.defaults.animation = reduceMotion ? false : { duration: 400 };

        // 1) En çok sorulan kategoriler: yatay çubuk grafik (uzun kategori adları okunaklı olsun)
        const categoryCanvas = document.getElementById("categoryChart");
        if (categoryCanvas) {
            charts.push(new Chart(categoryCanvas, {
                type: "bar",
                data: {
                    labels: data.categories.labels,
                    datasets: [{
                        label: "Soru sayısı",
                        data: data.categories.values,
                        backgroundColor: colors.primary,
                        borderRadius: 4,
                        maxBarThickness: 22,
                    }],
                },
                options: {
                    indexAxis: "y",
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { beginAtZero: true, ticks: { precision: 0 }, grid: { color: colors.grid } },
                        y: { grid: { display: false } },
                    },
                },
            }));
        }

        // 2) Cevaplanan / cevaplanamayan: halka grafik
        const answeredCanvas = document.getElementById("answeredChart");
        if (answeredCanvas) {
            charts.push(new Chart(answeredCanvas, {
                type: "doughnut",
                data: {
                    labels: data.answered.labels,
                    datasets: [{
                        data: data.answered.values,
                        backgroundColor: [colors.primary, colors.accent],
                        borderColor: colors.surface,
                        borderWidth: 3,
                    }],
                },
                options: {
                    maintainAspectRatio: false,
                    cutout: "62%",
                    plugins: { legend: { position: "bottom" } },
                },
            }));
        }

        // 3) Son 7 günün mesaj sayısı: çubuk grafik
        const dailyCanvas = document.getElementById("dailyChart");
        if (dailyCanvas) {
            charts.push(new Chart(dailyCanvas, {
                type: "bar",
                data: {
                    labels: data.daily.labels,
                    datasets: [{
                        label: "Mesaj",
                        data: data.daily.values,
                        backgroundColor: colors.accent,
                        borderRadius: 4,
                        maxBarThickness: 36,
                    }],
                },
                options: {
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        y: { beginAtZero: true, ticks: { precision: 0 }, grid: { color: colors.grid } },
                        x: { grid: { display: false } },
                    },
                },
            }));
        }
    }

    build();
    document.addEventListener("themechange", build);
})();
