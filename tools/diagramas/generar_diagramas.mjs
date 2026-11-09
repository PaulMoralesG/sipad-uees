// Genera draw.io nativo, SVG y PNG desde una única representación del modelo.
import { createRequire } from 'node:module';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const base = path.dirname(fileURLToPath(import.meta.url));
const output = path.resolve(base, '../../docs/sprint2');
const require = createRequire(process.env.SIPAD_DIAGRAM_MODULES || import.meta.url);
const { instance } = require('@viz-js/viz');
const { Resvg } = require('@resvg/resvg-js');
const viz = await instance();
const data = JSON.parse(await readFile(path.join(base, 'modelo_django.json'), 'utf8'));
const models = new Map(data.map(m => [m.name, m]));
const esc = s => String(s).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;').replaceAll('\n', '&#xa;');
const q = JSON.stringify;
const types = { BigAutoField:'Integer', AutoField:'Integer', CharField:'String', TextField:'String', EmailField:'String', PositiveSmallIntegerField:'Integer', IntegerField:'Integer', BooleanField:'Boolean', DateTimeField:'DateTime', DateField:'Date', TimeField:'Time', DecimalField:'Decimal' };
const names = {User:'Usuario «Django User»', Group:'Rol «Django Group»'};
// Operaciones del diseño: no se presentan como métodos Python ya implementados.
const business = {
  Institucion:['registrarFacultad(nombre: String): Facultad'],
  Facultad:['ofrecerCarrera(carrera: Carrera): void'],
  Departamento:['adscribirDocente(docente: Docente): void'],
  Carrera:['definirPlan(plan: PlanEstudio): void'],
  Campus:['asignarRecurso(recurso: Recurso): void'],
  Curso:['calcularCargaSemanal(): Integer','actualizarHoras(horas: List[Integer]): void'],
  PlanEstudio:['agregarCurso(curso: Curso, nivel: Integer): void'],
  PlanEstudioCurso:['cambiarNivel(nivel: Integer): void'],
  Jornada:['validarFranjas(): Boolean'],
  PeriodoAcademico:['abrirPlanificacion(): void','cerrar(): void'],
  Docente:['registrarDisponibilidad(franja: DisponibilidadDocente): void','validarCarga(horas: Integer): Boolean'],
  DocenteCurso:['habilitar(): void'],
  DocenteValorHora:['actualizarTarifa(valor: Decimal): void'],
  TipoUso:['clasificarRecurso(recurso: Recurso): void'],
  Recurso:['validarCapacidad(cupo: Integer): Boolean'],
  DisponibilidadDocente:['validarFranja(): Boolean'],
  Demanda:['generarParalelos(): List[Paralelo]'],
  Paralelo:['actualizarCupo(cupo: Integer): void'],
  Horario:['aprobar(revisor: Usuario): void','publicar(): void','rechazar(motivo: String): void'],
  AsignacionHorario:['validarChoque(): Boolean'],
  User:['asignarRol(rol: Rol): void','desactivar(): void'],
  Group:['asignarPermiso(permiso: String): void'],
  Auditoria:['registrarCambio(entidad: String, accion: String): void']
};
// Verbos del modelo de dominio (Figura 3); el E-R conserva nombres de FK.
const verbs = {
  'Institucion:Facultad':'tiene', 'Institucion:Campus':'opera en',
  'Facultad:Departamento':'agrupa', 'Facultad:Carrera':'ofrece',
  'Carrera:PlanEstudio':'define', 'Departamento:Docente':'adscribe',
  'Docente:Campus':'labora en', 'Docente:DisponibilidadDocente':'registra',
  'PeriodoAcademico:DisponibilidadDocente':'enmarca',
  'Docente:DocenteValorHora':'tiene', 'PeriodoAcademico:DocenteValorHora':'determina',
  'Campus:Recurso':'contiene', 'Recurso:TipoUso':'admite',
  'PeriodoAcademico:Demanda':'planifica', 'Curso:Demanda':'se solicita en',
  'Carrera:Demanda':'solicita', 'Jornada:Demanda':'se oferta en',
  'Campus:Demanda':'ubica', 'Demanda:Paralelo':'genera',
  'PeriodoAcademico:Horario':'corresponde a', 'Carrera:Horario':'tiene',
  'Horario:AsignacionHorario':'contiene', 'Paralelo:AsignacionHorario':'se programa en',
  'Docente:AsignacionHorario':'dicta', 'Recurso:AsignacionHorario':'se ocupa en',
  'User:Group':'tiene', 'User:Auditoria':'identifica actor'
};
const specs = [
  {id:'01_estructura', title:'Académico · estructura institucional', own:['Institucion','Facultad','Departamento','Carrera','Campus']},
  {id:'02_oferta', title:'Académico · planes y cursos', own:['PlanEstudio','Curso','PlanEstudioCurso'], refs:['Carrera'], association:['PlanEstudio','Curso','PlanEstudioCurso','incluye']},
  {id:'03_docentes', title:'Académico · docentes y carga', own:['Docente','DocenteCurso','DocenteValorHora'], refs:['Departamento','Curso','Campus','PeriodoAcademico'], association:['Docente','Curso','DocenteCurso','puede dictar']},
  {id:'04_recursos', title:'Académico · recursos físicos', own:['Recurso','TipoUso'], refs:['Campus']},
  {id:'05_disponibilidad', title:'Disponibilidad · franjas docentes', own:['DisponibilidadDocente'], refs:['Docente','PeriodoAcademico']},
  {id:'06_demanda', title:'Demanda · apertura de paralelos', own:['Demanda','Paralelo','Jornada','PeriodoAcademico'], refs:['Curso','Carrera','Campus']},
  {id:'07_horarios', title:'Horarios · versiones y asignaciones', own:['Horario','AsignacionHorario'], refs:['PeriodoAcademico','Carrera','Paralelo','Docente','Recurso']},
  {id:'08_seguridad', title:'Seguridad y auditoría · implementación actual', own:['User','Group','Auditoria']},
  {id:'09_diseno', title:'Diseño propuesto · roles y motor (sin implementar)', conceptual:true, own:[]}
];
const composition = new Set(['Demanda:Paralelo','Horario:AsignacionHorario']);
function node(id, title, rows, methods=[], ref=false, proposed=false) {
  return {id,title,rows,methods,ref,proposed};
}
function relation(a,b,label,tail='1',head='0..*',kind='association') { return {a,b,label,tail,head,kind}; }
function build(spec, er) {
  const own = [...spec.own];
  const refs = [...(spec.refs || [])];
  if (er) {
    if(spec.id==='03_docentes') own.push('Docente_campus');
    if(spec.id==='04_recursos') own.push('Recurso_tipos_uso');
    if(spec.id==='08_seguridad') own.push('User_groups');
  }
  const ids = new Set([...own,...refs]);
  const nodes = [...ids].map(id => {
    const m=models.get(id), ref=refs.includes(id);
    let rows = ref ? [er ? 'PK id' : '«referencia; misma clase»'] : m.fields.map(f => {
      if(er) return `${f.pk?'PK ':f.target?'FK ':''}${f.column}: ${f.type}${f.null?' NULL':''}${f.unique&&!f.pk?' UQ':''}`;
      return `- ${f.name}: ${f.target || types[f.type] || f.type}${f.null?' [0..1]':''}`;
    });
    if(!ref&&er) rows.push(...m.unique_together.map(u => 'UQ ('+u.map(n=>m.fields.find(f=>f.name===n).column).join(', ')+')'));
    const methods = ref||er ? [] : m.methods.map(n => n==='clean'?'+ clean(): None':'+ __str__(): String');
    if(!ref&&!er&&methods.length===0) methods.push('+ save(...): None {heredado}');
    if(id==='Curso'&&!er&&!ref) methods.unshift('+ horas_semanales: Integer {property}');
    if(!er&&!ref) methods.push(...(business[id]||[]).map(method=>'+ '+method+' {propuesto}'));
    return node(id, er?m.table:(names[id]||id), rows, methods, ref);
  });
  const edges=[];
  const association=er?null:spec.association;
  for (const id of own) {
    for(const f of models.get(id).fields.filter(f=>f.target&&ids.has(f.target))) {
      if(association&&id===association[2]) continue;
      const kind=!er&&composition.has(`${f.target}:${id}`)?'composition':'association';
      const label=er?f.name:verbs[`${f.target}:${id}`];
      if(!label) throw new Error(`Falta verbo de dominio para ${f.target}:${id}`);
      edges.push(relation(f.target,id,label,f.null?'0..1':'1','0..*',kind));
    }
  }
  if(!er&&spec.id==='03_docentes') edges.push(relation('Docente','Campus',verbs['Docente:Campus'],'0..*','0..*'));
  if(!er&&spec.id==='04_recursos') edges.push(relation('Recurso','TipoUso',verbs['Recurso:TipoUso'],'0..*','0..*','aggregation'));
  if(!er&&spec.id==='08_seguridad') edges.push(relation('User','Group',verbs['User:Group'],'0..*','0..*'));
  if(association) {
    const [a,b,cls,label]=association;
    const union='union_'+spec.id;
    nodes.push(node(union,'',[],[],true));
    edges.push(relation(a,union,label,'0..*','','aggregation'));
    edges.push(relation(union,b,'','','0..*'));
    edges.push(relation(union,cls,'clase asociación','','','link'));
    // Docente–Curso no expresa propiedad: asociación simple.
    if(a==='Docente') edges.at(-3).kind='association';
  }
  if(spec.conceptual) {
    nodes.push(node('UsuarioBase','Usuario «conceptual»',['- username: String'],['+ autenticar(clave: String): Boolean'],false,true));
    for(const role of ['Administrador','Coordinador','Director','DocenteRol','Estudiante','TalentoHumano']) {
      const label=role==='DocenteRol'?'Docente «rol»':role;
      nodes.push(node(role,label,['«sin atributos propios»'],['+ consultarPermisos(): List[String]'],false,true));
      edges.push(relation(role,'UsuarioBase','especializa','','','inheritance'));
    }
    nodes.push(node('MotorGeneracion','MotorGeneracion «propuesto»',['«sin atributos persistentes»'],['+ generar(horario: Horario): Horario'],false,true));
    nodes.push(node('DisponibilidadDocente','DisponibilidadDocente',['«referencia implementada»'],[],true));
    nodes.push(node('Horario','Horario',['«referencia implementada»'],[],true));
    edges.push(relation('MotorGeneracion','DisponibilidadDocente','consulta','','','dependency'));
    edges.push(relation('MotorGeneracion','Horario','genera','','','dependency'));
  }
  return {nodes,edges};
}
function overview() {
  const nodes=new Map(), edges=new Map();
  for(const spec of specs) {
    const view=build(spec,false);
    for(const n of view.nodes) {
      if(!nodes.has(n.id)||!n.ref) nodes.set(n.id,{...n,rows:[],methods:[],ref:false});
    }
    for(const e of view.edges) edges.set(JSON.stringify(e),e);
  }
  return {nodes:[...nodes.values()],edges:[...edges.values()]};
}
function table(n) {
  if(n.id.startsWith('union_')) return 'shape=point, width=0.03, height=0.03, label="", color="#ffffff"';
  const color=n.proposed?'#68727e':n.ref?'#e7eaf0':'#791632';
  const fg=n.proposed||!n.ref?'white':'#344054';
  const rows=n.rows.map(r=>`<TR><TD ALIGN="LEFT">${esc(r)}</TD></TR>`).join('');
  const methods=n.methods.length?'<HR/>'+n.methods.map(r=>`<TR><TD ALIGN="LEFT">${esc(r)}</TD></TR>`).join(''):'';
  return `label=<<TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" CELLPADDING="9" COLOR="#9a9fa8"><TR><TD BGCOLOR="${color}"><FONT COLOR="${fg}"><B>${esc(n.title)}</B></FONT></TD></TR>${rows?'<HR/>'+rows:''}${methods}</TABLE>>`;
}
function dotSource(view,title) {
  const out=['digraph G {','graph [bgcolor="white", rankdir=TB, pad=0.4, nodesep=0.7, ranksep=1.2, splines=polyline, fontname="Arial", fontsize=22, labelloc=t, label='+q(title)+'];','node [shape=plain, fontname="Arial", fontsize=13];','edge [fontname="Arial", fontsize=12, color="#667085", fontcolor="#344054", arrowsize=0.8, labeldistance=2.6];'];
  for(const n of view.nodes) out.push(`${q(n.id)} [${table(n)}];`);
  for(const e of view.edges) {
    const attrs={dir:'none',label:e.label,taillabel:e.tail,headlabel:e.head};
    if(['aggregation','composition'].includes(e.kind)) Object.assign(attrs,{dir:'back',arrowtail:e.kind==='composition'?'diamond':'odiamond'});
    if(e.kind==='link') attrs.style='dashed';
    if(e.kind==='dependency') Object.assign(attrs,{dir:'forward',arrowhead:'open',style:'dashed'});
    if(e.kind==='inheritance') Object.assign(attrs,{dir:'forward',arrowhead:'empty'});
    out.push(`${q(e.a)} -> ${q(e.b)} [${Object.entries(attrs).map(([k,v])=>k+'='+q(v)).join(',')}];`);
  }
  out.push('}'); return out.join('\n');
}
function drawioPage(spec,view,layout,title) {
  const [, , w,h]=layout.bb.split(',').map(Number);
  let xml=`<diagram id="${spec.id}" name="${esc(title)}"><mxGraphModel dx="${w}" dy="${h}" grid="1" page="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>`;
  xml+=`<mxCell id="title" value="${esc(title)}" style="text;fontSize=22;fontStyle=1;fontFamily=Arial;" vertex="1" parent="1"><mxGeometry x="20" y="0" width="${w}" height="50" as="geometry"/></mxCell>`;
  for(const n of view.nodes) {
    const obj=layout.objects.find(o=>o.name===n.id);
    const [cx,cy]=obj.pos.split(',').map(Number);
    const nw=Number(obj.width)*72, nh=Number(obj.height)*72;
    const x=cx-nw/2+30,y=h-cy-nh/2+50;
    if(n.id.startsWith('union_')) { xml+=`<mxCell id="${n.id}" style="ellipse;fillColor=none;strokeColor=none;" vertex="1" parent="1"><mxGeometry x="${x}" y="${y}" width="2" height="2" as="geometry"/></mxCell>`;continue; }
    const color=n.proposed?'#68727e':n.ref?'#e7eaf0':'#791632';
    xml+=`<mxCell id="${n.id}" value="${esc(n.title)}" style="swimlane;startSize=34;horizontal=1;fillColor=${color};swimlaneFillColor=#ffffff;fontColor=${n.ref?'#344054':'#ffffff'};fontStyle=1;fontFamily=Arial;fontSize=13;strokeColor=#9a9fa8;rounded=0;" vertex="1" parent="1"><mxGeometry x="${x}" y="${y}" width="${nw}" height="${nh}" as="geometry"/></mxCell>`;
    let offset=34;
    for(const [part,rows] of [['attributes',n.rows],['methods',n.methods]]) {
      if(!rows.length) continue;
      const height=(nh-34)*(rows.length/(n.rows.length+n.methods.length));
      xml+=`<mxCell id="${n.id}_${part}" value="${esc(rows.join('\n'))}" style="text;align=left;verticalAlign=middle;spacingLeft=9;whiteSpace=wrap;overflow=hidden;fontFamily=Arial;fontSize=13;strokeColor=${part==='methods'?'#9a9fa8':'none'};" vertex="1" parent="${n.id}"><mxGeometry x="0" y="${offset}" width="${nw}" height="${height}" as="geometry"/></mxCell>`;
      offset+=height;
    }
  }
  view.edges.forEach((e,i)=>{
    const layoutIds=new Map(layout.objects.map(o=>[o._gvid,o.name]));
    const obj=layout.edges.find(edge=>layoutIds.get(edge.tail)===e.a&&layoutIds.get(edge.head)===e.b);
    let style='edgeStyle=none;rounded=0;endArrow=none;startArrow=none;fontFamily=Arial;fontSize=12;strokeColor=#667085;labelBackgroundColor=#ffffff;';
    if(e.kind==='composition') style+='startArrow=diamond;startFill=1;';
    if(e.kind==='aggregation') style+='startArrow=diamond;startFill=0;';
    if(e.kind==='inheritance') style+='endArrow=block;endFill=0;';
    if(e.kind==='dependency') style+='endArrow=open;dashed=1;';
    if(e.kind==='link') style+='dashed=1;';
    const points=(obj._draw_||[]).filter(op=>op.op==='b'||op.op==='L').flatMap(op=>op.points);
    const bends=points.slice(1,-1).filter((p,j,a)=>j===0||p[0]!==a[j-1][0]||p[1]!==a[j-1][1]);
    xml+=`<mxCell id="edge${i}" value="${esc(e.label)}" style="${style}" edge="1" parent="1" source="${e.a}" target="${e.b}"><mxGeometry relative="1" as="geometry"><Array as="points">${bends.map(([x,y])=>`<mxPoint x="${x+30}" y="${h-y+50}"/>`).join('')}</Array></mxGeometry></mxCell>`;
    for(const [side,value] of [[-1,e.tail],[1,e.head]]) if(value) xml+=`<mxCell id="edge${i}_${side}" value="${value}" style="edgeLabel;html=0;align=center;verticalAlign=middle;fontSize=12;labelBackgroundColor=#ffffff;" vertex="1" connectable="0" parent="edge${i}"><mxGeometry x="${side*0.85}" y="-16" relative="1" as="geometry"><mxPoint as="offset"/></mxGeometry></mxCell>`;
  });
  return xml+'</root></mxGraphModel></diagram>';
}
await mkdir(path.join(output,'diagramas'),{recursive:true});
await mkdir(path.join(base,'svg'),{recursive:true});
const manifest=[];
for(const er of [false,true]) {
  const kind=er?'er':'clases';
  const thumbs=[];
  let xml='<mxfile host="app.diagrams.net" agent="SIPAD-46" version="24.7.17">';
  const pages=er?specs.filter(s=>!s.conceptual):[{id:'00_general',title:'Vista general · todas las clases y relaciones',general:true},...specs];
  for(const spec of pages) {
    const view=spec.general?overview():build(spec,er), title=`${er?'E-R Django':'UML'} · ${spec.title}`;
    const dot=dotSource(view,title);
    const svg=viz.renderString(dot,{format:'svg',engine:'dot'});
    const layout=viz.renderJSON(dot);
    const png=new Resvg(svg,{fitTo:{mode:'width',value:Math.max(1800,Math.ceil(Number(layout.bb.split(',')[2])*1.6))},font:{fontFiles:['C:/Windows/Fonts/arial.ttf','C:/Windows/Fonts/arialbd.ttf'],loadSystemFonts:true}}).render().asPng();
    const file=`diagramas/${kind}_${spec.id}`;
    await writeFile(path.join(base,'svg',`${kind}_${spec.id}.svg`),svg);
    await writeFile(path.join(output,file+'.png'),png);
    if(!spec.general) thumbs.push({id:spec.id,png});
    xml+=drawioPage(spec,view,layout,title);
    manifest.push({kind,id:spec.id,title,file,classes:view.nodes.filter(n=>!n.id.startsWith('union_')).map(n=>n.id),relations:view.edges.length});
  }
  await writeFile(path.join(output,er?'diagrama_entidad_relacion.drawio':'diagrama_clases.drawio'),xml+'</mxfile>\n');
  const height=160+1080*Math.ceil(thumbs.length/3);
  const cells=thumbs.map((t,i)=>{
    const x=(i%3)*1200,y=160+Math.floor(i/3)*1080;
    return `<rect x="${x+10}" y="${y+10}" width="1180" height="1060" fill="white" stroke="#d0d5dd"/><text x="${x+28}" y="${y+47}" font-size="24" fill="#791632">${t.id.replaceAll('_',' ')}</text><image x="${x+30}" y="${y+65}" width="1140" height="980" preserveAspectRatio="xMidYMid meet" href="data:image/png;base64,${t.png.toString('base64')}"/>`;
  }).join('');
  const atlas=`<svg xmlns="http://www.w3.org/2000/svg" width="3600" height="${height}"><rect width="100%" height="100%" fill="#f2f4f7"/><g font-family="Arial"><text x="35" y="60" font-size="34" font-weight="bold" fill="#791632">SIPAD · ${er?'Modelo E-R de la implementación Django':'Diagrama de clases UML'}</text><text x="35" y="110" font-size="24" fill="#344054">SIPAD-46 · Alejandro Salgado · 09/11/2026 · Vistas completas en diagramas/ y páginas editables en .drawio</text>${cells}</g></svg>`;
  await writeFile(path.join(output,er?'diagrama_entidad_relacion.png':'diagrama_clases.png'),new Resvg(atlas).render().asPng());
}
await writeFile(path.join(base,'manifest.json'),JSON.stringify(manifest,null,2)+'\n');
console.log(`${manifest.length} vistas: draw.io, SVG y PNG generados.`);
