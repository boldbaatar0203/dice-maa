import sys
def mirror(pts): return [(1000-x,y) for x,y in pts]
# left curtain outline
L = "M178 432 L452 432 C440 530 340 575 300 650 C330 712 420 760 452 832 L412 806 L382 846 L344 804 L306 846 L268 806 L230 846 L196 810 L178 830 Z"
def mir(path):
    out=[]; 
    for tok in path.replace(',',' ').split():
        out.append(tok)
    res=[]; i=0; nums=[]
    toks=path.split()
    r=[]; xs=True
    for t in toks:
        if t[0].isalpha():
            cmd=t[0]; rest=t[1:]; r.append(cmd); xs=True
            if rest: r.append(str(1000-float(rest))); xs=False
        else:
            if xs: r.append(str(1000-float(t))); xs=False
            else: r.append(t); xs=True
    return " ".join(r)
R = mir(L)
# valance with swag bottom
sw=[]; xs=[830,720,610,500,390,280,170]
V="M170 420 C168 285 330 228 500 228 C670 228 832 285 830 420 "
for a,b in zip(xs,xs[1:]): V+=f"Q {(a+b)/2} 478 {b} 420 "
V+="Z"
def svg(theme):
    if theme=='color':
        cur='url(#red)'; val='url(#val)'; ink='#1b0f12'; mask='#f6e7c8'; lip='#e0304a'; bg=None; trim='#f2c14e'; pleat='rgba(0,0,0,0.28)'
    elif theme=='mono':
        cur='#ffffff'; val='#ffffff'; ink='#111'; mask='#ffffff'; lip='#ffffff'; bg=None; trim=None; pleat='rgba(0,0,0,0.45)'
    else: # white on dark
        cur='#111'; val='#111'; ink='#ffffff'; mask='#111'; lip='#111'; bg='#111'; trim=None; pleat='rgba(255,255,255,0.55)'
    s=f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="120 150 760 760" width="1024" height="1024">
<defs>
<linearGradient id="red" x1="0" x2="1"><stop offset="0" stop-color="#7a0a1e"/><stop offset=".35" stop-color="#c8193a"/><stop offset=".7" stop-color="#a5102c"/><stop offset="1" stop-color="#6a0818"/></linearGradient>
<linearGradient id="val" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d42345"/><stop offset="1" stop-color="#8a0c22"/></linearGradient>
<clipPath id="cl"><path d="{L}"/></clipPath><clipPath id="cr"><path d="{R}"/></clipPath>
</defs>
{f'<rect x="120" y="150" width="760" height="760" fill="{bg}"/>' if bg else ''}
<g stroke="{ink}" stroke-width="11" stroke-linejoin="round" stroke-linecap="round">
<path d="{L}" fill="{cur}"/><path d="{R}" fill="{cur}"/>
<g clip-path="url(#cl)" fill="none" stroke="{pleat}" stroke-width="6"><path d="M250 440 C255 560 240 700 232 850"/><path d="M330 440 C330 520 300 580 270 650"/><path d="M400 440 C390 500 350 560 320 630"/><path d="M312 690 C330 740 350 790 360 850"/></g>
<g clip-path="url(#cr)" fill="none" stroke="{pleat}" stroke-width="6"><path d="M750 440 C745 560 760 700 768 850"/><path d="M670 440 C670 520 700 580 730 650"/><path d="M600 440 C610 500 650 560 680 630"/><path d="M688 690 C670 740 650 790 640 850"/></g>
<path d="{V}" fill="{val}"/>
{f'<path d="M830 400 ' + ''.join(f'Q {(a+b)/2} 458 {b} 400 ' for a,b in zip([830,720,610,500,390,280],[720,610,500,390,280,170])) + f'" fill="none" stroke="{trim}" stroke-width="7"/>' if trim else ''}
<!-- tragedy mask -->
<g transform="translate(368 530) rotate(12)"><path d="M-48 -58 C-20 -48 20 -48 48 -58 C56 0 40 50 0 64 C-40 50 -56 0 -48 -58 Z" fill="{mask}"/>
<path d="M-30 -16 Q-18 -28 -8 -14 M8 -14 Q18 -28 30 -16" fill="none" stroke-width="7"/><path d="M-20 38 Q0 12 20 38" fill="none" stroke-width="7"/></g>
<!-- comedy mask -->
<g transform="translate(252 712) rotate(-12)"><path d="M-50 -60 C-20 -50 20 -50 50 -60 C58 0 42 52 0 66 C-42 52 -58 0 -50 -60 Z" fill="{mask}"/>
<path d="M-32 -12 Q-20 -30 -8 -12 M8 -12 Q20 -30 32 -12" fill="none" stroke-width="7"/><path d="M-26 16 Q0 52 26 16 Z" fill="{ink}" stroke-width="5"/></g>
<!-- lips -->
<g transform="translate(500 700)"><path d="M-78 0 C-50 -18 -30 -34 -14 -28 Q0 -22 0 -16 Q0 -22 14 -28 C30 -34 50 -18 78 0 C50 30 25 44 0 44 C-25 44 -50 30 -78 0 Z" fill="{lip}"/><path d="M-78 0 Q0 10 78 0" fill="none" stroke-width="7"/></g>
</g></svg>'''
    return s
for th in ['color','mono','dark']: open(f'logo_{th}.svg','w').write(svg(th))
