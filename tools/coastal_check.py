"""Three initially up, repairable buoys: offshore warning receipt, minutes.

Run with Python, NumPy, and SciPy. No Mercury binary or simulation required.
Only the complementary coastal race keeps the remaining wave clock running
after the first detection. All durations here are exponential.
"""
from itertools import product

import numpy as np
from scipy.linalg import expm, solve


def receipt(coastal, horizon=140, sp=0.9, buoy_failure=1/68556.34,
            service_failure=1/7485, transmit=1/3):
    nu, repair, recovery = 1/30, 1/13058.35, 1/15
    pre = [('search', j, mask, s) for j, mask, s in
           product(range(3), range(8), range(2))]
    post = [('send', k, s) for k, s in product((1, 2, 3), range(2))]
    states = pre + post
    idx = {state: i for i, state in enumerate(states)}
    Q = np.zeros((len(states), len(states)))
    a = np.zeros(len(states))

    def jump(i, target, rate):
        Q[i, i] -= rate
        if target == 'receipt':
            a[i] += rate
        elif target is not None:
            Q[i, idx[target]] += rate

    for i, state in enumerate(states):
        s = state[-1]
        jump(i, (*state[:-1], 1-s), service_failure if s else recovery)
        if state[0] == 'search':
            _, j, mask, s = state
            for bit in range(3):
                jump(i, ('search', j, mask ^ (1 << bit), s),
                     buoy_failure if mask & (1 << bit) else repair)
            p = sp if mask & (1 << j) else 0
            jump(i, ('send', 3-j, s), nu*p)
            jump(i, ('search', j+1, mask, s) if j < 2 else None, nu*(1-p))
        else:
            _, k, s = state
            if coastal:
                jump(i, ('send', k-1, s) if k > 1 else None, nu)
            if s:
                jump(i, 'receipt', transmit)

    start = idx['search', 0, 7, 1]
    h = solve(-Q, a)
    finite = (h - expm(horizon*Q) @ h)[start]
    # Independent assembly of the two absorbing outcomes checks the integral.
    gen = np.zeros((len(states)+2, len(states)+2))
    gen[:-2, :-2] = Q
    gen[:-2, -2] = a
    gen[:-2, -1] = -Q.sum(axis=1) - a
    assert abs(finite - expm(horizon*gen)[start, -2]) < 1e-11
    return finite, h[start]


if __name__ == '__main__':
    unrestricted, _ = receipt(False)
    joint, eventually = receipt(True)
    assert abs(unrestricted - 0.98276294) < 1e-6  # archived Mercury output
    assert 0 < joint < unrestricted < 1 and joint < eventually <= 1
    # With guaranteed first detection and no outages, delivery races three legs.
    assert abs(receipt(True, sp=1, buoy_failure=0, service_failure=0)[1]
               - (1 - (1/11)**3)) < 1e-11
    print(f'P(receipt <= 140)                         {unrestricted:.10f}')
    print(f'P(receipt <= 140 and receipt < coast)     {joint:.10f}')
    print(f'P(receipt < coast), no reporting cutoff   {eventually:.10f}')
