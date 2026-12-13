(function () {
  "use strict";

  // Where the "Staff login" button goes (the Backoffice login page).
  var BACKOFFICE_LOGIN_URL = "http://localhost:8000/login";

  var TEXT = {
    en: {
      page_title: "HBntory Visitor Search",
      staff_login: "Staff login",
      lang_button: "العربية",
      theme_to_dark: "Dark",
      theme_to_light: "Light",
      hero_title: "Find products across all our branches",
      hero_text: "HBntory shows where a product is in stock and how much each branch has, and helps you plan a shopping list. Ask in plain language.",
      how_title: "How it works",
      step1_title: "Ask a question",
      step1_text: "Type a question about a product, a branch, or a shopping list.",
      step2_title: "We check the stock",
      step2_text: "The assistant looks in the product catalog and in each branch's stock.",
      step3_title: "Get a clear answer",
      step3_text: "You get the answer together with the branches that have what you need.",
      assistant_title: "HBntory assistant",
      assistant_hint: "Ask about a product, where it is in stock, a branch's stock, or a shopping list. Each question is answered on its own.",
      placeholder: "List a product..",
      ask: "Ask",
      footer: "© HBntory. Staff can sign in to manage stock."
    },
    ar: {
      page_title: "البحث في HBntory",
      staff_login: "دخول الموظفين",
      lang_button: "English",
      theme_to_dark: "داكن",
      theme_to_light: "فاتح",
      hero_title: "اعرف أين يتوفر منتجك في جميع فروعنا",
      hero_text: "يوضح لك HBntory أين يتوفر المنتج وكم عند كل فرع، ويساعدك في تجهيز قائمة التسوّق. اسأل بلغتك العادية.",
      how_title: "كيف يعمل",
      step1_title: "اسأل",
      step1_text: "اكتب سؤالاً عن منتج أو فرع أو قائمة تسوّق.",
      step2_title: "نراجع المخزون",
      step2_text: "يبحث المساعد في كتالوج المنتجات وفي مخزون كل فرع.",
      step3_title: "تحصل على جواب واضح",
      step3_text: "تصلك الإجابة مع الفروع التي يتوفر فيها ما تحتاجه.",
      assistant_title: "مساعد HBntory",
      assistant_hint: "اسأل عن منتج، أو أين يتوفر، أو مخزون فرع، أو قائمة تسوّق. كل سؤال يُجاب عنه بشكل مستقل.",
      placeholder: "اسأل عن منتج..",
      ask: "اسأل",
      footer: "© HBntory. يمكن للموظفين تسجيل الدخول لإدارة المخزون."
    }
  };

  var root = document.documentElement;

  function read(key) {
    try { return localStorage.getItem(key); } catch (e) { return null; }
  }
  function write(key, value) {
    try { localStorage.setItem(key, value); } catch (e) { /* storage may be blocked */ }
  }

  var prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  var theme = read("hb-theme") || (prefersDark ? "dark" : "light");
  var lang = read("hb-lang") === "ar" ? "ar" : "en";

  // Set the theme right away, so the page does not flash the wrong colors.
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
    if (themeButton) { themeButton.textContent = theme === "dark" ? words.theme_to_light : words.theme_to_dark; }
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
