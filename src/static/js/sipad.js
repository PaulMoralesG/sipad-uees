// Ajustes de interfaz de SIPAD: tablas como tarjetas en móvil y cierre del menú.
document.addEventListener("DOMContentLoaded", function () {
  document.querySelectorAll("table.table:not(.tabla-fija)").forEach(function (tabla) {
    var encabezados = Array.from(tabla.querySelectorAll("thead th")).map(function (th) {
      return th.textContent.trim();
    });
    tabla.classList.add("tabla-tarjetas");
    tabla.querySelectorAll("tbody tr").forEach(function (fila) {
      Array.from(fila.children).forEach(function (celda, i) {
        if (!celda.hasAttribute("data-label")) {
          var esAcciones = encabezados[i] === "Acciones";
          celda.setAttribute("data-label", esAcciones ? "" : (encabezados[i] || ""));
          if (esAcciones) { celda.classList.add("acciones"); }
        }
      });
    });
  });
  // Botón + flotante en móvil: usa el primer botón "+ Nuevo..." de la pantalla.
  var nuevo = Array.from(document.querySelectorAll("a.btn-primary, a.boton")).find(function (a) {
    return a.textContent.trim().charAt(0) === "+";
  });
  var flotante = document.getElementById("boton-flotante");
  if (nuevo && flotante) {
    flotante.setAttribute("href", nuevo.getAttribute("href"));
    flotante.setAttribute("aria-label", nuevo.textContent.trim());
    flotante.hidden = false;
    nuevo.classList.add("d-none", "d-lg-inline-block");
  }
  var fragmento = window.location.hash;
  var retorno = fragmento.startsWith("#foco-") ? document.getElementById(fragmento.slice(6)) : null;
  if (retorno && retorno.hasAttribute("data-retorno-recurso")) {
    var control = retorno === nuevo && !retorno.getClientRects().length ? flotante : retorno;
    if (control) { control.focus(); }
  }
  var botonMenu = document.getElementById("menu-toggle");
  var menu = document.getElementById("menu-principal");
  if (!botonMenu || !menu) { return; }

  function mostrarMenu(abierto) {
    menu.classList.toggle("abierto", abierto);
    botonMenu.setAttribute("aria-expanded", String(abierto));
  }

  botonMenu.addEventListener("click", function () {
    mostrarMenu(botonMenu.getAttribute("aria-expanded") !== "true");
  });
  document.addEventListener("keydown", function (evento) {
    if (evento.key === "Escape" && botonMenu.getAttribute("aria-expanded") === "true" && botonMenu.getClientRects().length) {
      mostrarMenu(false);
      botonMenu.focus();
    }
  });
});
