"""Run with python3 demo.py or python3 demo.py --live."""
from pathlib import Path
from struct import unpack
import json, sys
from protocol import graph,commit,respond,simulate,verify,extract
from experiments import enumerate_false

G=graph(5)
C=list(range(5))

def show(first,b,answer):
    print('  challenge',b,'|', 'permutation' if not b else 'cycle',
          unpack('>5H',answer[:10]),'| openings',(len(answer)-10)//16,
          '| bytes',len(first)+1+len(answer),'| accepted',verify(G,5,first,b,answer))


def main():
    print('Five vertices. Public directed edges:',sorted(G))
    if '--live' in sys.argv:
        st=commit(G,5)
        print('25 commitments fixed. First digest:',st.first[:32].hex())
        b=input('Choose graph (0) or cycle (1): ').strip()
        if b not in ('0','1'):
            raise SystemExit('Invalid challenge. Session closed.')
        show(st.first,int(b),respond(st,int(b),C))
    print('Real responses on separate fresh states')
    for b in (0,1):
        st=commit(G,5)
        show(st.first,b,respond(st,b,C))
    print('Simulated responses without a witness')
    for b in (0,1):
        show(*simulate(G,5,b))
    print('Laboratory fork on a fresh first message')
    st=commit(G,5)
    print('  Both answers reveal',extract(G,5,st.first,respond(st,0),respond(st,1,C)))
    print('False directed path | accepted strings at k=8:', enumerate_false(8),'of 256')
    print('Same dot product with (1,1), different polynomials over F_17')
    for a,b in [(2,8),(4,6)]:
        print(' ',(a,b),'->',(a+b)%17,'| first message',a,'+', (b-a)%17,'t')
    views=json.loads((Path(__file__).parent/'results/examples.json').read_text())
    for r in views.values():
        if not verify(G,5,bytes.fromhex(r['first']),r['challenge'],bytes.fromhex(r['answer'])):
            raise RuntimeError('saved transcript rejected')
    print('Verified',len(views),'saved transcripts.')


if __name__=='__main__':
    main()
