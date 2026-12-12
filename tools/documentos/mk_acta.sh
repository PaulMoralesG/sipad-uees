set -e
cd /tmp/dv5
S=/root/.claude/skills/synced/6c1cddac-8437-40e3-bed6-4f5af2879bb6_02775a33-bb9d-4959-bedf-9e317f2fee4f/docx
python3 build_acta.py
(cd acta4 && rm -f ../out/Acta_Constitucion_SIPAD.docx && zip -qXrD ../out/Acta_Constitucion_SIPAD.docx .)
python3 $S/scripts/office/validate.py out/Acta_Constitucion_SIPAD.docx --original acta.docx 2>&1 | tail -1
cd out; rm -f Acta_Constitucion_SIPAD.pdf; timeout 300 python3 $S/scripts/office/soffice.py --headless --convert-to pdf Acta_Constitucion_SIPAD.docx >/dev/null 2>&1; cd ..
python3 - <<'P'
import subprocess,re,json
pdf='/tmp/dv5/out/Acta_Constitucion_SIPAD.pdf'
n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
pages=[subprocess.run(['pdftotext','-f',str(i),'-l',str(i),'-layout',pdf,'-'],capture_output=True,text=True).stdout for i in range(1,n+1)]
x=open('/tmp/dv5/acta4/word/document.xml',encoding='utf-8').read()
titles=[re.sub(r'\d+$','',''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>',p))) for p in re.findall(r'<w:p><w:pPr><w:pStyle w:val="TOC\d"/>.*?</w:p>',x,re.S)]
res={}
for t in titles:
    for i in range(2,n):
        if any(l.strip()==t for l in pages[i].splitlines()): res[t]=str(i+1)
try: old=json.load(open('/tmp/dv5/pages_acta.json'))
except: old={}
print('paginas',n,'cambios',{k:v for k,v in res.items() if old.get(k)!=v})
json.dump(res,open('/tmp/dv5/pages_acta.json','w'),ensure_ascii=False)
P
