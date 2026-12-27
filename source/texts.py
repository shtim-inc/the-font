"""Only needed to renew data/ (it is already here, so a build doesn't run this). Reads every word with nekudot of Tanach, Shas, Mishnah, the siddurim and
the rest of Sefaria's public export (about 2 GB, https://github.com/Sefaria/Sefaria-Export) and writes down which letters, with which marks, stand side by side. No text is kept."""
import json,re,html,urllib.request,urllib.parse
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
L=[];tok=None
for pre in ('json/Tanakh/','json/Mishnah/','json/Talmud/Bavli/','json/Liturgy/','json/Halakhah/Mishneh Torah/','json/Talmud/Yerushalmi/','json/Kabbalah/','json/Midrash/','json/Tosefta/','json/Musar/','json/Chasidut/'):
  t=''
  while 1:
    u='https://storage.googleapis.com/storage/v1/b/sefaria-export/o?fields=nextPageToken,items(name,size)&maxResults=1000&prefix='+urllib.parse.quote(pre)+('&pageToken='+urllib.parse.quote(t) if t else '')
    d=json.load(urllib.request.urlopen(u)); L+=[(i['name'],int(i['size'])) for i in d.get('items',[]) if '/Hebrew/' in i['name'] and i['name'].endswith('.json')]; t=d.get('nextPageToken')
    if not t: break
def grp(n,s):
  if 'merged.json' not in n: 
    if n.startswith('json/Tanakh/') and '/Tanakh/Torah' in n or 'Miqra according' in n: return 'Tanach' if 'Miqra' in n else None
    if n.startswith('json/Talmud/Bavli/') and 'Vocalized' in n: return 'Shas'
    return None
  p=n.split('/')
  if p[1]=='Tanakh': return 'Tanach' if p[2] in('Torah','Prophets','Writings') else 'Targum and Tanach commentary'
  if p[1]=='Talmud': return ('Shas' if len(p)==7 and p[3].startswith('Seder') else 'Talmud commentary') if p[2]=='Bavli' else 'Yerushalmi'
  if p[1]=='Mishnah': return 'Mishnah' if p[2].startswith('Seder') else 'Mishnah commentary'
  if p[1]=='Liturgy': return 'Siddur' if p[2] in('Siddur','Haggadah') else 'Other prayers'
  return p[1]
J=[(n,s,grp(n,s)) for n,s in L]; J=[j for j in J if j[2]]
print(Counter(j[2] for j in J),round(sum(j[1] for j in J)/1e6),'MB')
V=re.compile('[\u05b0-\u05bd\u05bf\u05c1\u05c2\u05c4\u05c5\u05c7\u0591-\u05ae]'); TAG=re.compile('<[^>]*>'); H=re.compile("[\u0591-\u05f4\u200d\u200c\u034f]+")
def walk(x):
  if isinstance(x,str): yield x
  elif isinstance(x,list):
    for y in x: yield from walk(y)
  elif isinstance(x,dict):
    for y in x.values(): yield from walk(y)
def one(j):
  n,s,g=j
  for k in range(4):
    try: d=json.load(urllib.request.urlopen('https://storage.googleapis.com/sefaria-export/'+urllib.parse.quote(n),timeout=90)); break
    except Exception as e: d=None
  if d is None: return g,None,n
  c=Counter()
  for t in walk(d.get('text')):
    for w in H.findall(html.unescape(TAG.sub('',t))):
      if V.search(w): c[w]+=1
  return g,c,n
R=defaultdict(Counter); bad=[]
with ThreadPoolExecutor(16) as p:
  for g,c,n in p.map(one,[j for j in J if j[1]<6e7]):
    if c is None: bad.append(n)
    else: R[g].update(c)
A=Counter()
for g,c in R.items(): A.update(c); print(g,'different words',len(c),'in all',sum(c.values()))
print('all',len(A),'failed',len(bad),bad[:5])
import data; data.write(A)
