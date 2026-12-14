"""One-round Blum Hamiltonicity, directed adjacency matrices, educational only.
Each response is a permutation in big-endian uint16s followed by opening salts.
Branch 0 gives old -> new labels. Branch 1 gives a directed cycle in new labels.
"""
from dataclasses import dataclass
from hashlib import sha256
from secrets import SystemRandom, token_bytes
from struct import pack, unpack

RNG = SystemRandom()
DOMAIN = (b'HC1\x00', b'HC1\x01')
S = 16
D = 32


def edges(order):
    return set(zip(order, order[1:]+order[:1]))


def graph(n=5):
    if not 3 <= n <= 65536:
        raise ValueError("need 3 to 65536 vertices")
    return edges(list(range(n))) | {(0,2),(2,4 % n),(3 % n,1)}


def indices(order):
    n = len(order)
    return [order[i-1]*n+order[i] for i in range(n)]


def adjacency(G, perm):
    n = len(perm)
    if any(not (0 <= i < n and 0 <= j < n) for i,j in G):
        raise ValueError('edge outside vertex set')
    a = bytearray(n*n)
    for i,j in G:
        a[n*perm[i]+perm[j]] = 1
    return a


def permutation(n):
    labels = list(range(n))
    RNG.shuffle(labels)
    return labels


@dataclass(frozen=True)
class State:
    first: bytes
    salts: bytes
    perm: tuple


def seal(bits, perm):
    salts = token_bytes(S*len(bits))
    first = b''.join(sha256(DOMAIN[b]+salts[i:i+S]).digest()
                     for i,b in zip(range(0,len(salts),S), bits))
    return State(first, salts, tuple(perm))


def commit(G,n):
    perm = permutation(n)
    return seal(adjacency(G,perm), perm)


def respond(state, challenge, witness=None):
    """A state must be used for only one response in a real execution."""
    n = len(state.perm)
    if challenge == 0:
        order, data = state.perm, state.salts
    elif challenge == 1:
        if sorted(witness) != list(range(n)):
            raise ValueError('invalid witness order')
        order = [state.perm[i] for i in witness]
        data = b''.join(state.salts[S*i:S*i+S] for i in indices(order))
    else:
        raise ValueError('challenge must be a bit')
    return pack(f'>{n}H',*order)+data


def verify(G,n,first,b,answer):
    if not 3 <= n <= 65536 or b not in (0,1) or len(first) != D*n*n:
        return False
    if len(answer) != 2*n + S*(n*n if b==0 else n):
        return False
    order = unpack(f'>{n}H',answer[:2*n])
    if sorted(order) != list(range(n)):
        return False
    salts = answer[2*n:]
    if b == 0:
        bits = adjacency(G,order)
        return all(sha256(DOMAIN[bit]+salts[S*i:S*i+S]).digest()==first[D*i:D*i+D]
                   for i,bit in enumerate(bits))
    return all(sha256(DOMAIN[1]+salts[S*j:S*j+S]).digest()==first[D*i:D*i+D]
               for j,i in enumerate(indices(order)))


def simulate(G,n,b=None):
    """Sample an honest verifier view. Optional forced b is for conditional tests."""
    if b is None:
        b = RNG.randrange(2)
    if b == 0:
        st = commit(G,n)
        return st.first,b,respond(st,0)
    if b != 1:
        raise ValueError('invalid bit')
    order = permutation(n)
    st = seal(adjacency(edges(order),list(range(n))),list(range(n)))
    return st.first,b,respond(st,1,order)


def extract(G,n,first,a0,a1):
    """For a lab fork only. Check both transcripts and recover the original cycle."""
    if not all(verify(G,n,first,b,a) for b,a in enumerate((a0,a1))):
        raise ValueError('need two accepting responses to one first message')
    inv = {v:i for i,v in enumerate(unpack(f'>{n}H',a0[:2*n]))}
    cycle = [inv[i] for i in unpack(f'>{n}H',a1[:2*n])]
    if not edges(cycle) <= G:
        raise ValueError('inconsistent openings')
    return cycle
