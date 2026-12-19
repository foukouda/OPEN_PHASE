"""Ground of the measurement with 35 A in the battery line: GND and GND1 tied at NT1 (star) or joined along their border (full).

Run ../openEMS/export_kicad_geometry.py first, then: python ground_tie.py
"""
import numpy as np, power_paths as pp
from scipy.ndimage import binary_dilation
from scipy.sparse.linalg import splu
G = pp.load_geometry(); W, H = G['size_mm']; T = pp.copper_thickness(); D = [d['thickness'] * 1e-3 for d in G['dielectrics']]
g = pp.Grid(-W / 2, W / 2, -H / 2, H / 2, .2); names = list(G['nets']); own = pp.rasterize(G, g, names)
a, e = names.index('GND'), names.index('GND1'); I = 35.0; rho = pp.RHO_20 * 1.1
pad = {(p['ref'], p['pad']): p for p in G['pads']}
def at(idx, ref, n):
    x, y = pad[(ref, n)]['xy']; i, j = g.cell((x, y)); best = None
    for l in range(4):
        ii, jj = np.nonzero(idx[l, max(0, i - 8):i + 9, max(0, j - 8):j + 9] >= 0)
        for p, q in zip(ii, jj):
            P, Q = p + max(0, i - 8), q + max(0, j - 8); d = np.hypot(g.x[P] - x, g.y[Q] - y) + (0 if l in (0, 3) else .01)
            if best is None or d < best[0]: best = (d, idx[l, P, Q])
    return best[1]
def solve(mode):
    cu = (own == a) | (own == e)
    if mode == 'full':
        k = np.ones((5, 5), bool)
        for l in range(4): cu[l] |= (own[l] < 0) & binary_dilation(own[l] == a, k) & binary_dilation(own[l] == e, k)
    idx = -np.ones(own.shape, int); idx[cu] = np.arange(cu.sum()); n = int(cu.sum()); A, B, C = [], [], []
    tag = own.copy(); tag[cu & (own < 0)] = -5
    for l in range(4):
        for ax in (0, 1):
            i1, i2 = pp.pairs(idx[l], ax); o1, o2 = pp.pairs(tag[l], ax); m = (i1 >= 0) & (i2 >= 0)
            if mode == 'star': m &= o1 == o2
            A.append(i1[m]); B.append(i2[m]); C.append(np.full(m.sum(), T[l] / rho))
    for b in G['barrels']:
        if b['net'] not in ('GND', 'GND1'): continue
        i, j = g.cell(b['xy'])
        big = b['kind'] != 'via'; ii, jj = g.disc(b['xy'], max(b['drill'] / 2, .25))
        c = [idx[l, ii, jj][idx[l, ii, jj] >= 0] for l in range(4)]
        for l in range(3):
            if len(c[l]) and len(c[l + 1]):
                A.append([c[l][0]]); B.append([c[l + 1][0]]); C.append([np.pi * b['drill'] * 1e-3 * pp.PLATING / (rho * (D[l] + T[l]))])
            if big and len(c[l]) > 1:
                A.append(c[l][1:]); B.append(np.full(len(c[l]) - 1, c[l][0])); C.append(np.full(len(c[l]) - 1, 1e5))
    pins = {}
    for r in ('J3', 'J5'):
        p = pad[(r, '1')]; ii, jj = g.disc(p['xy'], p['drill'] / 2); c = idx[:, ii, jj].ravel(); pins[r] = c[c >= 0]
        A.append(pins[r][1:]); B.append(np.full(len(pins[r]) - 1, pins[r][0])); C.append(np.full(len(pins[r]) - 1, 1e6))
    if mode == 'star':   # NT1: 0.5 mm wide, 1 mm long
        A.append([at(np.where(own == a, idx, -1), 'NT1', '1')]); B.append([at(np.where(own == e, idx, -1), 'NT1', '2')]); C.append([T[0] * .5 / rho])
    A, B, C = map(np.concatenate, (A, B, C)); gr = np.full(n, 1e-9); gr[pins['J3'][0]] = 1e9; rhs = np.zeros(n); rhs[pins['J5'][0]] = I
    v = splu(pp.network(n, A.astype(int), B.astype(int), C, gr), permc_spec='MMD_AT_PLUS_A').solve(rhs)
    s = 'star' == mode; gi = np.where(own == a, idx, -1)
    V = {f'{r}.{p}': v[at(gi, r, p)] * 1e6 for r, p in [('IC3', '4'), ('IC9', '9'), ('IC1', '26'), ('IC1', '2'), ('J4', '2'), ('J4', '10'), ('R16', '1'), ('R21', '1'), ('R26', '1'), ('R31', '1'), ('R34', '1'), ('R19', '1'), ('IC10', '2'), ('IC2', '2'), ('IC6', '2')]}
    print(f"== {mode}: return J5-J3 {v[pins['J5'][0]] / I * 1e3:.3f} mOhm, {v[pins['J5'][0]] * 1e3:.1f} mV at {I:.0f} A")
    ref = V['IC3.4']; print('  ground against IC3 (uV):', {k: round(float(x - ref), 1) for k, x in V.items()})
    for c, r in (('U', 'R16'), ('V', 'R21'), ('W', 'R26'), ('battery', 'R31')):
        dv = ref - V[r + '.1']; print(f"  current channel {c}: {dv:.1f} uV = {dv / 1e5 * 1e3:.2f} mA at 100 mV/A")
    # share of the current that leaves the GND1 pour: through the GND copper on the cut x=0
    x = int(g.nx / 2); tot = 0
    for l in range(4):
        m = (idx[l, x] >= 0) & (idx[l, x + 1] >= 0) & (own[l, x] == a) & (own[l, x + 1] == a)
        tot += np.sum((v[idx[l, x + 1][m]] - v[idx[l, x][m]]) * T[l] / rho)
    print(f'  battery current in the measurement ground: {abs(tot):.2f} A ({abs(tot) / I * 100:.0f} %)')
for mode in ('star', 'full'):
    solve(mode)
