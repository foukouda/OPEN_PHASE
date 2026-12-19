"""Current and temperature of the battery line of OPEN_PHASE: J3 to R9 to J5, and the GND1 return from J5 to J3.

Same model as power_paths.py (DC conduction in the pours, heat in the whole board, still air at 25 C).
The return has no shunt: its pour is solved here and its heat added to the board.

    python battery_path.py            23, 35 A with and without the contacts of the XT60PW
"""
import sys

import numpy as np

import power_paths as pp

pp.PHASES, pp.SHUNT, pp.INA = ('B',), {'B': 'R9'}, {'B': 'IC10'}
pp.IN_NET, pp.OUT_NET = {'B': 'IN-B'}, {'B': 'OUT-B'}
pp.ESC_SIDE, pp.MOTOR_SIDE = 'J3', 'J5'
pp.WINDOW_X, pp.WINDOW_Y = (-32.4, 32.4), (8.0, 38.6)
pp.R_CONTACT = 0.5e-3        # assumed for a mated XT60 contact: check against the Amass specification
RETURN = 'GND1'


class BatteryPath(pp.PhasePaths):
    def _current_static(self):
        super()._current_static()
        eg = self.eg
        self.own_r = pp.rasterize(self.geom, eg, [RETURN])
        self.idx_r = -np.ones(self.own_r.shape, np.int64)
        self.n_r = int((self.own_r >= 0).sum())
        self.idx_r[self.own_r >= 0] = np.arange(self.n_r)
        self.pin_r = {}
        for ref in ('J3', 'J5'):
            p = self.pads[(ref, '1')]
            assert p['net'] == RETURN
            ii, jj = eg.disc(p['xy'], p['drill'] / 2)
            c = self.idx_r[:, ii, jj].ravel()
            self.pin_r[ref] = c[c >= 0]
            assert len(self.pin_r[ref]), ref
        self.solver_r = pp.Solver()

    def solve_current(self, currents, t_e):
        out = super().solve_current(currents, t_e)
        i, n, a, b, g, faces = currents['B'], self.n_r, [], [], [], []
        rho = pp.RHO_20 * (1 + pp.ALPHA * (t_e - 20))
        for l in range(4):
            for axis in (0, 1):
                i1, i2 = pp.pairs(self.idx_r[l], axis)
                r1, r2 = pp.pairs(rho[l], axis)
                m = (i1 >= 0) & (i2 >= 0)
                a.append(i1[m]); b.append(i2[m]); g.append((self.tcu[l] / ((r1 + r2) / 2))[m])
        for k, ref in enumerate(('J3', 'J5')):
            a.append(self.pin_r[ref]); b.append(np.full(len(self.pin_r[ref]), n + k))
            g.append(np.full(len(self.pin_r[ref]), pp.G_PIN_E))
        a, b, g = (np.concatenate(x) for x in (a, b, g))
        # copper islands without a pin: a negligible tie to the reference keeps the matrix regular
        ground = np.full(n + 2, 1e-6)
        ground[n] = pp.G_GROUND_E
        rhs = np.zeros(n + 2)
        rhs[n + 1] = i
        v = self.solver_r(pp.network(n + 2, a, b, g, ground), rhs)
        p, heat = g * (v[a] - v[b]) ** 2, np.zeros(n + 2)
        np.add.at(heat, a, p / 2); np.add.at(heat, b, p / 2)
        out['p_cell'][self.own_r >= 0] += heat[:n]
        out['paths']['B'].update(R_return=float((v[n + 1] - v[n]) / i), P_return=float(heat.sum()))
        return out

    def solve_heat(self, p_cells, p_nodes, rise):
        extra = {}
        contacts = [p for nd, p in p_nodes.items() if nd not in self.body_t.values()]
        if contacts:
            extra = {self.pin_t[(ref, '1')]: contacts[0] for ref in ('J3', 'J5')}
        self.p_extra = sum(extra.values())
        return super().solve_heat(p_cells, {**p_nodes, **extra}, rise)


def main():
    m = BatteryPath(0.2, 0.2)
    rise = None
    for case in pp.CASES:
        for i in (23.0, 35.0):
            s, el, rise = m.solve(i, case, rise=rise)
            p, ph = s['paths']['B'], s['phases']['B']
            net = {n: max(float(el['j'][l][m.own_e[l] == q].max()) for l in range(4)) for q, n in enumerate(m.power)}
            t = pp.T_AMB + rise
            print(f"{case:9s} {i:.0f} A: R in/out/return {p['R_in'] * 1e3:.3f} / {p['R_out'] * 1e3:.3f} / {p['R_return'] * 1e3:.3f} mOhm, "
                  f"heat {s['P_total'] + m.p_extra:.2f} W in, {s['P_lost']:.2f} W out (return {p['P_return']:.2f} W, shunt {p['P_shunt']:.2f} W)")
            print(f"          terminals {ph['pins']['R.1']:.0f} / {ph['pins']['R.4']:.0f} C (limit {pp.pbv_limit(i):.0f}), J3/J5 + pins "
                  f"{ph['pins']['J3']:.0f} / {ph['pins']['J5']:.0f} C, - pins {t[m.pin_t['J3', '1']]:.0f} / {t[m.pin_t['J5', '1']]:.0f} C, "
                  f"IC10 {ph['t_ina']:.0f} C, board max {max(x['t_max'] for x in s['layers']):.0f} C, mean {s['layers'][0]['t_mean']:.0f} C")
            print("          layers", {n: [round(x, 2) for x in v] for n, v in p['shares'].items()}, "density max A/mm2", {k: round(v) for k, v in net.items()})
    return 0


if __name__ == '__main__':
    sys.exit(main())
