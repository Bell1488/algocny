from pathlib import Path
import json,base64,mimetypes
assets={}
for p in Path('public').rglob('*'):
 if p.is_file():
  assets['/'+str(p.relative_to('public'))]={'data':base64.b64encode(p.read_bytes()).decode(),'type':mimetypes.guess_type(p.name)[0] or 'application/octet-stream'}
Path('dist/server').mkdir(parents=True,exist_ok=True)
Path('dist/server/index.js').write_text('const ASSETS='+json.dumps(assets)+';\n'+Path('worker/index.js').read_text())
p=Path('.openai/hosting.json')
if p.exists():
 d=json.loads(p.read_text());d.pop('static',None);p.write_text(json.dumps(d,indent=2)+'\n')
