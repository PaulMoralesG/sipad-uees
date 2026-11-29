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
  // Cierra el menú móvil al elegir una opción.
  document.querySelectorAll(".app-menu a").forEach(function (a) {
    a.addEventListener("click", function () {
      var t = document.getElementById("menu-toggle");
      if (t) { t.checked = false; }
    });
  });
});
