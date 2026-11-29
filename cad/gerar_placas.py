# Gera as placas de impressao 3MF (geometria) a partir dos STL. Mesa 256 x 256 (P1S).
import trimesh, numpy as np, os
D=os.path.dirname(os.path.abspath(__file__)); S=D+'/stl/'; O=D+'/3mf/'; os.makedirs(O,exist_ok=True)
PLACAS={
 'placa0_teste':['teste_tampa','teste_chassi','botao_aro','botao_miolo_3mm'],
 'placa1_tampa':['tampa'],
 'placa2_base':['base'],
 'placa3_aros_botoes':['botao_aro']*4,
 'placa3_miolos_3mm':['botao_miolo_3mm']*4,
 'placa3_miolos_2mm':['botao_miolo_2mm']*4,
 'placa4_pecas_acrilico_3mm':['giratorio','anel_luz_3mm','tampa_bateria','trava_stepdown','trava_usb'],
 'placa4_pecas_acrilico_2mm':['giratorio','anel_luz_2mm','tampa_bateria','trava_stepdown','trava_usb'],
 'placa5_versao_fios':['chassi','suporte_esp32'],
}
G=6.0
for nome,pecas in PLACAS.items():
    ms=[]
    for p in pecas:
        m=trimesh.load(S+p+'.stl'); m.apply_translation([-m.bounds[0][0],-m.bounds[0][1],-m.bounds[0][2]]); ms.append((p,m))
    ms.sort(key=lambda t:-t[1].extents[1])
    x=y=0; lin=0; pos=[]
    for p,m in ms:                       # prateleiras simples
        w,h=m.extents[0],m.extents[1]
        if x>0 and x+w>240: x=0; y+=lin+G; lin=0
        pos.append((p,m,x,y)); x+=w+G; lin=max(lin,h)
    W=max(px+m.extents[0] for _,m,px,_ in pos); H=max(py+m.extents[1] for _,m,_,py in pos)
    assert W<=250 and H<=250,(nome,W,H)
    sc=trimesh.Scene()
    for p,m,px,py in pos:
        m.apply_translation([px+(256-W)/2,py+(256-H)/2,0]); k=sum(1 for q in sc.geometry if q.startswith(p)); sc.add_geometry(m,node_name=f'{p}_{k+1}',geom_name=f'{p}_{k+1}')
    sc.export(O+nome+'.3mf')
    r=trimesh.load(O+nome+'.3mf')
    print(nome,len(r.geometry),'pecas',round(W),'x',round(H),'zmin',round(min(g.bounds[0][2] for g in r.geometry.values()),3))
