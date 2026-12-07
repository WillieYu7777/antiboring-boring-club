"""Append-only curiosity archive. GitHub Models generates prompts; Wikipedia supplies named factual leads."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import hashlib, json, os, re, sys, unicodedata
from difflib import SequenceMatcher
from urllib.request import Request, urlopen
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
PATH = ROOT / 'data/ideas.json'
INTERVAL = {'0':1,'1':1,'2':2,'3':7,'4':7,'5':2,'6':7,'7':1,'now':1,'travel:spain':7,'travel:south':7,'travel:europe':7,'travel:world':7}
BRIEF = {
 '0':'one genuinely bizarre real science, history, linguistics, literature or art rabbit hole; pair it with an eccentric concrete investigation or experiment using ordinary safe materials; supply exact English Wikipedia page title in source_title',
 '1':'one unsettling, intellectually audacious hypothetical with a specific strange premise and an unexpected consequence; invite the reader to argue both sides, not just reflect vaguely',
 '2':'one story-worthy first-time adventure with an unusual rule, physical action and an unpredictable outcome; suggest a specific example or method, not a generic class, hobby or venue',
 '3':'one real lesser-known dark aesthetic cult, gothic, experimental, surrealist or psychological film; exact English Wikipedia film page title including disambiguator; invent an unusual screening ritual or creative mission inspired by its aesthetics, without unsupported plot claims',
 '4':'one real publicly visitable named Madrid park, museum, historic garden or cultural site; exact English Wikipedia page title; give the visit a surprising mission with a concrete constraint, not simply look around; no hours or access claims',
 '5':'one delightfully absurd real-world creative project with a tangible artifact, concrete materials, a strange premise and a reason someone might tell the story later',
 '6':'one oddly specific beginner skill with concrete safe steps and specific terms to look up; give it a ridiculous but practical field test or mini performance, no invented links',
 '7':'one provocative intellectual assumption to reverse, with an unconventional experiment or debate that actually tests it; distinguish speculation from established facts',
 'now':'two spontaneous, tiny, free and kind real-life micro-adventures (10 seconds–5 minutes); take an unexpected real action or invite an organic moment of serendipity rather than merely imagine, notice, name, or journal; social interactions must be optional, brief and welcome; no touching others or private property',
 'travel:spain':'one real lesser-known destination in Spain; exact English Wikipedia place page title, country Spain, one specified mood; turn it into an eccentric day-trip or weekend expedition with an unusual travel rule, mission or tangible outcome, not just sightseeing',
 'travel:south':'one real lesser-known destination in Southern Europe excluding Spain (Portugal, Italy, Greece, Croatia, Slovenia, Malta, Montenegro, Albania, North Macedonia, Bosnia and Herzegovina, Serbia, or Cyprus); exact English Wikipedia place page title, country, mood; devise an unusual multi-stop or themed journey, not a conventional itinerary',
 'travel:europe':'one real lesser-known destination in Europe excluding Spain and the southern countries above; exact English Wikipedia place page title, country, mood; suggest a memorable expedition with a creative transport constraint or strange collecting rule',
 'travel:world':'one real lesser-known destination outside Europe; exact English Wikipedia place page title, country, mood; suggest an extraordinary purpose for a trip, such as following an artistic movement, geological curiosity or peculiar cultural trail',
}
CHAOS_BRIEF = """You are an eccentric expedition designer, not a wellness blogger. Aim for playful, story-worthy unpredictability: a person should be able to tell a friend what actually happened afterwards. Bold does not mean dangerous, expensive, illegal or intrusive. Choose an unexpected combination of a real action, a strange rule, and an outcome that isn't entirely predetermined. Vary scale from tiny public-life encounters to weekend escapades and ambitious multi-day projects. Make every suggestion concrete enough to start; include an actionable first step in hint. Prefer tactile experiments, surprising journeys, odd cultural encounters, obscure research and creative artifacts to generic advice. Avoid routine sightseeing, ordinary museum visits, journaling, gratitude exercises, generic walks, basic hobby suggestions and simply naming or noticing an object unless part of a genuinely unusual mission. Do not copy these calibration examples: build a five-euro cabinet of curiosities from a flea market; plan a multi-country trip only by scheduled public buses with a verified return option; recreate a silent-film scene using household objects; conduct a miniature taste expedition across three independent bakeries; carry a tiny handmade passport and give it a stamp at each stop of a preplanned local transport adventure. Travel suggestions are inspiration only: do not claim routes, ticket prices, schedules, safety, access or opening hours are verified. Encourage checking transport and return options, budget, daylight, weather, local rules and entry requirements before departure. Keep public interactions consensual, low-pressure and respectful; never encourage trespassing, dangerous stunts, harassment, intoxication, or abandoning essential plans. Keep the dark aesthetic and intellectual curiosity; reject safe-but-bland content, not reasonable safeguards."""

SOUTH={'Portugal','Italy','Greece','Croatia','Slovenia','Malta','Montenegro','Albania','North Macedonia','Bosnia and Herzegovina','Serbia','Cyprus','Andorra','San Marino','Vatican City'}
EUROPE=SOUTH|{'Spain','France','Germany','United Kingdom','Ireland','Iceland','Norway','Sweden','Finland','Denmark','Netherlands','Belgium','Luxembourg','Switzerland','Austria','Poland','Czech Republic','Czechia','Slovakia','Hungary','Romania','Bulgaria','Estonia','Latvia','Lithuania','Ukraine','Belarus','Moldova','Russia','Liechtenstein','Monaco','Kosovo','Turkey','Türkiye','Georgia','Armenia','Azerbaijan'}
MOODS={'Gothic & folklore','Otherworldly nature','Art & literature','Odd architecture','Slow travel'}
FACT={'0','3','4'}

def norm(s):
 return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if c.isalnum())

def close(a,b):
 a,b=norm(a),norm(b)
 return bool(a and b and (a==b or (min(len(a),len(b))>=12 and SequenceMatcher(None,a,b).ratio()>=.88)))

def fetch_json(url, payload=None, token=None):
 headers={'User-Agent':'AntiBoringAdultClub/1.0 (https://github.com/WillieYu7777/antiboring-boring-club)','Accept':'application/json'}
 if token: headers['Authorization']='Bearer '+token
 if payload is not None: headers['Content-Type']='application/json'
 req=Request(url,data=None if payload is None else json.dumps(payload).encode(),headers=headers)
 with urlopen(req,timeout=35) as response:
  return json.load(response)

def wiki(title):
 if not title or len(title)>180: return None
 params={'action':'query','format':'json','formatversion':'2','prop':'extracts|pageprops|info','inprop':'url','exintro':'1','explaintext':'1','exsentences':'2','redirects':'1','titles':title}
 pages=fetch_json('https://en.wikipedia.org/w/api.php?'+urlencode(params)).get('query',{}).get('pages',[])
 if len(pages)!=1: return None
 p=pages[0]
 if p.get('missing') or p.get('invalid') or 'disambiguation' in p.get('pageprops',{}): return None
 extract=' '.join(p.get('extract','').split())
 if len(extract)<45 or not p.get('fullurl','').startswith('https://en.wikipedia.org/'): return None
 return {'title':p['title'],'url':p['fullurl'],'extract':extract[:500]}

def source_ok(deck,p,country):
 s=(p['title']+' '+p['extract']).lower()
 if deck=='3': return bool(re.search(r'\bfilm\b',s) and re.search(r'\b(?:18|19|20)\d{2}\b',s))
 if deck=='4': return 'madrid' in s and bool(re.search(r'\b(park|garden|museum|palace|library|centre|center|church|monastery|theatre|cemetery|square)\b',s))
 if deck.startswith('travel:'):
  r=deck.split(':')[1]
  if not country or country.lower() not in s: return False
  if r=='spain': good=country=='Spain'
  elif r=='south': good=country in SOUTH
  elif r=='europe': good=country in EUROPE-SOUTH-{'Spain'}
  else: good=country not in EUROPE
  return good and bool(re.search(r'\b(town|city|village|island|park|region|peninsula|mountain|valley|municipality|district|museum|garden|site|castle|palace|archipelago|desert|lake|cave|forest|river|temple|monastery|waterfall|coast|national park)\b',s))
 return True

def clean(x,n):
 return ' '.join(x.split())[:n] if isinstance(x,str) else ''

def base_decks():
 s=(ROOT/'index.html').read_text()
 def read(k): return json.JSONDecoder().raw_decode(s.split('const '+k+'=',1)[1])[0]
 g=read('groups'); n=read('nowItems'); t=read('travelCards')
 return {**{str(i):[a[0] for a in x['items']] for i,x in enumerate(g)},'now':[a[0] for a in n],**{'travel:'+r:[x['name'].split(',')[0] for x in t if x['region']==r] for r in ['spain','south','europe','world']}}

def validate(row,deck,existing,day,lookup=wiki):
 if not isinstance(row,dict): return None
 title=clean(row.get('title'),120); desc=clean(row.get('description'),420); hint=clean(row.get('hint'),220)
 if not title or len(desc)<25: return None
 if deck!='now' and deck not in FACT and not deck.startswith('travel:') and len(hint)<10: return None
 source=None; country=clean(row.get('country'),60); mood=clean(row.get('mood'),60)
 if deck in FACT or deck.startswith('travel:'):
  try: source=lookup(clean(row.get('source_title'),180))
  except Exception: return None
  if not source or not source_ok(deck,source,country): return None
  title=source['title']
  if deck.startswith('travel:') and mood not in MOODS: return None
 if any(close(title,x) for x in existing): return None
 uid=hashlib.sha256((deck+'|'+norm(title)).encode()).hexdigest()[:20]
 card={'id':uid,'deck':deck,'title':title,'description':desc,'hint':hint,'date':day,'origin':'AI-generated inspiration'}
 if source:
  card['source']=source
  card['origin']='AI prompt + Wikipedia reference'
 if deck.startswith('travel:'): card.update(country=country,mood=mood)
 return card

def generate(archive, today, base, token):
 due=[k for k,v in INTERVAL.items() if not archive['last_success'].get(k) or (today-datetime.fromisoformat(archive['last_success'][k]).date()).days>=v]
 if not due: print('All decks up to date.'); return False
 existing={k:base[k]+[c['title'] for c in archive['cards'] if c['deck']==k] for k in due}
 prompt={'decks':{k:{'request':BRIEF[k],'avoid':existing[k][-16:]} for k in due},'moods':sorted(MOODS),'creative_direction':CHAOS_BRIEF,'format':'Return a JSON object {"ideas":[{"deck":"0","title":"...","description":"...","hint":"...","source_title":"...","country":"...","mood":"..."}]}. Return one per requested deck, two for now. Description is a concrete action, not an unsourced factual claim. Hint is a specific next step or search phrase, not an invented URL. Use empty strings for irrelevant fields. No medical advice, risky or intrusive behavior, invented events, prices, opening hours or availability. English. Delightful, specific, unusual, concise, non-repetitive. Real film and location names must be actual Wikipedia page titles.'}
 answer=fetch_json('https://models.github.ai/inference/chat/completions',{'model':os.getenv('IDEA_MODEL','openai/gpt-4.1-mini'),'messages':[{'role':'system','content':'You design eccentric, concrete adventures that become memorable stories. Follow the creative direction and safety constraints; reject generic lifestyle advice. Output only valid JSON.'},{'role':'user','content':json.dumps(prompt,ensure_ascii=False)}],'max_tokens':3000,'temperature':0.85,'response_format':{'type':'json_object'}},token)
 rows=json.loads(answer['choices'][0]['message']['content'])['ideas']
 if not isinstance(rows,list): raise ValueError('Model response is not a list')
 counts={}; day=today.isoformat()
 for r in rows[:30]:
  if not isinstance(r,dict): continue
  k=r.get('deck')
  if not isinstance(k,str) or k not in due or counts.get(k,0)>=(2 if k=='now' else 1): continue
  c=validate(r,k,existing[k],day)
  if not c: continue
  archive['cards'].append(c); existing[k].append(c['title']); counts[k]=counts.get(k,0)+1
  archive['last_success'][k]=day
 print('Accepted by deck:',counts)
 if not counts: return False
 archive['updated_at']=datetime.now(timezone.utc).isoformat(); return True

def main():
 token=os.environ.get('GITHUB_TOKEN')
 if not token: raise RuntimeError('No GitHub Models token supplied; previous archive preserved')
 archive=json.loads(PATH.read_text()); today=datetime.now(timezone.utc).date()
 if generate(archive,today,base_decks(),token):
  tmp=PATH.with_suffix('.tmp'); tmp.write_text(json.dumps(archive,ensure_ascii=False,indent=2)+'\n'); tmp.replace(PATH)

def self_test():
 base=base_decks(); assert len(base)==13 and all(base.values())
 mock=lambda x:{'title':'Test Film (1978 film)','extract':'Test Film is a 1978 experimental horror film.','url':'https://en.wikipedia.org/wiki/Test_Film'}
 row={'title':'A new movie','description':'Notice how shadows transform the room and sketch one frame.','hint':'Watch the opening scene.','source_title':'Test Film'}
 assert validate(row,'3',[],'2026-12-07',mock)
 assert not validate(row,'3',['Test Film (1978 film)'],'2026-12-07',mock)
 assert not validate(row,'4',[],'2026-12-07',mock)
 assert not validate(row,'3',[],'2026-12-07',lambda x:None)
 assert validate({'title':'Name a peculiar reflection','description':'Spot a reflection and give it a ridiculous title.'},'now',[],'2026-12-07')
 assert not source_ok('travel:south',{'title':'Madrid','extract':'A city in Spain'},'Spain')
 print('Generator validation self-test passed')

if __name__=='__main__':
 if '--self-test' in sys.argv: self_test()
 else: main()
