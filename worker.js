// Worker de bernabeu.ulpio.app. La web es estática (public/), salvo /api/cambios, que
// guarda los cambios de partido entre personas en KV (binding CAMBIOS).
//
// Un cambio: `de` no puede ir a `partido` y se lo da a `para`. Si `para` le devuelve otro
// partido, va en `vuelta`; si aún no se sabe cuál, `vuelta` es null y queda como DEUDA de
// `para` con `de` hasta que alguien la salda. Nada se borra: deshacer marca `anulado`.
//
// El reparto del sorteo (reparto.json) no se toca: la web aplica estos cambios encima.

const PEOPLE = ["Pablo", "Víctor", "Jorge", "Alberto"];
const KEY = "cambios-2627";
const ID = /^[A-Z]\d{1,2}$/;
const MAX = 500;

const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status,
  headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
});
const error = (msg, status = 400) => json({ error: msg }, status);
const texto = s => String(s || "").replace(/\s+/g, " ").trim().slice(0, 140);

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname !== "/api/cambios") return env.ASSETS.fetch(req);

    const cambios = (await env.CAMBIOS.get(KEY, "json")) || [];
    if (req.method === "GET") return json({ cambios });
    if (req.method !== "POST") return error("Método no permitido", 405);
    // Solo desde la propia web.
    const origen = req.headers.get("origin");
    if (origen && origen !== url.origin) return error("Origen no permitido", 403);

    let b;
    try { b = await req.json(); } catch (e) { return error("Petición no válida"); }
    const ahora = new Date().toISOString();

    if (b.accion === "crear") {
      if (!PEOPLE.includes(b.de) || !PEOPLE.includes(b.para) || b.de === b.para) return error("Personas no válidas");
      if (!ID.test(b.partido)) return error("Partido no válido");
      if (b.vuelta && (!ID.test(b.vuelta) || b.vuelta === b.partido)) return error("Partido de vuelta no válido");
      if (cambios.length >= MAX) return error("Demasiados cambios guardados", 409);
      cambios.push({
        id: crypto.randomUUID().slice(0, 8), creado: ahora,
        de: b.de, para: b.para, partido: b.partido, vuelta: b.vuelta || null,
        motivo: texto(b.motivo), anulado: false,
      });
    } else if (b.accion === "saldar" || b.accion === "anular") {
      const c = cambios.find(x => x.id === b.id);
      if (!c || c.anulado) return error("Ese cambio no existe", 404);
      if (b.accion === "anular") {
        c.anulado = true; c.anuladoEn = ahora;
      } else {
        if (c.vuelta) return error("Esa deuda ya está saldada", 409);
        if (!ID.test(b.vuelta) || b.vuelta === c.partido) return error("Partido de vuelta no válido");
        c.vuelta = b.vuelta; c.saldado = ahora;
      }
    } else {
      return error("Acción desconocida");
    }

    await env.CAMBIOS.put(KEY, JSON.stringify(cambios));
    return json({ cambios });
  },
};
