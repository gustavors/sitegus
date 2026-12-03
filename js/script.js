// ============================================================
// Gustavo Rodrigues da Silva · site pessoal
// Comportamentos: ano no rodapé, navbar adaptativa com Popover API
// (com fallback condicional), mega menu e revelação progressiva.
// ============================================================

if (!Object.hasOwn(HTMLElement.prototype, "popover")) {
  import("https://unpkg.com/@oddbird/popover-polyfill@latest/dist/popover.min.js");
}

document.addEventListener("DOMContentLoaded", function () {
  // Ano automático no rodapé
  var anoEl = document.getElementById("ano");
  if (anoEl) {
    anoEl.textContent = String(new Date().getFullYear());
  }

  // Navegação responsiva por medição real (sem breakpoint fixo)
  var header = document.querySelector(".cabecalho");
  var inner = document.querySelector(".cabecalho__linha");
  var navLista = document.getElementById("nav-lista");

  if (header && inner && navLista) {
    var isMeasuring = false;

    var isPopoverOpen = function () {
      if (navLista.classList.contains(":popover-open")) return true;
      try {
        return navLista.matches(":popover-open");
      } catch (_) {
        return false;
      }
    };

    var updateNavLayout = function () {
      if (isMeasuring) return;
      isMeasuring = true;

      var wasWide = header.classList.contains("is-wide");
      var wasOpen = !wasWide && isPopoverOpen();

      header.classList.add("is-measuring");
      header.classList.add("is-wide");
      navLista.removeAttribute("popover");

      var fits = inner.scrollWidth <= inner.clientWidth;

      if (!fits) {
        header.classList.remove("is-wide");
        navLista.setAttribute("popover", "auto");
        if (wasOpen && typeof navLista.showPopover === "function") {
          try {
            navLista.showPopover();
          } catch (_) {
            // Ignora caso o polyfill ainda esteja carregando
          }
        }
      }

      requestAnimationFrame(function () {
        header.classList.remove("is-measuring");
        isMeasuring = false;
      });
    };

    updateNavLayout();

    if ("ResizeObserver" in window) {
      var ro = new ResizeObserver(function () {
        updateNavLayout();
      });
      ro.observe(header);
    }

    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(updateNavLayout);
    }
    window.addEventListener("load", updateNavLayout);

    // Fecha o popover ao clicar em links âncora na mesma página
    navLista.querySelectorAll("a").forEach(function (link) {
      link.addEventListener("click", function () {
        var mega = navLista.querySelector(".nav-mega[open]");
        if (mega) mega.removeAttribute("open");
        if (!header.classList.contains("is-wide") && typeof navLista.hidePopover === "function") {
          try {
            navLista.hidePopover();
          } catch (_) {}
        }
      });
    });

    // Interação fluida de hover no desktop para o mega menu (mantendo clique e teclado)
    var megaEl = navLista.querySelector(".nav-mega");
    var hoverTimer = null;
    if (megaEl && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
      megaEl.addEventListener("pointerenter", function () {
        if (!header.classList.contains("is-wide")) return;
        clearTimeout(hoverTimer);
        megaEl.setAttribute("open", "");
      });
      megaEl.addEventListener("pointerleave", function () {
        if (!header.classList.contains("is-wide")) return;
        clearTimeout(hoverTimer);
        hoverTimer = setTimeout(function () {
          megaEl.removeAttribute("open");
        }, 160);
      });
    }

    // Fecha o mega menu ao clicar fora ou pressionar Escape
    document.addEventListener("click", function (e) {
      var mega = navLista.querySelector(".nav-mega[open]");
      if (mega && !mega.contains(e.target)) {
        mega.removeAttribute("open");
      }
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        var mega = navLista.querySelector(".nav-mega[open]");
        if (mega) {
          mega.removeAttribute("open");
          var sum = mega.querySelector("summary");
          if (sum) sum.focus();
        }
      }
    });
  }

  // Revelação progressiva ao rolar (conteúdo permanece visível sem JS ou reduced-motion)
  var alvos = document.querySelectorAll("[data-reveal]");
  var semAnimacao = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  if (!semAnimacao && "IntersectionObserver" in window && alvos.length > 0) {
    document.documentElement.classList.add("js-reveal");

    var observador = new IntersectionObserver(
      function (entradas) {
        entradas.forEach(function (entrada) {
          if (entrada.isIntersecting) {
            entrada.target.classList.add("em-vista");
            observador.unobserve(entrada.target);
          }
        });
      },
      { threshold: 0.12 }
    );

    alvos.forEach(function (el) {
      observador.observe(el);
    });
  } else {
    alvos.forEach(function (el) {
      el.classList.add("em-vista");
    });
  }
});
