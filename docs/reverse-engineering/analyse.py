"""Run from the repository root. Only reads source files."""
from pathlib import Path
import csv, subprocess
from tree_sitter import Language, Parser
import tree_sitter_javascript as js
parser=Parser(Language(js.language()))
paths=[
 "main.jsx",
 "App.jsx",
 "features/individualForm/IndividualForm.jsx",
 "features/groupForm/GroupForm.jsx",
 "features/pdfMerger/PdfMerger.jsx",
 "features/pdfGeneration/generatePdf.js",
 "components/common/PdfPreviewCanvas.jsx",
 "components/form/SignatureCanvas.jsx",
 "hooks/useBrowserStorage.js",
 "utils/pdfStorage.js",
 "utils/security.js",
 "utils/constants.js"
]
root=Path('client/src')
files=[(root/p).resolve() for p in paths]
names=[p.stem for p in files]
edges=set()
with open('imports.csv','w',newline='') as out:
 w=csv.writer(out)
 w.writerow(['Importer','Line','Source','Included target'])
 for i,p in enumerate(files):
  tree=parser.parse(p.read_bytes())
  if tree.root_node.has_error: print('Check JSX text diagnostics:',p.name)
  for node in tree.root_node.named_children:
   if node.type!='import_statement': continue
   if node.has_error: raise ValueError(p)
   s=node.child_by_field_name('source').text.decode()[1:-1]
   target=''
   if s.startswith('.'):
    q=(p.parent/s).resolve()
    for j,f in enumerate(files):
     if q in (f,f.with_suffix('')):
      target=names[j]
      edges.add((i,j))
   w.writerow([names[i],node.start_point.row+1,s,target])
with open('DSM.csv','w',newline='') as out:
 w=csv.writer(out)
 w.writerow(['Importer']+names)
 for i,n in enumerate(names):
  w.writerow([n]+[int((i,j) in edges) for j in range(len(files))])
print(len(files),'parsed modules,',len(edges),'direct internal imports')
for i,n in enumerate(names):
 print(n,'depends on',', '.join(names[j] for a,j in sorted(edges) if a==i) or 'none in scope')
dot=['digraph G {','graph [rankdir=TB, nodesep=0.22, ranksep=0.65, bgcolor="white"];','node [shape=component,style=filled,fontname="Helvetica",fontsize=14,color="#236080"]; edge [color="#527387",arrowsize=0.7];']
for i,n in enumerate(names):
 color='#cceee7' if i in (2,3,4) else '#e3effa'
 dot.append(f'n{i} [label="{n}",fillcolor="{color}"];')
dot += [f'n{i} -> n{j};' for i,j in sorted(edges)]
Path('architecture.dot').write_text('\n'.join(dot+['}']))
subprocess.run(['dot','-Tpng','-Gdpi=180','architecture.dot','-o','architecture.png'],check=True)
