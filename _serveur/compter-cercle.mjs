// Le Cercle Isaxio : combien d'inscrits sur la liste des membres fondateurs, par formule (brief du 22/12/2026, §5).
// Usage : RESEND_API_KEY=… node _serveur/compter-cercle.mjs   (lit les contacts, n'écrit rien, n'affiche aucune adresse)
const cle = process.env.RESEND_API_KEY;
if (!cle) { console.log('Usage : RESEND_API_KEY=… node _serveur/compter-cercle.mjs'); process.exit(1); }
const api = async (c) => (await fetch('https://api.resend.com' + c, { headers: { Authorization: 'Bearer ' + cle } })).json();
const v = (x) => String((x && typeof x === 'object' ? x.value : x) || '');
const n = { essentiel: 0, pro: 0 }; let apres = '', total = 0;
for (;;) {
  const page = await api('/contacts?limit=100' + (apres ? '&after=' + apres : ''));
  for (const c of page.data || []) {
    apres = c.id; total++;
    const pr = (await api('/contacts/' + encodeURIComponent(c.email))).properties || {};
    if (v(pr.SOURCE) === 'cercle' || v(pr.FORMULE)) { const f = v(pr.FORMULE); if (f in n) n[f]++; }
    await new Promise((ok) => setTimeout(ok, 550));
  }
  if (!page.has_more) break;
}
console.log(`Le Cercle, liste des fondateurs : ${n.essentiel + n.pro} inscrit(s) (Essentiel ${n.essentiel}, Pro ${n.pro}) sur ${total} contacts.`);
