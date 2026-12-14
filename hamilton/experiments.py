"""Exact challenge enumeration, real and simulated views, and a laboratory fork."""
import csv, json, time, statistics
from itertools import product
from pathlib import Path
from protocol import graph, edges, commit, respond, simulate, verify, extract, RNG
OUT=Path(__file__).parent/'results'


def enumerate_false(k):
    # Vertex 4 has no outgoing edge. The prover commits faithfully and
    # tries to open the natural order on a cycle challenge.
    G={(i,i+1) for i in range(4)}
    table=[]
    for _ in range(k):
        st=commit(G,5)
        row=[verify(G,5,st.first,b,respond(st,b,range(5))) for b in (0,1)]
        if row != [True,False]:
            raise RuntimeError('unexpected branch results')
        table.append(row)
    return sum(all(table[i][bit] for i,bit in enumerate(tape))
               for tape in product((0,1),repeat=k))


def run():
    OUT.mkdir(exist_ok=True)
    with (OUT/'exact.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['k','accepted','total','probability'])
        for k in (1,2,4,6,8,10,12):
            a=enumerate_false(k)
            w.writerow([k,a,2**k,a/2**k])
    G=graph()
    views={}
    with (OUT/'views.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['source','challenge','accepted','trials','bytes','median_generation_ns'])
        for kind in ('real','simulated'):
            for b in (0,1):
                good=0
                times=[]
                for _ in range(1000):
                    start=time.perf_counter_ns()
                    if kind=='real':
                        st=commit(G,5)
                        first,ans=st.first,respond(st,b,range(5))
                    else:
                        first,_,ans=simulate(G,5,b)
                    times.append(time.perf_counter_ns()-start)
                    good+=verify(G,5,first,b,ans)
                w.writerow([kind,b,good,len(times),len(first)+1+len(ans),statistics.median(times)])
                views[kind+str(b)]=dict(first=first.hex(),challenge=b,answer=ans.hex())
    (OUT/'examples.json').write_text(json.dumps(views,indent=2)+'\n')
    st=commit(G,5)
    cycle=extract(G,5,st.first,respond(st,0),respond(st,1,range(5)))
    print('Cycle recovered in deliberate lab fork:',cycle)
    for weights in [(2,8),(4,6)]:
        a,b=weights
        print('weights',weights,'output',(a+b)%17,'coefficients',(a,(b-a)%17))


if __name__=='__main__':
    run()
