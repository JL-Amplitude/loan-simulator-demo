import importlib.util, unittest
from datetime import datetime, timedelta, timezone
from collections import defaultdict
from pathlib import Path
spec=importlib.util.spec_from_file_location('generateur',Path(__file__).parents[1]/'scripts/donnees_demo.py')
g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
class DonneesTests(unittest.TestCase):
 def test_incremental_partition_and_ascii(self):
  end=int(datetime(2026,12,1,12,tzinfo=timezone.utc).timestamp()*1000); start=end-2*86400000; middle=start+92345678
  all_events,_=g.generate(start,end); a,_=g.generate(start,middle); b,_=g.generate(middle,end)
  self.assertEqual({e['insert_id'] for e in all_events},{e['insert_id'] for e in a+b})
  self.assertFalse({e['insert_id'] for e in a}&{e['insert_id'] for e in b});g.validate(all_events)
 def test_branch_order_and_correlated_story(self):
  day=datetime(2026,11,15).date(); count=defaultdict(lambda:[0,0])
  for i in range(600):
   events,feedback=g.parcours(day,i);names=[e['event_type'] for e in events];p=events[0]['user_properties'];ep=events[0]['event_properties']
   if p['type_emprunteur']=='A deux' and 'Charges validees' in names:self.assertIn('Coemprunteur valide',names)
   if p['type_emprunteur']=='Seul':self.assertNotIn('Coemprunteur valide',names)
   if p['statut_professionnel']!='Independant':self.assertFalse(any(e['event_properties'].get('etape')=='activite' for e in events))
   if 'Comparaison demandee' in names:self.assertLess(names.index('Simulation calculee'),names.index('Comparaison demandee'))
   key='aide' if 'Aide consultee' in names else 'sans_aide';count[key][0]+=1;count[key][1]+='Comparaison demandee' in names
   for row in feedback:self.assertEqual(row['id_utilisateur'],events[0]['user_id']);self.assertTrue(g.ascii_only(row))
  self.assertGreater(count['aide'][1]/count['aide'][0],count['sans_aide'][1]/count['sans_aide'][0])
if __name__=='__main__':unittest.main()
