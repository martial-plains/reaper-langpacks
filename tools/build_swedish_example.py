import re,json,glob
idx=json.load(open('sv_index.json',encoding='utf-8'))
M={}
for p in sorted(glob.glob('sv_out/*.tsv')):
    for l in open(p,encoding='utf-8'):
        l=l.rstrip('\n')
        if '\t' not in l: continue
        i,t=l.split('\t',1)
        if i in idx: M[idx[i]]=t.replace('­','')
print('map',len(M))
pat=re.compile(r'%(?:[-+#0]*\d*(?:\.\d+)?[sducxXfgeEi%])|\\[rntn0\']|\\\\')
toks=lambda s:pat.findall(s)
raw=open('new_template.ReaperLangPack','rb').read().decode('utf-8')
raw=raw.lstrip('﻿')
out=[];n=0;bad=[];stay=0;same=0;total=0
for l in raw.split('\n'):
    l=l.rstrip('\r')
    if l.startswith('#NAME:'): l='#NAME:Svenska (Swedish)'
    m=re.match(r';([0-9A-F]{16})=(.*)$',l)
    if m and not l.startswith(';^'):
        h,e=m.groups(); total+=1
        t=M.get(e)
        if t is None:
            r=e.rstrip(); 
            if r in M: t=M[r]+e[len(r):]
        if t:
            ok=toks(e)==toks(t) and e.count('&')==t.count('&') and e.count('\\t')==t.count('\\t') and e.count('\\0')==t.count('\\0')
            if ok and '\t' not in t:
                if t==e: same+=1; stay+=1
                l=h+'='+t; n+=1
            else: bad.append((h,e,t))
        else: stay+=1
    out.append(l)
hdr='#AUTHOR:Allister Isaiah Harvey\n#VERSION:0.1\n'
body='\n'.join(out)
body=re.sub(r'^#NAME:[^\n]*\n','#NAME:Svenska (Swedish)\n'+hdr,body,count=1)
open('out/Swedish.ReaperLangPack','wb').write(('﻿'+body).encode('utf-8'))
print('total',total,'applied',n,'(identical to English: %d)'%same,'bad',len(bad),'still english',stay)
for b in bad[:60]: print(b)
