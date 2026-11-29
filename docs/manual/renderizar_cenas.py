# Renderiza as cenas do manual2.scad. Uso: python3 render.py [nomes...]
import subprocess, sys, json, os, math
from concurrent.futures import ThreadPoolExecutor
import os; AQUI=os.path.dirname(os.path.abspath(__file__)); CAD=os.path.join(AQUI,"..","..","cad"); OUT=os.environ.get("GIRASSOM_IMG","/tmp/m2/img")
ISO=(55,0,25)
# nome: (tx,ty,tz, rx,ry,rz, dist, W,H)   ou None = enquadrar sozinho
C={
 'capa':(0,0,25,55,0,25,560,1400,1000),
 'mapa_base':(0,0,0,0,0,0,640,1400,1100),'mapa_tampa':(0,0,0,0,0,0,640,1400,1100),'mapa_base_cheia':(0,0,0,0,0,0,640,1400,1100),
 't_pecas':(0,15,5,50,0,20,520,1400,900),'t_botao':(0,0,45,62,0,25,400,1200,1200),'t_botao_dentro':(0,0,8,60,0,25,260,1200,900),'t_chave':(0,-20,6,60,0,25,360,1200,1000),'t_led':(0,-20,8,60,0,25,360,1200,1000),
 't_clique':(0,0,30,65,0,25,360,1200,1100),
 'b_chave':(40,46,-12,50,0,30,420,1400,1000),'b_step':(-20,-10,25,55,0,25,520,1400,1000),'b_usb':(20,-10,25,55,0,-25,520,1400,1000),
 'b_bat':(0,10,30,55,0,25,560,1400,1000),'b_tampa_bat':(0,10,32,55,0,25,560,1400,1000),'b_pronta':(0,0,15,50,0,25,540,1400,1000),
 'l_apoio':(0,0,25,55,0,25,620,1400,1000),'l_botoes':(0,0,45,55,0,25,600,1400,1000),'l_gira':(0,0,45,55,0,25,600,1400,1000),'l_discos':(0,0,45,55,0,25,600,1400,1000),'l_miolos':(0,0,45,55,0,25,600,1400,1000),
 'l_acr':(0,0,45,55,0,25,600,1400,1000),'l_anel':(0,0,45,55,0,25,600,1400,1000),'l_anel_ok':(0,0,35,50,0,25,560,1400,1000),
 'l_placa_A':(0,0,55,58,0,25,640,1400,1050),'l_placa_B':(0,0,55,58,0,25,640,1400,1050),
 'l_paraf_A':(0,0,50,55,0,25,620,1400,1000),'l_paraf_B':(0,0,50,55,0,25,620,1400,1000),'l_esp_A':(0,0,50,55,0,25,600,1400,1000),
 'l_pronta_A':(0,0,40,55,0,25,580,1400,1000),'l_pronta_B':(0,0,40,55,0,25,580,1400,1000),
 'f_fechar_A':(0,0,50,62,0,25,680,1400,1100),'f_fechar_B':(0,0,50,62,0,25,680,1400,1100),'f_paraf':(0,0,-25,50,0,25,620,1400,1000),
 'c_cima':(0,0,55,52,0,25,520,1400,1000),'c_leds':(0,0,5,52,0,25,520,1400,1000),'c_insertos':(0,0,5,40,0,25,380,1400,1000),'c_esp':(0,0,20,55,0,25,500,1400,1000),'c_baixo':(0,0,0,0,0,0,560,1400,1050),
}
C['p_tampa']=(0,0,15,55,0,25,620,800,600); C['p_base']=(0,0,15,55,0,25,620,800,600); C['p_chassi']=(0,0,5,55,0,25,540,800,600)
for p in ['p_botao','p_miolo','p_disco','p_botao_montado','p_giratorio','p_anel','p_acrilico','p_tampa_bat','p_trava_step','p_trava_usb','p_suporte']: C[p]=None
def r(n):
    c=C[n]
    if c is None: args=['--camera=0,0,0,55,0,25,300','--viewall','--autocenter','--imgsize=800,600']
    else: args=['--camera='+','.join(str(v) for v in c[:7]),f'--imgsize={c[7]},{c[8]}']
    p=subprocess.run(['xvfb-run','-a','openscad','-o',f'{OUT}/{n}.png','-D',f'cena="{n}"','--projection=o','--colorscheme=Tomorrow',*args,CAD+'/manual2.scad'],capture_output=True,text=True)
    e=[l for l in p.stderr.splitlines() if 'ERROR' in l or 'WARNING' in l]
    return n,e[:3]
if __name__=='__main__':
    nomes=sys.argv[1:] or list(C)
    with ThreadPoolExecutor(4) as ex:
        for n,e in ex.map(r,nomes): print('ok' if not e else 'ERRO',n,e)
