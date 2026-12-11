// Parcours réel de la porte d'identité dans Chromium : admin sans session, connexion chez le
// (faux) fournisseur, retour sur la page demandée. curl ne voit pas les blocages de CSP : ce
// script, si. Usage : node connexion_navigateur.js https://admin.exemple.ml:PORT/admin/tableau
// Les noms exemple.ml et admin.exemple.ml sont dirigés vers 127.0.0.1.
// Derrière un proxy sortant (variable HTTPS_PROXY), lancer avec
// env -u HTTPS_PROXY -u https_proxy node connexion_navigateur.js … (sinon ERR_CONNECTION_RESET).
// Si require('playwright') échoue : NODE_PATH vers les modules globaux (propre à chaque machine).
const { chromium } = require('playwright');
(async () => {
  const adresse = process.argv[2];
  const b = await chromium.launch({ args: ['--no-proxy-server',
    '--host-resolver-rules=MAP admin.exemple.ml 127.0.0.1, MAP exemple.ml 127.0.0.1'] });
  const page = await (await b.newContext({ ignoreHTTPSErrors: true })).newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('CONSOLE', m.text().slice(0, 200)); });
  await page.goto(adresse);
  await page.waitForLoadState('networkidle');
  console.log('adresse finale :', page.url());
  console.log('reçu par l\'appli :', (await page.textContent('body')).replace(/\s+/g, ' ').slice(0, 300));
  await b.close();
})();
