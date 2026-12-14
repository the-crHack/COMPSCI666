import unittest
from itertools import permutations
from struct import pack
from protocol import graph,edges,commit,respond,verify,extract,simulate,seal,adjacency
from experiments import enumerate_false


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        self.g=graph()
        self.st=commit(self.g,5)
        self.a=[respond(self.st,b,range(5)) for b in (0,1)]

    def test_every_relabeling(self):
        for pi in permutations(range(5)):
            st=seal(adjacency(self.g,pi),pi)
            for b in (0,1):
                self.assertTrue(verify(self.g,5,st.first,b,respond(st,b,range(5))))

    def test_extract_nontrivial_order(self):
        c=[2,0,1,4,3]
        G=edges(c)|{(0,2)}
        st=commit(G,5)
        self.assertEqual(extract(G,5,st.first,respond(st,0),respond(st,1,c)),c)

    def test_conditioned_simulation(self):
        for b in (0,1):
            f,t,a=simulate(self.g,5,b)
            self.assertEqual(t,b)
            self.assertTrue(verify(self.g,5,f,t,a))
            self.assertEqual(len(a),len(self.a[b]))

    def test_opening_integrity(self):
        for b,a in enumerate(self.a):
            for bad in [a[:-1], a+b'x',a[:-1]+bytes([a[-1]^1]),b'\0'*10+a[10:],
                        pack('>H',5)+a[2:]]:
                self.assertFalse(verify(self.g,5,self.st.first,b,bad))

    def test_commitment_integrity(self):
        for b,a in enumerate(self.a):
            for first in (self.st.first[:-1],bytes(800),commit(self.g,5).first):
                self.assertFalse(verify(self.g,5,first,b,a))
        self.assertFalse(verify(self.g-{(0,2)},5,self.st.first,0,self.a[0]))

    def test_no_short_subcycle(self):
        st=commit({(0,1),(1,2),(2,0),(3,4),(4,3)},5)
        self.assertFalse(verify(self.g,5,st.first,1,respond(st,1,range(5))))

    def test_false_graph_and_enumeration(self):
        self.assertEqual(enumerate_false(8),1)
        self.assertEqual(enumerate_false(12),1)

    def test_only_bits(self):
        self.assertFalse(verify(self.g,5,self.st.first,2,self.a[1]))
        with self.assertRaises(ValueError):
            simulate(self.g,5,2)

    def test_boundaries(self):
        for n in [5,10,20,40,80,160]:
            G=graph(n)
            st=commit(G,n)
            for b in [0,1]:
                a=respond(st,b,range(n))
                self.assertEqual(len(a),2*n+16*(n if b else n*n))
                self.assertTrue(verify(G,n,st.first,b,a))


if __name__=='__main__':
    unittest.main()
