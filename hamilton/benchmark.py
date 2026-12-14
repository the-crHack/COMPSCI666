"""30 fresh sessions per size. Record cumulative time at nested prefixes."""
import csv, platform, sys, time
from pathlib import Path
from protocol import graph, commit, respond, verify, RNG
OUT = Path(__file__).parent/'results'
N = (5,10,20,40,80,160)
K = (1,8,16,32,64,128)
clock = time.perf_counter_ns


def run():
    OUT.mkdir(exist_ok=True)
    (OUT/'environment.txt').write_text(platform.platform()+'\n'+sys.version+'\n')
    with (OUT/'timings.csv').open('w',newline='') as f:
        w = csv.writer(f)
        w.writerow('n trial k zeros commitments openings bytes commit_ns response_ns verify_ns'.split())
        for n in N:
            G = graph(n)
            cycle = list(range(n))
            for trial in range(30):
                t0=t1=t2=total=zeros=0
                for k in range(1,129):
                    a = clock()
                    st = commit(G,n)
                    t0 += clock()-a
                    b = RNG.randrange(2)
                    a = clock()
                    answer = respond(st,b,cycle)
                    t1 += clock()-a
                    a = clock()
                    ok = verify(G,n,st.first,b,answer)
                    t2 += clock()-a
                    if not ok:
                        raise RuntimeError('rejected honest execution')
                    zeros += 1-b
                    total += len(st.first)+1+len(answer)
                    openings = zeros*n*n+(k-zeros)*n
                    if total != k*(32*n*n+1+2*n)+16*openings:
                        raise RuntimeError('bad wire size')
                    if k in K:
                        w.writerow([n,trial,k,zeros,n*n*k,openings,total,t0,t1,t2])
                f.flush()
            print('complete',n,flush=True)


if __name__ == '__main__':
    run()
