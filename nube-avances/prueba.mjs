// Prueba el guardado con un Google de mentira (llaves propias). En una terminal, desde nube-avances/:
//   npx wrangler@4 dev --port 8799 --var GOOGLE_CLIENTE:prueba --var GOOGLE_LLAVES:http://127.0.0.1:8798/llaves
// y en otra: node nube-avances/prueba.mjs   (con --sirve se queda firmando credenciales, para el tramo aparatos con NUBE_PRUEBA=http://127.0.0.1:8799)
import assert from "node:assert/strict"; import { createServer } from "node:http"; import { generateKeyPairSync, createSign, createHash, randomBytes } from "node:crypto";
const N = "http://127.0.0.1:8799", par = () => generateKeyPairSync("rsa", { modulusLength: 2048 }), K = par(), otra = par(), b = x => Buffer.from(typeof x === "string" ? x : JSON.stringify(x)).toString("base64url"), kid = randomBytes(6).toString("hex");
const firma = (d, k = K, c = {}) => { const t = b({ alg: "RS256", kid, ...c }) + "." + b({ iss: "https://accounts.google.com", aud: "prueba", iat: Math.floor(Date.now() / 1000), exp: Math.floor(Date.now() / 1000) + 3600, email_verified: true, ...d }); return t + "." + createSign("RSA-SHA256").update(t).sign(k.privateKey).toString("base64url"); };
const srv = createServer((q, r) => { const u = new URL(q.url, N); r.end(u.pathname === "/llaves" ? JSON.stringify({ keys: [{ ...K.publicKey.export({ format: "jwk" }), kid }] }) : firma({ sub: u.searchParams.get("email"), email: u.searchParams.get("email"), nonce: u.searchParams.get("nonce") })); }).listen(8798);
const pide = async (ruta, o = {}, c, v = 0) => { const r = await fetch(N + ruta, { ...o, headers: { ...(c ? { authorization: "Bearer " + c } : {}), "x-version": String(v) } }); return { s: r.status, v: +r.headers.get("x-version"), t: await r.text() }; }, post = (ruta, o, c) => pide(ruta, { method: "POST", body: JSON.stringify(o) }, c);
const boleto = () => { const s = randomBytes(32).toString("base64url"); return { s, n: createHash("sha256").update(s).digest("hex") }; };
const entra = async (sub, email = sub + "@x.co") => { const q = boleto(); assert.equal((await post("/entrar", { credencial: firma({ sub, email, nonce: q.n }) })).s, 200); const r = await post("/boleto", { secreto: q.s }); assert.equal(r.s, 200); return JSON.parse(r.t); };
if (!process.argv.includes("--sirve")) {
  const id = randomBytes(4).toString("hex"), q = boleto(), bien = { sub: "a" + id, email: "a@x.co", nonce: q.n };
  // credenciales que no valen: firma ajena, otra app, vieja, vencida, sin correo confirmado, otro emisor, sin firma, algoritmo cambiado, resumen raro
  for (const [n, t] of Object.entries({ firma: firma(bien, otra), app: firma({ ...bien, aud: "otra" }), vieja: firma({ ...bien, iat: 1e9 }), vencida: firma({ ...bien, exp: 1e9 }), correo: firma({ ...bien, email_verified: false }), emisor: firma({ ...bien, iss: "https://malo.co" }), nada: "", sinfirma: b({ alg: "none" }) + "." + b(bien) + ".", alg: firma(bien, K, { alg: "HS256" }), kid: firma(bien, K, { kid: "x" }), nonce: firma({ ...bien, nonce: "1" }) })) assert.equal((await post("/entrar", { credencial: t })).s, 401, n);
  const cambiada = firma(bien).split("."); cambiada[1] = b({ ...JSON.parse(Buffer.from(cambiada[1], "base64url")), email: "otro@x.co", sub: "otro" }); assert.equal((await post("/entrar", { credencial: cambiada.join(".") })).s, 401);
  assert.equal((await post("/boleto", { secreto: q.s })).s, 204); const t = firma(bien); assert.equal((await post("/entrar", { credencial: t })).s, 200); assert.equal((await post("/entrar", { credencial: t })).s, 409);
  assert.equal((await post("/boleto", { secreto: boleto().s })).s, 204); assert.equal((await post("/boleto", { secreto: q.n })).s, 400); const A = JSON.parse((await post("/boleto", { secreto: q.s })).t); assert.equal(A.m, "a@x.co");
  assert.equal((await post("/boleto", { secreto: q.s })).s, 204); assert.equal((await post("/entrar", { credencial: t })).s, 409); // ni el boleto ni la credencial sirven dos veces
  const put = (c, v, d) => pide("/avance", { method: "PUT", body: d }, c, v), get = (c, v) => pide("/avance", {}, c, v);
  assert.equal((await get()).s, 401); assert.equal((await get(boleto().s)).s, 401); assert.equal((await get(A.c)).s, 404); assert.equal((await put(A.c, 0, '{"a":"ñ"}')).v, 1); assert.equal((await put(A.c, 0, "{}")).s, 409); assert.equal((await get(A.c, 1)).s, 304);
  const A2 = await entra("a" + id, "a@x.co"), B = await entra("b" + id, "a@x.co"); assert.equal(A2.u, A.u); assert.equal((await get(A2.c)).t, '{"a":"ñ"}'); // el mismo usuario en otro aparato
  assert.notEqual(B.u, A.u); assert.equal((await get(B.c)).s, 404); // otra persona no ve nada, aunque diga el mismo correo
  const g = '{"a":"' + "x".repeat(2e6) + '"}'; assert.equal((await put(A2.c, 1, g)).v, 2); assert.equal((await get(A.c, 1)).t, g); assert.equal((await put(A.c, 2, '{"a":"' + "x".repeat(3e6) + '"}')).s, 413);
  assert.equal((await post("/salir", {}, A.c)).s, 204); assert.equal((await get(A.c)).s, 401); assert.equal((await get(A2.c)).s, 200); console.log("Todo OK"); srv.close();
}
