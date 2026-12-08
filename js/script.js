// ============================================================
// Gustavo Rodrigues da Silva · site pessoal
// Comportamentos: ano no rodapé, menu (Popover API + mega menu),
// revelação progressiva e movimento decorativo após o carregamento.
// Sem medições de layout: o desktop/mobile é decidido só por CSS.
// ============================================================

if (!Object.hasOwn(HTMLElement.prototype, "popover")) {
  import("https://unpkg.com/@oddbird/popover-polyfill@latest/dist/popover.min.js");
}

document.addEventListener("DOMContentLoaded", function () {
  var anoEl = document.getElementById("ano");
  if (anoEl) {
    anoEl.textContent = String(new Date().getFullYear());
  }

  var navLista = document.getElementById("nav-lista");

  if (navLista) {
    var desktop = window.matchMedia("(min-width: 60em)");
    var mega = navLista.querySelector(".nav-mega");

    var fecharMega = function () {
      if (mega && mega.hasAttribute("open")) mega.removeAttribute("open");
    };

    // Fecha menus ao navegar por links do próprio menu
    navLista.addEventListener("click", function (e) {
      var link = e.target.closest ? e.target.closest("a") : null;
      if (!link) return;
      fecharMega();
      if (!desktop.matches && typeof navLista.hidePopover === "function") {
        try { navLista.hidePopover(); } catch (_) {}
      }
    });

    // Ao ampliar a janela, garante que nada fique aberto como popover
    desktop.addEventListener("change", function (e) {
      if (e.matches) {
        fecharMega();
        if (typeof navLista.hidePopover === "function") {
          try { navLista.hidePopover(); } catch (_) {}
        }
      }
    });

    // Hover suave do mega menu no desktop (clique e teclado continuam funcionando)
    if (mega && window.matchMedia("(hover: hover) and (pointer: fine)").matches) {
      var timer = null;
      mega.addEventListener("pointerenter", function () {
        if (!desktop.matches) return;
        clearTimeout(timer);
        mega.setAttribute("open", "");
      });
      mega.addEventListener("pointerleave", function () {
        if (!desktop.matches) return;
        clearTimeout(timer);
        timer = setTimeout(fecharMega, 160);
      });
    }

    document.addEventListener("click", function (e) {
      if (mega && mega.hasAttribute("open") && !mega.contains(e.target)) fecharMega();
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && mega && mega.hasAttribute("open")) {
        fecharMega();
        var sum = mega.querySelector("summary");
        if (sum) sum.focus();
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

// Movimento decorativo (SVG do hero): só inicia depois de carregar e com a aba ociosa
window.addEventListener("load", function () {
  var iniciar = function () {
    document.documentElement.classList.add("anim-pronta");
  };
  setTimeout(function () {
    if ("requestIdleCallback" in window) {
      requestIdleCallback(iniciar, { timeout: 2000 });
    } else {
      iniciar();
    }
  }, 2500);
});
