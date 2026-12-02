import test from "node:test";
import assert from "node:assert/strict";
import { buscarEnTodo } from "../sitio/js/logica.js";

const e = (numero, titulo, extra = {}) => ({
  numero, titulo, tipo: "ley", autores_bloque: ["ferrero"],
  estado: { etapa: 2, resultado: null, ingreso: "2025-01-01", ultimo_movimiento: null }, ...extra,
});
const LEGS = { ferrero: { nombre: "Alejandra Ferrero" }, bria: { nombre: "José Alberto Bría" } };

test("buscarEnTodo encuentra por palabras sin importar tildes ni tipo ni estado", () => {
  const xs = [
    e("1/L/25", "Crea el programa de salud mental"),
    e("2/D/25", "Beneplácito por la SALUD rural", { tipo: "declaracion", estado: { etapa: 4, resultado: "caduco", ingreso: "2024-01-01" } }),
    e("3/L/25", "Modifica el código de tránsito"),
  ];
  assert.deepEqual(buscarEnTodo(xs, "salud", LEGS).map((x) => x.numero), ["1/L/25", "2/D/25"]);
  assert.deepEqual(buscarEnTodo(xs, "transito codigo", LEGS).map((x) => x.numero), ["3/L/25"]);
});

test("buscarEnTodo busca por número y pone primero la coincidencia exacta", () => {
  const xs = [e("145212/L/25", "Otro", { estado: { etapa: 1, ingreso: "2026-01-01" } }), e("45212/D/26", "Algo", { tipo: "declaracion" })];
  assert.equal(buscarEnTodo(xs, "45212", LEGS)[0].numero, "45212/D/26");
  assert.deepEqual(buscarEnTodo(xs, "45212/d/26", LEGS).map((x) => x.numero), ["45212/D/26"]);
});

test("buscarEnTodo también busca por legislador del bloque", () => {
  const xs = [e("1/L/25", "Salud", { autores_bloque: ["bria"] }), e("2/L/25", "Salud")];
  assert.deepEqual(buscarEnTodo(xs, "bria salud", LEGS).map((x) => x.numero), ["1/L/25"]);
});

test("buscarEnTodo ordena de más nuevo a más viejo e ignora textos muy cortos", () => {
  const xs = [e("1/L/24", "Agua", { estado: { etapa: 2, ingreso: "2024-03-01" } }), e("2/L/25", "Agua", { estado: { etapa: 2, ingreso: "2025-03-01" } })];
  assert.deepEqual(buscarEnTodo(xs, "agua", LEGS).map((x) => x.numero), ["2/L/25", "1/L/24"]);
  assert.deepEqual(buscarEnTodo(xs, "a", LEGS), []);
  assert.deepEqual(buscarEnTodo(xs, "  ", LEGS), []);
});

import { agruparNovedades, conNovedad, novedadesRecientes } from "../sitio/js/logica.js";

const HOY = "2026-11-25";
const n = (numero, fecha, corto, clase, orden = 0) => ({ numero, fecha, texto: corto, corto, clase, orden });

test("una sola novedad por proyecto: la más relevante de la semana", () => {
  const nov = [
    n("1", "2026-11-19", "Caducó", "mala", 3), n("1", "2026-11-19", "Se archivó", "mala", 4),   // mismo día: gana la posterior
    n("2", "2026-11-18", "Se presentó", "tramite", 0), n("2", "2026-11-18", "Aprobado", "buena", 2),
    n("2", "2026-11-20", "Comunicado al Ejecutivo", "tramite", 3),                              // más nueva pero de rutina
    n("3", "2026-11-01", "Aprobado", "buena", 1),                                                // fuera de la semana
  ];
  const m = conNovedad(nov, HOY);
  assert.equal(m.get("1").corto, "Se archivó");
  assert.equal(m.get("2").corto, "Aprobado");
  assert.equal(m.has("3"), false);
  assert.deepEqual(novedadesRecientes(nov, HOY).map((x) => x.numero), ["1", "2"]);
});

test("agruparNovedades separa buenas, malas y trámite", () => {
  const g = agruparNovedades([n("1", HOY, "Aprobado", "buena"), n("2", HOY, "Caducó", "mala"), n("3", HOY, "Pasó a comisión", "tramite"), n("4", HOY, "x")]);
  assert.deepEqual([g.buenas.length, g.malas.length, g.tramite.length], [1, 1, 2]);
});

import { iniciadosPor } from "../sitio/js/logica.js";

test("iniciadosPor deja solo los proyectos que el legislador inició", () => {
  const xs = [{ numero: "1", principal: "ferrero" }, { numero: "2", principal: "bria" }, { numero: "3", principal: null }];
  assert.deepEqual(iniciadosPor(xs, "ferrero").map((x) => x.numero), ["1"]);
});

import { claveSesion } from "../sitio/js/logica.js";

test("claveSesion arma la misma clave que el recolector", () => {
  assert.equal(claveSesion("Sesión Ordinaria 21 del Período 147"), "147-21-ordinaria");
  assert.equal(claveSesion("Sesión Especial 3 del Período 148"), "148-3-especial");
  assert.equal(claveSesion(null), null);
});
