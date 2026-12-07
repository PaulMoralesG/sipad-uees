// Ajustes de interfaz de SIPAD: tablas como tarjetas en móvil y cierre del menú.
// Confirmación de acciones destructivas: los formularios con data-confirmar piden
// confirmación en un diálogo propio (en vez del cuadro nativo del navegador).
(function () {
  var pendiente = null;
  var formularioConfirmado = null;

  function enviarConfirmado(formulario, boton) {
    formularioConfirmado = formulario;
    try {
      if (typeof formulario.requestSubmit === "function") {
        formulario.requestSubmit(boton || undefined);
      } else {
        formulario.submit();
      }
    } finally {
      formularioConfirmado = null;
    }
  }

  function crearDialogo() {
    var caja = document.createElement("dialog");
    caja.id = "dialogo-confirmar";
    caja.className = "dialogo-confirmar";
    caja.setAttribute("aria-labelledby", "dialogo-confirmar-titulo");
    caja.setAttribute("aria-describedby", "dialogo-confirmar-mensaje");
    caja.innerHTML =
      '<form method="dialog">' +
      '<h2 id="dialogo-confirmar-titulo">Confirmar acción</h2>' +
      '<p id="dialogo-confirmar-mensaje"></p>' +
      '<div class="dialogo-acciones">' +
      '<button type="submit" value="cancelar" class="btn btn-outline-secondary" id="dialogo-confirmar-cancelar">Cancelar</button>' +
      '<button type="submit" value="confirmar" class="btn btn-danger" id="dialogo-confirmar-aceptar">Eliminar</button>' +
      "</div></form>";
    document.body.appendChild(caja);
    return caja;
  }

  // El diálogo se crea la primera vez que hace falta, así no ocupa las pantallas sin acciones de borrado.
  function dialogo() {
    return document.getElementById("dialogo-confirmar") || crearDialogo();
  }

  document.addEventListener("submit", function (evento) {
    var formulario = evento.target;
    var mensaje = formulario.getAttribute && formulario.getAttribute("data-confirmar");
    if (!mensaje || formulario === formularioConfirmado) { return; }
    evento.preventDefault();
    var caja = dialogo();
    if (!caja || typeof caja.showModal !== "function") {
      // Navegadores sin <dialog>: se conserva la confirmación nativa.
      if (window.confirm(mensaje)) {
        enviarConfirmado(formulario, evento.submitter);
      }
      return;
    }
    pendiente = {
      formulario: formulario,
      boton: evento.submitter,
      origen: evento.submitter || document.activeElement,
    };
    document.getElementById("dialogo-confirmar-mensaje").textContent = mensaje;
    var aceptar = document.getElementById("dialogo-confirmar-aceptar");
    aceptar.textContent = formulario.getAttribute("data-confirmar-boton") || "Eliminar";
    // Rojo para eliminar, quitar o desactivar; azul para acciones que solo cambian de estado.
    var primario = formulario.getAttribute("data-confirmar-estilo") === "primary";
    aceptar.classList.toggle("btn-primary", primario);
    aceptar.classList.toggle("btn-danger", !primario);
    caja.showModal();
    document.getElementById("dialogo-confirmar-cancelar").focus();
  });

  document.addEventListener("close", function (evento) {
    var caja = evento.target;
    if (!caja || caja.id !== "dialogo-confirmar" || !pendiente) { return; }
    var actual = pendiente;
    pendiente = null;
    if (caja.returnValue === "confirmar") {
      enviarConfirmado(actual.formulario, actual.boton);
    } else if (actual.origen && actual.origen.focus) {
      actual.origen.focus();
    }
    caja.returnValue = "";
  }, true);

  document.addEventListener("click", function (evento) {
    // Clic en el fondo oscuro cierra el diálogo sin confirmar.
    var caja = document.getElementById("dialogo-confirmar");
    if (caja && evento.target === caja) { caja.close("cancelar"); }
  });
})();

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
  // Menú de tres puntos en las tarjetas de móvil: agrupa las acciones de la fila.
  var menusFila = Array.from(document.querySelectorAll("[data-menu-acciones]"));

  function mostrarAcciones(menuFila, abierto) {
    menuFila.classList.toggle("menu-activo", abierto);
    menuFila.querySelector(".boton-acciones").setAttribute("aria-expanded", String(abierto));
  }

  menusFila.forEach(function (menuFila) {
    var boton = menuFila.querySelector(".boton-acciones");
    menuFila.classList.add("menu-listo");
    menuFila.closest("tr").classList.add("tarjeta-con-menu");
    boton.addEventListener("click", function () {
      mostrarAcciones(menuFila, boton.getAttribute("aria-expanded") !== "true");
    });
    menuFila.addEventListener("keydown", function (evento) {
      if (evento.key === "Escape" && menuFila.classList.contains("menu-activo")) {
        mostrarAcciones(menuFila, false);
        boton.focus();
      }
    });
    menuFila.addEventListener("focusout", function (evento) {
      if (evento.relatedTarget && !menuFila.contains(evento.relatedTarget)) { mostrarAcciones(menuFila, false); }
    });
  });
  document.addEventListener("pointerdown", function (evento) {
    menusFila.forEach(function (menuFila) {
      if (!menuFila.contains(evento.target)) { mostrarAcciones(menuFila, false); }
    });
  });
  var fragmento = window.location.hash;
  var retorno = fragmento.startsWith("#foco-") ? document.getElementById(fragmento.slice(6)) : null;
  if (retorno && retorno.hasAttribute("data-retorno-recurso")) {
    var control = retorno;
    if (!retorno.getClientRects().length) {
      // En móvil el control está oculto: el foco va al botón que lo abre.
      var contenedor = retorno.closest("[data-menu-acciones]");
      if (contenedor) { control = contenedor.querySelector(".boton-acciones"); }
      else if (retorno === nuevo) { control = flotante; }
    }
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
