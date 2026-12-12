set -e
cd /tmp/dv5
S=/root/.claude/skills/synced/6c1cddac-8437-40e3-bed6-4f5af2879bb6_02775a33-bb9d-4959-bedf-9e317f2fee4f/docx
python3 build4.py
(cd s4 && rm -f ../dv4.docx && zip -qXrD ../dv4.docx .)
python3 $S/scripts/office/validate.py dv4.docx --original s3.docx 2>&1 | tail -2
rm -f dv4.pdf; timeout 300 python3 $S/scripts/office/soffice.py --headless --convert-to pdf dv4.docx >/dev/null 2>&1
python3 - <<'P'
import subprocess,re,json
pdf='/tmp/dv5/dv4.pdf'
n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
pages=[subprocess.run(['pdftotext','-f',str(i),'-l',str(i),'-layout',pdf,'-'],capture_output=True,text=True).stdout for i in range(1,n+1)]
titles=[t.replace('&amp;','&') for t in re.findall(r'<w:pStyle w:val="TOC[23]"/>.*?<w:t>([^<]+)</w:t>',open('/tmp/dv5/s4/word/document.xml').read())]
try: old=json.load(open('/tmp/dv5/pages.json'))
except: old={}
res={}
for t in titles:
    for i in range(n):
        if any(l.strip()==t for l in pages[i].splitlines()): res[t]=str(i+1)
# la última aparición es el cuerpo (la primera es el índice)
print('paginas',n,'cambios',len({k for k,v in res.items() if old.get(k)!=v}), 'sin pagina', [t for t in titles if t not in res][:8])
json.dump(res,open('/tmp/dv5/pages.json','w'),ensure_ascii=False)
P
