import * as amplitude from '@amplitude/analytics-browser';
import { sessionReplayPlugin } from '@amplitude/plugin-session-replay-browser';
// DemoBot uses the public browser SDK bridge for setUser and identify steps.
window.amplitude = amplitude;
export const API_KEY = '636dd17c9bca125fb4a095160ce53597';
let ready = false;
const queue = [];
export const identifiant = localStorage.getItem('mtx_utilisateur') || `visiteur_${crypto.randomUUID()}`;
localStorage.setItem('mtx_utilisateur', identifiant);
export const contexte = {source_donnees:'Site de demonstration', environnement:'Demonstration', version_formulaire:'Parcours guide V1', langue_interface:'Francais'};
export function suivre(nom, proprietes={}) {
  const payload = {...contexte,...proprietes};
  if(ready) amplitude.track(nom,payload); else queue.push([nom,payload]);
  window.dispatchEvent(new CustomEvent('evenement-demo',{detail:{nom,proprietes:payload}}));
}
export function profil(props) {
  Object.assign(contexte, props);
  const identify = new amplitude.Identify();
  Object.entries(props).forEach(([k,v])=>identify.set(k,v));
  amplitude.identify(identify);
}
amplitude.add(sessionReplayPlugin({sampleRate:1, privacyConfig:{defaultMaskLevel:'medium'}}));
amplitude.init(API_KEY, identifiant, {autocapture:false, defaultTracking:false, serverZone:'US', trackingOptions:{ipAddress:false}, flushIntervalMillis:1000}).promise.then(()=>{
 ready=true; amplitude.identify(new amplitude.Identify().set('environnement','Demonstration').set('langue_interface','Francais'));
 queue.splice(0).forEach(([n,p])=>amplitude.track(n,p));
 document.documentElement.dataset.analytics='pret';
}).catch(()=>{document.documentElement.dataset.analytics='indisponible';});
window.addEventListener('pagehide',()=>amplitude.flush());
export {amplitude};
