(function () {
  "use strict";

  var BACKOFFICE_LOGIN_URL = "http://localhost:8000/login";

  var TEXT = {
    en: {
      page_title: "HBntory · Find products and stock",
      lang_button: "العربية",
      theme_to_dark: "Dark",
      theme_to_light: "Light",
      title: "Find products and stock",
      hint: "Ask about a product, a branch or a shopping list. Each question is answered on its own.",
      placeholder: "List all product",
      ask: "Ask",
      status_empty: "Please type a question.",
      status_thinking: "Thinking...",
      status_rejected: "Your question could not be sent. Please check it and try again.",
      status_unreachable: "The assistant service is not reachable right now. Please try again later."
    },
    ar: {
      page_title: "HBntory · ابحث عن المنتجات والمخزون",
      lang_button: "English",
      theme_to_dark: "داكن",
      theme_to_light: "فاتح",
      title: "ابحث عن المنتجات والمخزون",
      hint: "اسأل عن منتج أو فرع أو قائمة تسوّق. كل سؤال يُجاب عنه بشكل مستقل.",
      placeholder: "اسأل عن منتج",
      ask: "اسأل",
      status_empty: "اكتب سؤالاً من فضلك.",
      status_thinking: "نجهّز لك الجواب...",
      status_rejected: "تعذّر إرسال سؤالك. تأكد منه وحاول مرة أخرى.",
      status_unreachable: "خدمة المساعد غير متاحة الآن. حاول مرة أخرى لاحقاً."
    }
  };

  var root = document.documentElement;

  function read(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }

  function write(key, value) {
    try { localStorage.setItem(key, value); } catch (e) {}
  }

  var prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  var theme = read("hb-theme") || (prefersDark ? "dark" : "light");
  var lang = read("hb-lang") === "ar" ? "ar" : "en";

  window.hbText = function (key) {
    return TEXT[lang][key];
  };

  root.setAttribute("data-theme", theme);

  function render() {
    var words = TEXT[lang];

    root.setAttribute("lang", lang);
    root.setAttribute("dir", lang === "ar" ? "rtl" : "ltr");
    root.setAttribute("data-theme", theme);
    document.title = words.page_title;

    document.querySelectorAll("[data-i18n]").forEach(function (element) {
      element.textContent = words[element.getAttribute("data-i18n")];
    });
    document.querySelectorAll("[data-i18n-placeholder]").forEach(function (element) {
      element.setAttribute("placeholder", words[element.getAttribute("data-i18n-placeholder")]);
    });

    var langButton = document.getElementById("lang-toggle");
    var themeButton = document.getElementById("theme-toggle");
    if (langButton) { langButton.textContent = words.lang_button; }
    if (themeButton) {
      var label = theme === "dark" ? words.theme_to_light : words.theme_to_dark;
      themeButton.setAttribute("aria-label", label);
      themeButton.setAttribute("title", label);
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    var staffLink = document.getElementById("staff-login");
    if (staffLink) { staffLink.setAttribute("href", BACKOFFICE_LOGIN_URL); }

    var langButton = document.getElementById("lang-toggle");
    var themeButton = document.getElementById("theme-toggle");

    if (langButton) {
      langButton.addEventListener("click", function () {
        lang = lang === "ar" ? "en" : "ar";
        write("hb-lang", lang);
        render();
      });
    }
    if (themeButton) {
      themeButton.addEventListener("click", function () {
        theme = theme === "dark" ? "light" : "dark";
        write("hb-theme", theme);
        render();
      });
    }

    render();
  });
})();
