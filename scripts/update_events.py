"""Normalize Madrid City Council's official CSV into a compact public event feed."""
import csv, datetime as dt, io, json, pathlib, re, urllib.request, unicodedata
from zoneinfo import ZoneInfo
SOURCE='https://datos.madrid.es/dataset/206974-0-agenda-eventos-culturales-100/resource/206974-4-agenda-eventos-culturales-100-csv/download/206974-4-agenda-eventos-culturales-100-csv.csv'
ROOT=pathlib.Path(__file__).resolve().parents[1]
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',str(s or '')) if not unicodedata.combining(c)).lower()
def parse_date(s):
    s=str(s or '').strip()
    for fmt in ('%Y-%m-%d','%d/%m/%Y','%d-%m-%Y'):
        try: return dt.datetime.strptime(s[:10],fmt).date()
        except ValueError: pass
    return None
def classify(s):
    s=norm(s)
    for category,pattern in [('cinema',r'cine|film|proyeccion|audiovisual|documental|cortometraje'),('art',r'exposicion|fotografia|arte contemporaneo|pintura|escultura|museo'),('learning',r'conferencia|taller|lectura|literatura|libro|tertulia|curso|charla|ciencia|filosofia'),('music',r'concierto|musica|teatro|danza|opera|recital|flamenco|espectaculo|jazz'),('outdoors',r'mercad|feria|ruta|sender|paseo|parque|jardin|naturaleza|visita guiada')]:
        if re.search(pattern,s): return category
    return 'other'
def parse_csv(raw,today):
    for enc in ('utf-8-sig','cp1252','latin-1'):
        try: content=raw.decode(enc); break
        except UnicodeDecodeError: continue
    dialect=csv.Sniffer().sniff(content[:12000],delimiters=';,\t')
    reader=csv.DictReader(io.StringIO(content),dialect=dialect)
    if not {'TITULO','FECHA','FECHA-FIN'}.issubset(set(reader.fieldnames or [])): raise ValueError(f'Unexpected official CSV headers: {reader.fieldnames}')
    events=[]; seen=set(); horizon=today+dt.timedelta(days=100)
    for row in reader:
        def get(key): return (row.get(key) or '').strip()
        title=get('TITULO'); start=parse_date(get('FECHA')); end=parse_date(get('FECHA-FIN')) or start
        venue=get('NOMBRE-INSTALACION'); street=' '.join(filter(None,[get('CLASE-VIAL-INSTALACION'),get('NOMBRE-VIA-INSTALACION'),get('NUM-INSTALACION')]))
        venue=', '.join(filter(None,[venue,street,get('DISTRITO-INSTALACION')]))
        url=next((x for x in [get('CONTENT-URL'),get('URL-ACTIVIDAD')] if x.startswith(('https://','http://'))),'')
        if not title or not start or not end or end<today or start>horizon or end<start or not venue or not url: continue
        # Prefer adult/general cultural discoveries, not children's activities or long-running registrations.
        if re.search(r'infantil|bebes|para ninos|campamento|ludoteca|escolar',norm(title+' '+get('AUDIENCIA'))): continue
        k=(title,venue,start,end,get('HORA'))
        if k in seen: continue
        seen.add(k)
        schedule='; '.join(filter(None,[get('HORA'),('Days: '+get('DIAS-SEMANA')) if get('DIAS-SEMANA') else '',('Excluded dates: '+get('DIAS-EXCLUIDOS')) if get('DIAS-EXCLUIDOS') else '']))
        events.append(dict(id=get('ID-EVENTO')+'-'+str(len(events)),title=title,venue=venue,start=start.isoformat(),end=end.isoformat(),category=classify(title+' '+get('TIPO')),url=url,free=norm(get('GRATUITO')) in ('1','true','si','yes'),price=get('PRECIO')[:240],schedule=schedule[:300]))
    if not events: raise ValueError('No usable current events; refusing to overwrite existing feed')
    return events

def main():
    now=dt.datetime.now(ZoneInfo('Europe/Madrid'))
    req=urllib.request.Request(SOURCE,headers={'User-Agent':'AntiBoringAdultClub/1.0 (public municipal data)'})
    with urllib.request.urlopen(req,timeout=60) as r: raw=r.read(20_000_000)
    events=parse_csv(raw,now.date()); dest=ROOT/'data/events.json'; temp=dest.with_suffix('.tmp'); temp.write_text(json.dumps(dict(updated_at=now.isoformat(),mode='municipal feed',source=SOURCE,events=events),ensure_ascii=False,separators=(',',':')),encoding='utf-8'); temp.replace(dest); print(f'Published {len(events)} listings')
if __name__=='__main__': main()
