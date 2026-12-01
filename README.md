# Simulateur immobilier - Demonstration Amplitude

Prototype inspire du parcours public Meilleurtaux. Environnement de demonstration independant, donnees et offres fictives. Aucun dossier n est transmis a une banque.

- Site : https://jl-amplitude.github.io/loan-simulator-demo/
- Tableau de bord : https://app.amplitude.com/analytics/loan-comparator-demo/dashboard/gtymp5zu
- Organisation : 515346, loan-comparator-demo
- Projet Analytics et Session Replay : 922911
- AI Feedback : source `d2jZw4jPmfm0Ju3KmAfIo`
- Application : JavaScript, Vite, SDK Amplitude Analytics et plugin Session Replay.
- Interface, evenements et proprietes metier : francais sans accents. Les champs techniques reserves du SDK/API conservent leurs noms imposes par Amplitude.

## Utiliser le site

Le parcours contient le projet, le bien, le financement, les emprunteurs, la profession, les revenus, les charges et les coordonnees fictives. Une activite independante ajoute une etape avec anciennete et bilans. Un projet a deux ajoute le coemprunteur. On peut revenir sur ses revenus, ouvrir une aide, sauvegarder, reprendre, ajuster le financement, comparer deux ou trois exemples puis demander une comparaison personnalisee fictive.

Utiliser `Camille`, `camille@example.com`, `0600000000` pour les coordonnees. Les champs de saisie sont masques dans Session Replay. Les evenements de parcours transmettent des noms de champs et du contexte metier, sans valeurs de revenus, de budget ou de coordonnees. Le commentaire libre est transmis uniquement lors de l envoi volontaire d un avis.

La sauvegarde est locale au navigateur. Elle ne synchronise pas les appareils. Les donnees historiques incluent des reprises sur plusieurs sessions, sur le meme identifiant utilisateur. Les sessions synthetiques HTTP ne produisent pas de replays : seuls les passages reels dans le site, manuels ou via un bot, le permettent.

## Lancer localement

Prerequis : Node.js 22.12+ ou 24+, Python 3.10+ avec base de fuseaux horaires. Le generateur utilise uniquement la bibliotheque standard Python.

```sh
cd /Users/juanluissanchez/Documents/Datos/Amplitude-Apps/loan-simulator-demo
npm ci
npm run dev
```

En environnement avec cache npm non accessible : `npm ci --cache /private/tmp/loan-simulator-npm-cache`.

## Actualiser les donnees depuis Mac Terminal

Sur cette machine, le premier historique est deja envoye. Conserver le dossier `.data/` : il contient le point de reprise et le registre durable des envois.

```sh
cd /Users/juanluissanchez/Documents/Datos/Amplitude-Apps/loan-simulator-demo
python3 scripts/donnees_demo.py topup --send
```

Le programme actualise Analytics et AI Feedback jusqu au moment de son lancement. Si des avis sont a envoyer, il demande la cle secrete du projet avec saisie masquee. Cette cle n est pas sauvegardee. On peut aussi fournir `AMPLITUDE_SECRET_KEY` dans l environnement du processus. Ne jamais mettre cette cle dans le site, dans le code ou dans Git. La cle API publique de collecte est deja configuree.

- Sans `--send` : export local et bilan uniquement, aucun envoi ni changement du point de reprise.
- Les nouveaux utilisateurs sont generes chaque jour, environ 33 par jour, avec les memes mecanismes de friction et d aide.
- La fenetre initiale couvre 30 jours glissants ; les topups ajoutent les intervalles suivants, sans effacer l historique.
- Les parcours et identifiants sont deterministes par date et utilisateur. Les dates sont en millisecondes pour Analytics et au format UTC ISO avec Z pour AI Feedback.
- Le registre SQLite ignore les evenements et avis deja envoyes. Les identifiants `insert_id` protegent egalement les reprises d envoi a court terme cote Amplitude. AI Feedback utilise des `unique_id` stables et des upserts.
- Les lots valides sont journalises ; le point de reprise avance uniquement apres succes des deux imports. Une erreur permet de relancer la meme commande. Un verrou empeche deux executions simultanees.
- Ne pas supprimer `.data`, changer les graines ou modifier la version du generateur pour refaire un historique sur le meme projet. Cela demande une strategie de migration distincte.
- Chaque execution produit `.data/exports/<debut>-<fin>/evenements.jsonl`, `avis_ia.csv` et `bilan.json`.
- `python3 scripts/donnees_demo.py feedback --send` renvoie les avis du dernier export, en ignorant ceux deja envoyes.
- Pour initialiser une nouvelle copie avec son propre etat : `python3 scripts/donnees_demo.py backfill --send`. Ne pas executer ce premier chargement depuis plusieurs copies independantes du meme projet.

Les actions reelles du site envoient `Avis envoye` a Analytics. Leur routage automatique vers AI Feedback necessiterait un backend avec authentification ; aucune cle secrete n est exposee dans GitHub Pages. Le generateur local alimente directement AI Feedback avec les avis synthetiques.

## Histoire des donnees

L historique initial compte 46 385 evenements pour 1 019 utilisateurs actifs dans la fenetre et 422 avis. Environ 1 000 nouveaux profils entrent sur 30 jours ; quelques reprises proviennent du debut de la fenetre et expliquent la difference de population. Une personne peut avoir commence avant la borne d analyse.

Les situations suivantes sont volontairement correlees aux resultats :

- Difficultes de saisie et erreurs plus frequentes sur mobile.
- Abandons sur la clarification des revenus independants.
- Etape et effort supplementaires pour le coemprunteur.
- Consultation d aide associee a une meilleure completion.
- Sauvegarde puis reprise 12 a 40 heures plus tard.
- Ajustement du financement avant comparaison.
- Dossiers qualifies par un CRM simule apres transmission.

Ces relations sont programmees pour la demonstration. Elles ne sont ni des observations sur les clients reels de Meilleurtaux, ni une preuve de causalite. Les taux de conversion varient selon les bornes, le filtre et la fenetre de conversion. Ne pas confondre temps ecoule et temps de saisie actif.

## Analyses et demonstration

- Parcours SPA : https://app.amplitude.com/analytics/loan-comparator-demo/chart/grtqp3ad
- Funnel principal : https://app.amplitude.com/analytics/loan-comparator-demo/chart/by4js384
- Profils professionnels : https://app.amplitude.com/analytics/loan-comparator-demo/chart/z1czfwqh
- Mobile / ordinateur : https://app.amplitude.com/analytics/loan-comparator-demo/chart/u2hntuw9
- Diagnostic et Conversion Drivers : https://app.amplitude.com/analytics/loan-comparator-demo/chart/yui3b7ti
- Erreurs par appareil : https://app.amplitude.com/analytics/loan-comparator-demo/chart/054qo5e7
- Aide et conversion : https://app.amplitude.com/analytics/loan-comparator-demo/chart/c3z4zpx1
- Erreurs et conversion : https://app.amplitude.com/analytics/loan-comparator-demo/chart/v6tk558j
- AI Feedback : https://app.amplitude.com/ai-feedback/loan-comparator-demo/
- Session Replay : https://app.amplitude.com/analytics/loan-comparator-demo/session-replay

Limite verifiee dans cette organisation : le bouton natif Conversion Drivers ouvre une demande de mise a niveau du plan Starter. Les donnees et le funnel de diagnostic sont prets ; il faut activer les droits de demonstration correspondants. Des analyses comparant les comportements d aide et d erreur offrent un support de demonstration descriptif.

Le funnel de diagnostic garde les proprietes constantes vides afin de faciliter l exploration des Conversion Drivers. Depuis une etape apres la premiere, ouvrir Microscope puis Explore Conversion Drivers. Examiner les evenements Aide consultee, Erreur de validation, Retour en arriere et Dossier sauvegarde entre le debut de la simulation et son calcul.

Global Chat est le Global Agent natif dans Amplitude. Il n est pas un faux chatbot embarque dans le site. Prompts de demonstration :

> Sur les 30 derniers jours, compare la conversion de Simulation commencee a Comparaison demandee sous 7 jours pour les salaries et les independants. Affiche les volumes et les graphiques utilises. Reponds en francais sans accents.

> Compare la conversion sur mobile et ordinateur. Quels evenements entre le debut de la simulation et son calcul sont associes aux abandons ? Separe observations et hypotheses. Ces donnees sont synthetiques.

> Resume les avis sur les revenus independants et le coemprunteur. Cite les avis sources et propose une hypothese de test, sans revendiquer de causalite.

Les 422 avis ont ete acceptes par l API et verifies dans l onglet Feedback. La generation des insights est asynchrone ; la vue New Insights etait encore vide au moment de la verification initiale.

## Session Replay et bot

Le plugin est ajoute avant l initialisation Analytics avec `sampleRate: 1`. Le SDK peut etre limite par la configuration distante, les quotas, les bloqueurs et le reseau. Un replay du site GitHub Pages a ete ouvert et verifie dans le lecteur Amplitude. Les champs sont masques ; les interactions et les etats de l application restent observables.

Parcours suggeres pour un bot futur :

1. Salarie seul : finir le formulaire, selectionner deux offres, comparer, demander la comparaison.
2. Independant a deux : consulter l aide sur les revenus, faire un retour depuis les charges, corriger, terminer.
3. Friction : saisir 0 dans les revenus, declencher la validation, corriger puis continuer.
4. Sauvegarde : sauvegarder sur les revenus, revenir a l accueil puis cliquer Mon dossier.
5. Comparaison : modifier la duree, revenir aux resultats, comparer trois offres.

Les boutons ont des libelles stables. Les controles utilisent `data-choice`, `data-offer`, `data-save`, `data-resume`, `data-help`, `data-compare` et `data-request`. Pour de nouveaux utilisateurs bot, utiliser de nouveaux contextes navigateur ; un simple rechargement conserve l identifiant et le dossier.

## Tester et republier

```sh
npm test
npm run publish:build
git add src scripts tests package.json package-lock.json docs README.md
git commit -m "Mettre a jour la demonstration"
git push origin main
```

GitHub Pages utilise la branche `main`, dossier `/docs`. Les routes SPA sont dans le hash pour eviter les erreurs 404. La construction fixe la base `/loan-simulator-demo/`. Le script de publication recopie les fichiers de `dist` dans `docs`.

## References

- https://www.meilleurtaux.com/
- https://www.meilleurtaux.com/demande-simulation/credit-immobilier/
- https://amplitude.com/docs/apis/analytics/http-v2
- https://amplitude.com/docs/apis/analytics/ai-feedback
- https://amplitude.com/docs/sdks/session-replay/browser/get-started
