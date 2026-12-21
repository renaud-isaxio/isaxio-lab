// Compte les signataires du manifeste dans Resend (SIGNE_MANIFESTE = oui ou SOURCE = regles, non désinscrits).
// Usage : RESEND_API_KEY=re_... node _serveur/compter-signatures.mjs
// Le compteur du site reste masqué tant que SIGNATURES (dans _content/config.json) est sous SEUIL_SIGNATURES (100).
const cle = process.env.RESEND_API_KEY;
if (!cle) { console.error('Il manque RESEND_API_KEY.'); process.exit(1); }
const H = { Authorization: 'Bearer ' + cle };
const pause = (ms) => new Promise((r) => setTimeout(r, ms));
let apres = '', total = 0, signes = 0;
for (;;) {
  const r = await (await fetch('https://api.resend.com/contacts?limit=100' + (apres ? '&after=' + apres : ''), { headers: H })).json();
  for (const c of r.data || []) {
    total++;
    if (c.unsubscribed) continue;
    const d = await (await fetch('https://api.resend.com/contacts/' + c.id, { headers: H })).json();
    const pr = d.properties || {}, v = (x) => (x && typeof x === 'object' ? x.value : x); // Resend rend { value, type }
    if (v(pr.TEST) === 'oui') continue; // contacts de test (Renaud) : jamais comptés
    if (v(pr.SIGNE_MANIFESTE) === 'oui' || v(pr.SOURCE) === 'regles') signes++;
    await pause(220); // reste sous la limite d'appels de l'API
  }
  if (!r.has_more || !r.data?.length) break;
  apres = r.data[r.data.length - 1].id;
}
console.log(`${signes} signataire(s) du manifeste sur ${total} contact(s).` + (signes >= 100 ? ' Le seuil de 100 est atteint : mets SIGNATURES à jour dans _content/config.json.' : ''));
