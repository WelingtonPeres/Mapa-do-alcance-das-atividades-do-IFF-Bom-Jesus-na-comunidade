import csv,glob,re,unicodedata,collections
B="https://portal1.iff.edu.br/nossos-campi/bom-jesus-do-itabapoana/noticias/"
def norm(s):
    s=unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
    return re.sub(r'[^a-z0-9 ]',' ',s)
STOP=set("de da do das dos e em no na nos nas a o as os para por com um uma ao que se campus bom jesus iff iffluminense itabapoana 201c 201d".split())
def toks(s): return {t for t in norm(s.replace('-',' ')).split() if t not in STOP and len(t)>2}
cand=collections.defaultdict(set)
for f in glob.glob('/home/claude/links/p*.txt'):
    for l in open(f,encoding='utf8'):
        l=l.strip()
        if '|' not in l: continue
        d,s=l.split('|',1)
        if d.startswith('27/05/2015'): continue
        if not re.match(r'\d\d/\d\d/\d{4}$',d): continue
        cand[d].add(s.strip())
print(sum(len(v) for v in cand.values()),'slugs',len(cand),'datas')
rows=list(csv.DictReader(open('/home/claude/out3/atividades_iff_bom_jesus_v8.csv',encoding='utf-8-sig')))
def fmt(d):
    m=re.match(r'(\d{4})-(\d\d)-(\d\d)',d or '')
    if m: return f"{m[3]}/{m[2]}/{m[1]}"
    return d
stat=collections.Counter()
for r in rows:
    d=fmt(r['data']); cs=cand.get(d,set())
    r['link_noticia']='';r['link_confianca']='sem'
    if not cs: stat['sem_data']+=1; continue
    ti=toks(r['titulo']+' '+(r.get('observacao') or ''))
    sc=sorted(((len(ti&toks(c))/max(1,len(toks(c))) ,c) for c in cs),reverse=True)
    best,c=sc[0]
    if len(cs)==1:
        r['link_noticia']=B+c; r['link_confianca']='alta' if best>=0.2 else 'media'; stat[r['link_confianca']]+=1
    elif best>=0.4 and (len(sc)==1 or best-sc[1][0]>=0.1):
        r['link_noticia']=B+c; r['link_confianca']='alta' if best>=0.6 else 'media'; stat[r['link_confianca']]+=1
    elif best>0:
        r['link_noticia']=B+c; r['link_confianca']='baixa'; stat['baixa']+=1
    else: stat['sem_match']+=1
print(stat, len(rows))
fields=list(rows[0].keys())
w=csv.DictWriter(open('/home/claude/out3/atividades_iff_bom_jesus_v9.csv','w',newline='',encoding='utf-8-sig'),fieldnames=fields)
w.writeheader(); w.writerows(rows)
byy=collections.Counter((r['ano'],r['link_confianca']) for r in rows)
for y in sorted({r['ano'] for r in rows}): print(y,{k:byy[(y,k)] for k in ('alta','media','baixa','sem')})
