"""Generate publication figures in vector PDF. ReportLab is only needed here."""
from math import cos,sin,pi,hypot,log10
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from statistics import median,quantiles
import csv
from protocol import graph,edges
root=Path(__file__).parent
out=root/'figures'
out.mkdir(exist_ok=True)
ink='#000000'
teal='#000000'
rust='#666666'
grey='#000000'
pale='#BBBBBB'
def start(name,w,h):
    global c
    c=canvas.Canvas(str(out/(name+'.pdf')),pagesize=(w,h),invariant=1)
    c.setTitle(name)
def label(x,y,s,size=9,color=ink,bold=False,align='center'):
    c.setFillColor(HexColor(color))
    c.setFont('Helvetica-Bold' if bold else 'Helvetica',size)
    {'center':c.drawCentredString,'left':c.drawString,'right':c.drawRightString}[align](x,y,str(s))
def line(x,y,X,Y,col=ink,width=1):
    c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.line(x,y,X,Y)
def arrow(x,y,X,Y,col=ink,gap=0):
    d=hypot(X-x,Y-y);a,b=(X-x)/d,(Y-y)/d
    X-=gap*a;Y-=gap*b
    line(x+gap*a,y+gap*b,X,Y,col,1.25)
    for t in (-1,1):
        line(X,Y,X-5*a+t*2*b,Y-5*b-t*2*a,col,1.25)
def dot(x,y,r,col):
    c.setFillColor(HexColor(col));c.circle(x,y,r,fill=1,stroke=0)
def graphs():
    start('relabel',490,154)
    perm=[2,4,1,0,3]
    for h,(title,p) in enumerate([('A   Original graph',list(range(5))),('B   Relabeled graph',perm),('C   Cycle opening',perm)]):
        center=80+h*165
        label(center,141,title,10,ink,True)
        points=[(center+52*sin(2*pi*j/5),74+52*cos(2*pi*j/5)) for j in range(5)]
        for i,j in sorted(graph()):
            cycle=(i,j) in edges(list(range(5)))
            if h==2 and not cycle:continue
            arrow(*points[p[i]],*points[p[j]],teal if cycle else '#A0A0A0',10)
        for i,(x,y) in enumerate(points):
            c.setStrokeColor(HexColor(ink));c.setFillColor(HexColor('#FFFFFF'))
            c.circle(x,y,8.8,fill=1,stroke=1);label(x,y-3,i,9,ink,True)
        label(center,6,['Order  0  1  2  3  4','Map  2  4  1  0  3','Order  2  4  1  0  3'][h],9,grey)
    c.save()
def flow():
    start('messages',239,118)
    for x,s in [(25,'Prover'),(214,'Verifier')]:
        label(x,108,s,9,ink,True);line(x,12,x,102,pale)
    for y,txt,b in [(86,'Commit to every matrix bit',0),(56,'Choose a fresh random bit',1),(26,'Open the graph or the cycle',0)]:
        label(119,y+5,txt,8.7,teal if b else ink)
        arrow(214 if b else 25,y,25 if b else 214,y,teal if b else ink)
    label(119,3,'One challenge per commitment matrix',8.2,grey)
    c.save()
def trace():
    start('weight',238,141)
    for i,x in enumerate([57,181]):
        label(x,130,['Request A','Request B'][i],9.5,ink,True)
        label(x,115,'Encoded trace',9)
        arrow(x,109,x,96,teal)
        label(x,84,'Linear weight claim',8.7)
        arrow(x,78,119+(-12 if not i else 12),62,teal)
    label(119,49,'Shared test on encoded weights',10,teal,True)
    for i,x in enumerate([57,181]):
        arrow(119+(-12 if not i else 12),42,x,24,ink)
        label(x,11,'Proof '+('A' if not i else 'B'),9,ink,True)
    c.save()
def plots(rows):
    start('scaling',490,165)
    for j,title in enumerate(['A   Cost of 128 rounds','B   Cost at 80 vertices']):
        x0=34+j*247
        label(x0-30,152,title,10,ink,True,'left')
        seq=[5,10,20,40,80,160] if not j else [1,8,16,32,64,128]
        X=lambda i:x0+38*i
        Y=lambda v:34+25*(log10(v)+0)
        for v in [1,10,100,1000,10000]:
            line(x0,Y(v),x0+190,Y(v),pale,.55)
            label(x0-5,Y(v)-3,str(v),8,grey,False,'right')
        for i,n in enumerate(seq):
            label(X(i),21,n,8.5,grey)
        label(x0+95,5,'Vertices' if not j else 'Sequential rounds',9,ink)
        for key,col in [('total',ink),('verify_ns',rust)]:
            points=[]
            for i,v in enumerate(seq):
                group=[r[key]/1e6 for r in rows if (r['n'],r['k'])==((v,128) if not j else (80,v))]
                points.append((X(i),Y(median(group))))
            for a,b in zip(points,points[1:]):line(*a,*b,col,1.6)
            for x,y in points:dot(x,y,2.6,col)
    c.save()
def summary():
    rows=[{k:int(v) for k,v in r.items()} for r in csv.DictReader((root/'results/timings.csv').open())]
    assert len(rows)==1080
    for r in rows:
        n,k,z=r['n'],r['k'],r['zeros']
        assert r['bytes']==k*(32*n*n+1+2*n)+16*(z*n*n+(k-z)*n)
        r['total']=sum(r[c] for c in ['commit_ns','response_ns','verify_ns'])
    with (root/'results/summary.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['n','k','median_bytes','commit_ms','answer_ms','verify_ms','total_ms','q1_ms','q3_ms'])
        for n in [5,10,20,40,80,160]:
            for k in [1,8,16,32,64,128]:
                g=[r for r in rows if r['n']==n and r['k']==k]
                assert sorted(r['trial'] for r in g)==list(range(30))
                q=quantiles([r['total'] for r in g],n=4,method='inclusive')
                values=[n,k,int(median(r['bytes'] for r in g))]
                values+=[round(median(r[t] for r in g)/1e6,4) for t in ['commit_ns','response_ns','verify_ns','total']]
                values+=[round(q[i]/1e6,4) for i in (0,2)]
                w.writerow(values)
                if n==80 or k==128:print(values)
    plots(rows)

if __name__=='__main__':
    graphs()
    flow()
    trace()
    summary()
