"""Adds subjects, homes, declared tramo readings and page changes to progtool/v3/decisiones.json (after proponer.py)."""
import json
D=json.load(open('progtool/v3/decisiones.json'))
B=json.load(open('.build/programs.json')); P={p['id']:p for p in B['programs']}
base=json.load(open('progtool/base.json'))['materias']
SPLIT=D['retiradas']; NEW=D['nuevas']
def m1(L): return SPLIT.get(L,[L])
AREA={'Fundamentos':'Fundamentos y lógica','Análisis':'Análisis','Álgebra':'Álgebra y geometría algebraica','Probabilidad':'Probabilidad y dinámica'}
AREA_BY_ID={'topologia-general':'Topología','grupo-fundamental':'Topología','homologia':'Topología','variedades':'Geometría diferencial y compleja',
 'funcional-edp':'Análisis','conmutativa':'Álgebra y geometría algebraica','tensores-homologica':'Álgebra y geometría algebraica',
 'proyectiva':'Álgebra y geometría algebraica','probabilidad':'Probabilidad y dinámica'}
PV={'grupos-anillos':['grupos-primera-vuelta','anillos-primera-vuelta'],'galois':['cuerpos-galois-primera-vuelta'],
    'banach-hilbert':['funcional-primera-vuelta'],'probabilidad':['probabilidad-con-medida-gradual']}
OPC={'conmutativa':['conmutativa-ii'],'variedades':['topologia-diferencial'],'representaciones':['anillos-no-conmutativos'],
     'tensores-homologica':['homologica-basica'],'algebra-lineal':['formas-bilineales-y-tensores'],'galois':['trascendencia','galois-abstracto'],
     'topologia-general':['folland-despues-de-mira']}
allopc=sum(OPC.values(),[])
mats=[]
for m in base:
    cam=[]
    for L in m.get('lecturas') or []:
        for x in m1(L):
            if x not in cam and x not in allopc: cam.append(x)
    alts=[]
    for a in m.get('alternativas') or []:
        ls=[x for L in a.get('lecturas',[]) for x in m1(L)]
        if m['id']=='galois' and ls==['cuerpos-y-galois-artin','trascendencia']: continue
        alts.append({'lecturas':ls,'tramos':a.get('tramos',[])})
    mats.append({'id':m['id'],'t':m['t'],'area':AREA_BY_ID.get(m['id'],AREA.get(m['area'],m['area'])),
        'nivel':'nucleo' if m.get('nucleo') else 'area','etapa':m.get('etapa'),'varia':bool(m.get('varia')),
        'camino':{'lecturas':cam,'tramos':m.get('tramos') or []},'primera_vuelta':PV.get(m['id'],[]),'opcionales':OPC.get(m['id'],[]),'alternativas':alts})
for i,t,a,ls in [('fourier','Análisis de Fourier','Análisis',['fourier-basico']),
      ('formas-rn','Formas diferenciales en ℝⁿ','Geometría diferencial y compleja',['formas-y-stokes']),
      ('edo','Ecuaciones diferenciales ordinarias','Análisis',['edo-y-sistemas-dinamicos']),
      ('teoria-conjuntos','Teoría de conjuntos','Fundamentos y lógica',['teoria-de-conjuntos']),
      ('logica-primer-orden','Lógica de primer orden','Fundamentos y lógica',['logica-primer-orden']),
      ('probabilidad-elemental','Probabilidad elemental','Probabilidad y dinámica',['probabilidad-elemental'])]:
    mats.append({'id':i,'t':t,'area':a,'nivel':'compartida','etapa':'G','varia':True,'camino':{'lecturas':ls,'tramos':[]},'primera_vuelta':[],'opcionales':[],'alternativas':[]})
all_l=set(NEW)
for p in P.values():
    for u in p['units']: all_l |= set(m1(u['lectura']))
casa={}
for m in mats:
    for L in m['camino']['lecturas']+m['primera_vuelta']+m['opcionales']+[x for a in m['alternativas'] for x in a['lecturas']]:
        casa.setdefault(L,'materia:'+m['id'])
for p in sorted(P.values(),key=lambda p:p['order']):
    for u in p['units']:
        for L in m1(u['lectura']): casa.setdefault(L,'ruta:'+p['id'])
missing=sorted(all_l-set(casa)); assert not missing, missing
D['materias']=mats; D['casas']=dict(sorted(casa.items()))
D['lee_tramos']={
 'categorias-primera-vuelta':{'tramos':['aluffi0:i.1-i.5'],'cubre':True},
 'anillos-modulos-tensor-aluffi':{'tramos':['aluffi0:iii.1-iii.4','aluffi0:iii.5-iii.7'],'cubre':True,'nota':'su parte de Aluffi, cap. III'},
 'topologia-general-tychonoff':{'tramos':['munkres:30-32','munkres:33-36','munkres:37-38'],'cubre':True},
 'variable-compleja-ii':{'tramos':['stein2:3.1-3.4','stein2:3.5-3.9','stein2:5'],'cubre':True},
 'yoneda-y-limites':{'tramos':['leinster:l4','leinster:l5'],'cubre':True},
 'series-de-dirichlet':{'tramos':['stein2:6','stein2:7'],'cubre':True,'nota':'su parte de Stein–Shakarchi'},
 'homotopia-hurewicz':{'tramos':['hatcher:4.2'],'cubre':True,'nota':'de §4.1 lee casi todo, salvo las primeras páginas'},
 'cuerpos-de-clases-enunciados':{'tramos':['neukirch:vi.5','neukirch:vi.6-vi.7'],'cubre':False,'nota':'de VI.5 lee solo los enunciados, y de VI.1–VI.2, solo VI.1'}}
D['cambios_de_paginas']={'distribuciones-y-fourier':{'quita':'Folland, §5.4','por':'queda en «Después de MIRA» (folland-despues-de-mira), que esta lectura pide'}}
D['referencias_de_tramos']={'algebras-operadores':{'distribuciones-y-espectral':['espectral-acotados']},
                            'medida-geometrica':{'distribuciones-y-espectral':['distribuciones-y-fourier']}}
json.dump(D,open('progtool/v3/decisiones.json','w'),ensure_ascii=False,indent=1)
print('materias',len(mats),'casas',len(casa))
