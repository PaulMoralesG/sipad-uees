set -e
cd /home/claude/manual
S=/root/.claude/skills/synced/6c1cddac-8437-40e3-bed6-4f5af2879bb6_02775a33-bb9d-4959-bedf-9e317f2fee4f/docx
node build.js >/dev/null
rm -f Manual_de_Usuario_SIPAD.pdf; timeout 200 python3 $S/scripts/office/soffice.py --headless --convert-to pdf Manual_de_Usuario_SIPAD.docx >/dev/null 2>&1
python3 - <<'P'
import json,subprocess,re
pdf='/home/claude/manual/Manual_de_Usuario_SIPAD.pdf'
n=int(re.search(r'Pages:\s+(\d+)',subprocess.run(['pdfinfo',pdf],capture_output=True,text=True).stdout).group(1))
H=json.load(open('/home/claude/manual/heads.json'))
res={}
for i in range(3,n+1):
    t=subprocess.run(['pdftotext','-f',str(i),'-l',str(i),'-layout',pdf,'-'],capture_output=True,text=True).stdout
    for h in H:
        if h not in res and any(l.strip()==h for l in t.splitlines()): res[h]=str(i)
old=json.load(open('/home/claude/manual/toc.json')) if __import__('os').path.exists('/home/claude/manual/toc.json') else {}
print('paginas',n,'cambios',sum(old.get(k)!=v for k,v in res.items()),'sin',[h for h in H if h not in res and h!='Contenido'])
json.dump(res,open('/home/claude/manual/toc.json','w'),ensure_ascii=False)
P
