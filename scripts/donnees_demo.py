#!/usr/bin/env python3
"""Donnees synthetiques deterministes et alimentation incrementale Amplitude."""
import argparse, csv, hashlib, json, os, random, sqlite3, sys, time, urllib.request, urllib.error
from pathlib import Path
from datetime import datetime, timedelta, timezone
from collections import Counter, defaultdict
from zoneinfo import ZoneInfo
ROOT=Path(__file__).resolve().parents[1]
STORE=ROOT/'.data'
API_KEY=os.environ.get('AMPLITUDE_API_KEY','636dd17c9bca125fb4a095160ce53597')
ENDPOINT='https://api2.amplitude.com/2/httpapi'
TZ=ZoneInfo('Europe/Paris')
VERSION='mtx-v1'
THEMES={
'revenus_independants':[
'Je suis independant et je ne sais pas si je dois saisir mon chiffre d affaires ou mon revenu net. Un exemple serait utile.',
'La question sur les bilans arrive sans explication. J ai mis ma simulation en pause pour chercher les documents.',
'Pour une profession liberale, la moyenne des revenus sur plusieurs annees est difficile a comprendre dans ce formulaire.',
'Je bloque sur le revenu mensuel de mon activite. Merci de preciser si les dividendes sont inclus.'
],
'coemprunteur':[
'Apres avoir ajoute mon conjoint, je dois renseigner de nombreux champs. Une progression propre au coemprunteur aiderait.',
'Nous empruntons a deux et nous ne savons pas si les charges doivent etre saisies une ou deux fois.',
'Le retour vers les revenus de mon conjoint manque de clarte. Nous avons peur de perdre les informations deja remplies.',
'Il faudrait expliquer les informations necessaires pour le second emprunteur avant de commencer.'
],
'erreur_mobile':[
'Sur mon telephone le champ de revenus refuse les espaces et je ne comprends pas le message d erreur.',
'Le clavier masque le bouton Continuer sur mobile. J ai essaye plusieurs fois avant de sauvegarder.',
'Le format du numero de telephone est trop strict. Le message devrait apparaitre a cote du champ.',
'Je reviens sur mes revenus et le formulaire me redemande une validation. Cette boucle est frustrante.'
],
'comparaison':[
'La mensualite est claire, mais je voudrais comparer le cout total avec les frais et l assurance.',
'J ai selectionne deux offres et je cherche encore la difference entre le taux et le cout total.',
'Il manque une explication des frais de dossier dans le tableau de comparaison.',
'Je voudrais garder ma comparaison pour en parler avec mon conjoint avant de demander un rappel.'
],
'sauvegarde':[
'J ai sauvegarde mon dossier sur mobile puis repris le lendemain. Cela m a permis de terminer sans tout ressaisir.',
'La reprise du dossier est pratique. Une confirmation plus visible de la sauvegarde me rassurerait.',
'Je ne peux pas finir en une seule fois. La sauvegarde de la simulation est essentielle pour mon projet.',
'Je veux retrouver mon dossier sur un autre appareil. La sauvegarde locale ne suffit pas pour mon usage.'
],
'aide_positive':[
'L aide sur les revenus independants donne enfin un exemple concret. J ai pu terminer ma simulation.',
'Les explications sur l apport sont simples et je peux corriger mon budget sans recommencer.',
'Apres avoir consulte l aide sur les charges, j ai compris les montants a declarer et demande une comparaison.',
'Les indications dans le formulaire m ont aide a preparer les informations du coemprunteur.'
],
'parcours_positif':[
'Le parcours est clair et les offres sont faciles a comparer. Je souhaite maintenant echanger avec un conseiller.',
'J apprecie de pouvoir modifier la duree du pret et revoir la mensualite avant de demander ma comparaison.',
'La distinction entre les etapes est rassurante. Je sais toujours ou en est mon projet immobilier.',
'Le resume de mon projet reste visible. Cela facilite la verification avant la demande de comparaison.'
]}

def stable(s):return int(hashlib.sha256(s.encode()).hexdigest()[:16],16)
def ident(s):return hashlib.sha256(s.encode()).hexdigest()
def ascii_only(x):
    if isinstance(x,str):return x.isascii()
    if isinstance(x,dict):return all(ascii_only(k) and ascii_only(v) for k,v in x.items())
    if isinstance(x,list):return all(ascii_only(v) for v in x)
    return True

def parcours(day,index):
    uid=f'demo_{day.isoformat()}_{index:03d}'
    rng=random.Random(stable(uid+VERSION))
    mobile=rng.random()<.64
    independent=rng.random()<.30
    couple=rng.random()<.43
    aided=rng.random()<(.48 if independent else .30)
    error=rng.random()<(.49 if mobile and independent else .28 if mobile else .13)
    resumed=rng.random()<.23
    loan_modified=rng.random()<.22
    props={'statut_professionnel':'Independant' if independent else 'Salarie','type_emprunteur':'A deux' if couple else 'Seul','appareil':'Mobile' if mobile else 'Ordinateur','canal_acquisition':rng.choices(['Recherche naturelle','Recherche payante','Acces direct','Courriel'],[.35,.32,.23,.1])[0],'region':rng.choice(['Ile-de-France','Auvergne-Rhone-Alpes','Occitanie','Nouvelle-Aquitaine','Provence-Alpes-Cote d Azur']),'langue_interface':'Francais','environnement':'Demonstration'}
    ctx={'id_dossier':f'dossier_{day.isoformat()}_{index:03d}','type_emprunteur':props['type_emprunteur'],'statut_professionnel':props['statut_professionnel'],'type_projet':rng.choice(['Acheter un bien']*7+['Construire','Renegocier mon pret','Faire des travaux']),'source_donnees':'Generation synthetique','environnement':'Demonstration','version_formulaire':'Parcours guide V1','langue_interface':'Francais','aide_consultee':'Non'}
    t=int((datetime.combine(day,datetime.min.time(),TZ)+timedelta(hours=rng.randint(7,21),minutes=rng.randint(0,59))).timestamp()*1000)
    sid=t
    events=[]
    def add(name,**kw):
        nonlocal t
        t+=rng.randint(3,19)*1000
        events.append({'user_id':uid,'device_id':f'appareil_{uid}','event_type':name,'time':t,'session_id':sid,'insert_id':ident(f'{VERSION}:{uid}:{len(events)}'),'user_properties':dict(props),'event_properties':{**ctx,**kw},'platform':'Web','country':'France','device_type':props['appareil']})
    add('Accueil consulte',etape='accueil')
    if rng.random()<.04:return events,[]
    add('Simulation commencee',etape='projet')
    probability=.77-(.18 if independent else 0)-(.08 if mobile else 0)-(.08 if couple else 0)+(.20 if aided else 0)-(.23 if error else 0)
    completes=rng.random()<probability
    stop=None if completes else rng.choices(['activite' if independent else 'revenus','coemprunteur' if couple else 'charges','coordonnees'],[.48,.22,.30])[0]
    sections=[('projet',['projet']),('bien',['bien','code_postal','usage']),('financement',['prix','apport','duree']),('emprunteurs',['emprunteurs']),('profession',['profession'])]
    if independent:sections.append(('activite',['anciennete','bilans']))
    sections.append(('revenus',['revenus']))
    if couple:sections.append(('coemprunteur',['profession_co','revenus_co']))
    sections.extend([('charges',['charges']),('coordonnees',['prenom','email','telephone','accord'])])
    for section,fields in sections:
        ctx['etape']=section
        add('Etape affichee')
        for f in fields:
            add('Choix selectionne' if f in ['projet','bien','emprunteurs','profession'] else 'Champ renseigne',champ=f,**({'valeur':ctx['type_projet'] if f=='projet' else props['type_emprunteur'] if f=='emprunteurs' else props['statut_professionnel'] if f=='profession' else 'Maison'} if f in ['projet','bien','emprunteurs','profession'] else {}))
        if section==('activite' if independent else 'revenus') and aided:
            ctx['aide_consultee']='Oui'
            add('Aide consultee',sujet_aide='Revenus independants' if independent else 'Financement immobilier')
        if error and section=='revenus':
            add('Erreur de validation',champ='revenus',code_erreur='Format invalide')
            if mobile:add('Erreur de validation',champ='revenus',code_erreur='Format invalide')
            add('Champ renseigne',champ='revenus')
        if section=='charges' and (error or rng.random()<.10):
            add('Retour en arriere',destination='revenus')
            ctx['etape']='revenus';add('Etape affichee');add('Champ renseigne',champ='revenus');add('Etape validee');add('Revenus valides')
            ctx['etape']='charges';add('Etape affichee')
        if section=='charges' and resumed:
            add('Dossier sauvegarde')
            t+=rng.randint(12,40)*3600000;sid=t
            add('Dossier repris');add('Etape affichee')
        if stop==section:
            if rng.random()<.20:add('Rappel demande')
            break
        add('Etape validee')
        special={'bien':'Projet precise','financement':'Financement valide','revenus':'Revenus valides','coemprunteur':'Coemprunteur valide','charges':'Charges validees','coordonnees':'Coordonnees validees'}
        if section in special:add(special[section])
    requested=False
    if completes:
        ctx['etape']='resultats';add('Etape affichee');add('Simulation calculee');add('Resultats consultes')
        if loan_modified:
            add('Financement modifie');ctx['etape']='financement';add('Etape affichee');add('Champ renseigne',champ='duree');add('Etape validee');add('Financement valide');ctx['etape']='resultats';add('Simulation calculee');add('Resultats consultes')
        if rng.random()<.86:
            add('Offre selectionnee',offre='Equilibre',selectionnee='Oui');add('Offre selectionnee',offre='Souplesse',selectionnee='Oui');add('Comparaison ouverte',nombre_offres=2)
            ctx['etape']='comparaison';add('Etape affichee')
            if rng.random()<(.79 if aided else .59):
                add('Comparaison demandee',nombre_offres=2);add('Dossier transmis');ctx['etape']='confirmation';add('Etape affichee');requested=True
                if rng.random()<.72:
                    t+=rng.randint(3,30)*3600000;sid=-1
                    add('Dossier qualifie',origine_validation='CRM simule')
    feedback=[]
    if rng.random()<.42:
        theme='aide_positive' if aided and requested else 'revenus_independants' if independent and not completes else 'erreur_mobile' if error and mobile else 'coemprunteur' if couple and not completes else 'sauvegarde' if resumed else 'comparaison' if completes and not requested else 'parcours_positif'
        note=rng.choice([4,5]) if theme in ['aide_positive','parcours_positif'] else rng.choice([1,2,3]) if theme in ['erreur_mobile','revenus_independants'] else rng.choice([2,3,4])
        feedback_sid=sid if sid!=-1 else t
        sid=feedback_sid
        # Avis sur un parcours termine : contenu genere et explicitement synthetique.
        text=rng.choice(THEMES[theme])+' '+rng.choice(['Je prepare mon premier achat.','Mon projet concerne une residence principale.','Je compare plusieurs solutions avant de decider.','Je souhaite avancer a mon rythme.'])
        add('Avis ouvert');add('Avis envoye',note=note,commentaire=text,theme_attendu=theme)
        feedback=[{'id_avis':f'avis_{uid}','avis':text,'date':datetime.fromtimestamp(t/1000,timezone.utc).isoformat(),'id_utilisateur':uid,'id_dossier':ctx['id_dossier'],'note':note,'theme_attendu':theme,'statut_professionnel':props['statut_professionnel'],'type_emprunteur':props['type_emprunteur'],'appareil':props['appareil'],'etape':ctx['etape'],'origine':'Demonstration synthetique'}]
    return events,feedback

def generate(start,end):
    events=[];feedback=[]
    day=datetime.fromtimestamp(start/1000,TZ).date()-timedelta(days=3)
    last=datetime.fromtimestamp(end/1000,TZ).date()
    while day<=last:
        for i in range(33+(day.toordinal()%3==0)):
            ee,ff=parcours(day,i)
            events.extend(e for e in ee if start<=e['time']<end)
            feedback.extend(f for f in ff if start<=int(datetime.fromisoformat(f['date']).timestamp()*1000)<end)
        day+=timedelta(days=1)
    return sorted(events,key=lambda e:(e['time'],e['insert_id'])),feedback

def validate(events):
    assert len({e['insert_id'] for e in events})==len(events),'Doublons'
    assert all(ascii_only(e) for e in events),'Valeur non ASCII'
    assert all(e['session_id']==-1 or e['session_id']<=e['time'] for e in events),'Session invalide'
    assert all(e['event_properties']['id_dossier'] for e in events)
    # No raw contact or financial values are transmitted.
    prohibited={'email','telephone','prenom','prix','apport','revenus','charges'}
    assert all(not prohibited.intersection(e['event_properties']) for e in events)

def atomic_json(path,obj):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(obj,indent=2,ensure_ascii=True));tmp.replace(path)

def upload(events,db):
    pending=[e for e in events if not db.execute('select 1 from envoyes where id=?',(e['insert_id'],)).fetchone()]
    for pos in range(0,len(pending),200):
        batch=pending[pos:pos+200]
        payload=json.dumps({'api_key':API_KEY,'events':batch}).encode()
        for attempt in range(7):
            try:
                request=urllib.request.Request(ENDPOINT,data=payload,headers={'Content-Type':'application/json'})
                with urllib.request.urlopen(request,timeout=60) as response:result=json.load(response)
                if result.get('code')!=200 or result.get('events_ingested')!=len(batch):raise RuntimeError('Reponse ingestion inattendue: '+str(result))
                break
            except urllib.error.HTTPError as error:
                body=error.read().decode()
                if error.code not in (408,429,500,502,503,504):raise RuntimeError(f'Ingestion refusee {error.code}: {body}') from error
                if attempt==6:raise
                time.sleep(min(2**attempt,30))
            except (TimeoutError,urllib.error.URLError):
                if attempt==6:raise
                time.sleep(min(2**attempt,30))
        db.executemany('insert or ignore into envoyes values (?)',[(e['insert_id'],) for e in batch]);db.commit()
        print(f'Evenements acceptes : {min(pos+len(batch),len(pending))}/{len(pending)}',flush=True)
        time.sleep(.15)
    return len(pending)

def upload_feedback(rows, db):
    import base64, getpass
    db.execute('create table if not exists avis_envoyes (id text primary key)')
    rows=[row for row in rows if not db.execute('select 1 from avis_envoyes where id=?',(row['id_avis'],)).fetchone()]
    if not rows:return 0
    secret=os.environ.get('AMPLITUDE_SECRET_KEY') or getpass.getpass('Cle secrete du projet Amplitude (saisie masquee, non sauvegardee) : ')
    if not secret:raise RuntimeError('Cle secrete necessaire pour AI Feedback. Aucune avance du point de reprise.')
    auth=base64.b64encode((API_KEY+':'+secret).encode()).decode()
    source=os.environ.get('AMPLITUDE_FEEDBACK_SOURCE_ID','d2jZw4jPmfm0Ju3KmAfIo')
    for pos in range(0,len(rows),50):
        batch=rows[pos:pos+50]
        items=[{'unique_id':r['id_avis'],'body':r['avis'],'author':'Emprunteur fictif','user_id':r['id_utilisateur'],'created_at':r['date'].replace('+00:00','Z'),'url':'https://jl-amplitude.github.io/loan-simulator-demo/#'+r['etape']} for r in batch]
        payload=json.dumps({'source_id':source,'items':items}).encode()
        for attempt in range(7):
            try:
                request=urllib.request.Request('https://amplitude.com/api/1/ai-feedback/ingest',data=payload,headers={'Content-Type':'application/json','Authorization':'Basic '+auth})
                with urllib.request.urlopen(request,timeout=60) as response:result=json.load(response)
                if result.get('failed',0) or result.get('ingested')!=len(batch):raise RuntimeError('Import AI Feedback incomplet: '+str(result))
                break
            except urllib.error.HTTPError as error:
                body=error.read().decode()
                if error.code not in (408,429,500,502,503,504):raise RuntimeError(f'AI Feedback refuse {error.code}: {body}') from error
                if attempt==6:raise
                time.sleep(min(2**attempt,30))
            except (TimeoutError,urllib.error.URLError):
                if attempt==6:raise
                time.sleep(min(2**attempt,30))
        db.executemany('insert or ignore into avis_envoyes values (?)',[(r['id_avis'],) for r in batch]);db.commit()
        print(f'Avis acceptes : {min(pos+len(batch),len(rows))}/{len(rows)}',flush=True)
    return len(rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['backfill','topup','validate','feedback'])
    parser.add_argument('--send',action='store_true',help='Envoyer a Amplitude. Sans cette option : generation locale uniquement.')
    parser.add_argument('--days',type=int,default=30)
    parser.add_argument('--until',help='Date ISO de fin exclusive, pour verification reproductible')
    args=parser.parse_args()
    STORE.mkdir(exist_ok=True)
    # Exclusive lock, with OS release on normal exit or process crash.
    import fcntl
    lock=(STORE/'execution.lock').open('w')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:sys.exit('Une alimentation est deja en cours.')
    statefile=STORE/'etat.json'
    state=json.loads(statefile.read_text()) if statefile.exists() else {}
    if args.mode=='feedback':
        if not state:sys.exit('Aucun export initial disponible.')
        with (Path(state['dernier_export'])/'avis_ia.csv').open() as f:rows=list(csv.DictReader(f))
        if args.send:
            db=sqlite3.connect(STORE/'envois.sqlite');upload_feedback(rows,db);db.close()
        else:print(f'{len(rows)} avis disponibles. Ajoutez --send pour envoyer.')
        return
    end=int((datetime.fromisoformat(args.until).astimezone(timezone.utc) if args.until else datetime.now(timezone.utc)).timestamp()*1000)
    if args.mode=='topup':
        if not state:sys.exit('Lancez d abord backfill --send pour initialiser le point de reprise.')
        if state['version']!=VERSION:sys.exit('Version du generateur differente du point de reprise.')
        start=state['fin_exclusive_ms']
    else:
        anchor=STORE/'debut_initial.json'
        initial=json.loads(anchor.read_text())['debut_ms'] if anchor.exists() else end-args.days*86400000
        start=state.get('debut_initial_ms',initial)
        if args.send and not anchor.exists():atomic_json(anchor,{'debut_ms':start})
    if start>=end:
        print('Aucune nouvelle periode a alimenter.');return
    events,feedback=generate(start,end);validate(events)
    stamp=f'{start}-{end}'
    folder=STORE/'exports'/stamp;folder.mkdir(parents=True,exist_ok=True)
    with (folder/'evenements.jsonl').open('w') as f:
        for e in events:f.write(json.dumps(e,ensure_ascii=True)+'\n')
    fields=['id_avis','avis','date','id_utilisateur','id_dossier','note','theme_attendu','statut_professionnel','type_emprunteur','appareil','etape','origine']
    with (folder/'avis_ia.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(feedback)
    counts=Counter(e['event_type'] for e in events)
    users=defaultdict(set)
    for e in events:users[e['event_type']].add(e['user_id'])
    stats={'debut':datetime.fromtimestamp(start/1000,timezone.utc).isoformat(),'fin_exclusive':datetime.fromtimestamp(end/1000,timezone.utc).isoformat(),'evenements':len(events),'utilisateurs':len({e['user_id'] for e in events}),'avis':len(feedback),'evenements_par_type':dict(counts),'utilisateurs_par_type':{k:len(v) for k,v in users.items()},'export':str(folder)}
    atomic_json(folder/'bilan.json',stats)
    print(json.dumps({k:v for k,v in stats.items() if not isinstance(v,dict)},indent=2),flush=True)
    if args.send:
        db=sqlite3.connect(STORE/'envois.sqlite');db.execute('create table if not exists envoyes (id text primary key)')
        sent=upload(events,db);upload_feedback(feedback,db);db.close()
        state={'version':VERSION,'projet':922911,'debut_initial_ms':state.get('debut_initial_ms',start),'fin_exclusive_ms':max(end,state.get('fin_exclusive_ms',0)),'dernier_export':str(folder),'derniere_execution':datetime.now(timezone.utc).isoformat()}
        atomic_json(statefile,state)
        print(f'Termine : {sent} evenements envoyes. Point de reprise mis a jour.')
    else:print('Simulation locale : aucune donnee envoyee, point de reprise inchange.')
if __name__=='__main__':main()
