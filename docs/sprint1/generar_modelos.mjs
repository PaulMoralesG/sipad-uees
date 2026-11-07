import { instance } from '@viz-js/viz';
import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const base = path.dirname(fileURLToPath(import.meta.url));
const text = await readFile(path.join(base, 'diseno_grafico_modelo.md'), 'utf8');
const diagrams = [...text.matchAll(/```mermaid\n([\s\S]*?)```/g)];
const viz = await instance();
const quote = value => JSON.stringify(value);
const escapeRecord = value => value.replace(/[{}|<>]/g, value => '\\' + value);

for (const [index, match] of diagrams.entries()) {
  const code = match[1];
  const preceding = text.slice(0, match.index);
  const title = [...preceding.matchAll(/^#{2,3} (.+)$/gm)].at(-1)[1];
  const dot = [
    'digraph Modelo {',
    'graph [rankdir=TB, bgcolor="white", pad="0.3", nodesep="0.45", ranksep="0.65", fontname="Arial", fontsize=18, labelloc=t, label=' + quote(title) + '];',
    'node [shape=record, style="rounded,filled", fillcolor="#F4F7FB", color="#334E68", fontname="Arial", fontsize=12, margin="0.14,0.10"];',
    'edge [color="#526777", fontname="Arial", fontsize=10, arrowsize=0.7];'
  ];
  if (code.startsWith('flowchart')) {
    dot.push('graph [rankdir=LR, ranksep=1.1]; edge [constraint=false];');
    dot.push('{rank=same; ADM; CO; DIR;} {rank=same; DOC; EST; TH; AC; MAIL;} ADM -> S -> DOC [style=invis, constraint=true];');
    for (const line of code.split('\n').slice(1)) {
      const node = line.match(/^\s*(\w+)\[(?:\()?"([^"]+)"(?:\))?\]/);
      if (node) dot.push(quote(node[1]) + ' [shape=box, label=' + quote(node[2]) + '];');
      const system = line.match(/^\s*(\w+)\(\["([^"]+)"\]\)/);
      if (system) dot.push(quote(system[1]) + ' [shape=ellipse, fillcolor="#8D273A", fontcolor="white", label=' + quote(system[2].replace(': ', ':\n').replace(' y asignación', '\ny asignación')) + '];');
      const edge = line.match(/^\s*(\w+) -->\|([^|]+)\| (\w+)/);
      if (edge) dot.push(quote(edge[1]) + ' -> ' + quote(edge[3]) + ' [label=' + quote(edge[2].replaceAll(', ', ',\n')) + '];');
    }
  } else {
    for (const entity of code.matchAll(/^\s*(\w+) \{\n([\s\S]*?)^\s*\}/gm)) {
      const attrs = entity[2].trim().split('\n').map(line => {
        const [type, name, keys] = line.trim().split(/\s+/);
        return escapeRecord((keys ? '[' + keys + '] ' : '') + name + ' : ' + type);
      });
      const label = '{' + escapeRecord(entity[1]) + '|' + attrs.join('\n') + '\n}';
      dot.push(quote(entity[1]) + ' [label=' + quote(label) + '];');
    }
    const labels = {'||':'1', '|o':'0..1', 'o{':'0..N'};
    for (const edge of code.matchAll(/^\s*(\w+) (\|\||\|o|o\{)--(o\{) (\w+) : (\w+)/gm)) {
      dot.push(quote(edge[1]) + ' -> ' + quote(edge[4]) + ' [dir=none, taillabel=' + quote(labels[edge[2]]) + ', headlabel=' + quote(labels[edge[3]]) + ', label=' + quote(edge[5]) + ', labeldistance=1.7];');
    }
  }
  dot.push('}');
  const svg = viz.renderString(dot.join('\n'), {format:'svg', engine:'dot'});
  const file = 'sipad14_' + String(index + 1).padStart(2, '0') + '.svg';
  await writeFile(path.join(base, file), svg);
  console.log(file);
}
if (diagrams.length !== 13) throw new Error('Se esperaban 13 vistas de contexto, dominio y ER.');
