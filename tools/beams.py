"""Задачи 1–9: статически определимые балки. Точный расчёт (sympy) + генерация LaTeX/TikZ.

Единицы: длины в l, силы в ql, интенсивности в q, моменты в ql^2 (q = l = 1).
Ось x — от левого конца балки вправо.
Нагрузки:
  ('q', a, b, wa, wb, label)   распределённая, интенсивность вниз > 0 (линейно от wa к wb)
  ('F', x, F, label)           сосредоточенная сила, вниз > 0
  ('C', x, C, label)           пара сил, по часовой стрелке > 0
Опоры: ('fix', x) заделка, ('pin', x) шарнирно-неподвижная, ('roll', x) шарнирно-подвижная.
"""
import os
import sympy as sp

X = sp.Symbol('x')
OUT = os.path.join(os.path.dirname(__file__), '..', 'solutions', 'gen')
os.makedirs(OUT, exist_ok=True)
R = sp.Rational

# исходные данные: табл. 1.1 строка 0, табл. 1.2 строка 1
L, L1, L2 = 1, 2, 3
q1, q2, P1, P2, Mm = 2, 3, -4, 2, 4

PROBLEMS = {
    1: dict(title='Консоль, заделка слева', length=L + L1,
            supports=[('fix', 0)],
            loads=[('q', 0, L, -q1, -q1, 'q_1'), ('q', L, L + L1, q2, q2, 'q_2')],
            dims=[0, L, L + L1], dimlab=['L=l', 'L_1=2l'],
            note=r'Нагрузка $q_1$ на схеме направлена вверх, $q_2$~— вниз; обе по таблице положительны, '
                 r'поэтому направления сохраняем.'),
    2: dict(title='Консоль, заделка справа', length=L + L1,
            supports=[('fix', L + L1)],
            loads=[('q', 0, L + L1, q1, q1, 'q_1'), ('C', L, Mm, 'M')],
            dims=[0, L, L + L1], dimlab=['L=l', 'L_1=2l'],
            note=r'Пара $M$ на схеме: верхняя стрелка вправо, нижняя влево, то есть по часовой стрелке.'),
    3: dict(title='Однопролётная балка, пара сил в пролёте', length=L1 + L,
            supports=[('pin', 0), ('roll', L1 + L)],
            loads=[('q', 0, L1, q1, q1, 'q_1'), ('C', L1, Mm, 'M')],
            dims=[0, L1, L1 + L], dimlab=['L_1=2l', 'L=l'],
            note=r'Пара $M$ действует по часовой стрелке.'),
    4: dict(title='Однопролётная балка, пара сил на опоре', length=L1 + L,
            supports=[('pin', 0), ('roll', L1 + L)],
            loads=[('C', 0, -Mm, 'M'), ('F', L1, P1, 'P_1')],
            dims=[0, L1, L1 + L], dimlab=['L_1=2l', 'L=l'],
            note=r'Пара $M$ приложена на левой опоре и действует против часовой стрелки. '
                 r'$P_1=-4ql$: знак «минус» означает, что сила направлена противоположно стрелке на схеме, то есть вверх.'),
    5: dict(title='Балка с консолью слева', length=2 * L + L1,
            supports=[('roll', L), ('pin', 2 * L + L1)],
            loads=[('q', 0, 2 * L, q1, q1, 'q_1')],
            dims=[0, L, 2 * L, 2 * L + L1], dimlab=['L=l', 'L=l', 'L_1=2l'],
            note=None),
    6: dict(title='Балка с консолью справа', length=L + L1 + L2,
            supports=[('pin', 0), ('roll', L + L1)],
            loads=[('q', 0, L, q1, q1, 'q_1'), ('F', L + L1 + L2, P1, 'P_1')],
            dims=[0, L, L + L1, L + L1 + L2], dimlab=['L=l', 'L_1=2l', 'L_2=3l'],
            note=r'$P_1=-4ql$ направлена противоположно стрелке на схеме, то есть вверх.'),
    7: dict(title='Балка с двумя консолями', length=L + L1 + L2,
            supports=[('roll', L), ('pin', L + L1)],
            loads=[('C', 0, Mm, 'M'), ('q', L, L + L1, q2, q2, 'q_2'), ('F', L + L1 + L2, P2, 'P_2')],
            dims=[0, L, L + L1, L + L1 + L2], dimlab=['L=l', 'L_1=2l', 'L_2=3l'],
            note=r'Пара $M$ на левом конце действует по часовой стрелке.'),
    8: dict(title='Балка с двумя консолями и парой сил на опоре', length=L + L1 + L2,
            supports=[('roll', L), ('pin', L + L1)],
            loads=[('F', 0, P1, 'P_1'), ('C', L, -Mm, 'M'), ('F', L + L1 + L2, P2, 'P_2')],
            dims=[0, L, L + L1, L + L1 + L2], dimlab=['L=l', 'L_1=2l', 'L_2=3l'],
            note=r'Пара $M$ над левой опорой действует против часовой стрелки. '
                 r'$P_1=-4ql$ направлена вверх, $P_2=2ql$~— вниз, как на схеме.'),
    9: dict(title='Однопролётная балка с треугольной нагрузкой', length=L,
            supports=[('pin', 0), ('roll', L)],
            loads=[('C', 0, -Mm, 'M'), ('q', 0, L, 0, 3 * q1, '3q_1')],
            dims=[0, L], dimlab=['L=l'],
            note=r'Интенсивность растёт от нуля на левой опоре до $3q_1=6q$ на правой. '
                 r'Пара $M$ на левой опоре действует против часовой стрелки.'),
}


def tex(v, frac=True):
    v = sp.nsimplify(v)
    if v.is_Rational:
        if v.q == 1:
            return str(v.p).replace('-', '-')
        s = '-' if v < 0 else ''
        return rf'{s}\tfrac{{{abs(v.p)}}}{{{v.q}}}'
    return sp.latex(v)


def dec(v, n=3):
    s = f'{float(v):.{n}f}'.rstrip('0').rstrip('.')
    return s.replace('.', '{,}').replace('-', '-')


def fmt(v):
    """Значение для текста: дробь, а если не рационально — десятичное."""
    v = sp.nsimplify(v)
    if v.is_Rational:
        return tex(v)
    return dec(v)


def w_at(ld, t):
    _, a, b, wa, wb, _ = ld
    return R(wa) + (R(wb) - R(wa)) * (t - a) / (b - a)


def solve(p):
    loads = p['loads']
    sup = p['supports']
    # неизвестные
    unk = []
    for kind, xs in sup:
        unk.append(('R', xs, sp.Symbol(f'R_{xs}')))
        if kind == 'fix':
            unk.append(('MR', xs, sp.Symbol(f'M_{xs}')))
    t = sp.Symbol('t')

    def resultants():
        out = []
        for ld in loads:
            if ld[0] == 'q':
                _, a, b, *_ = ld
                W = sp.integrate(w_at(ld, t), (t, a, b))
                xc = sp.integrate(w_at(ld, t) * t, (t, a, b)) / W if W != 0 else 0
                out.append(('F', xc, W))
            elif ld[0] == 'F':
                out.append(('F', R(ld[1]), R(ld[2])))
            else:
                out.append(('C', R(ld[1]), R(ld[2])))
        return out
    res = resultants()
    # уравнения: сумма Y и сумма моментов (против ч.с.) относительно x=0
    eqY = sum(s for k, xs, s in unk if k == 'R') - sum(F for k, xc, F in res if k == 'F')
    eqM = sum(s * xs for k, xs, s in unk if k == 'R') - sum(s for k, xs, s in unk if k == 'MR') \
        - sum(F * xc for k, xc, F in res if k == 'F') - sum(C for k, xc, C in res if k == 'C')
    sol = sp.solve([eqY, eqM], [s for *_, s in unk], dict=True)[0]
    reac = [(k, xs, sol[s]) for k, xs, s in unk]
    return reac, res


def internal(p, reac, a, b):
    """Q(x), M(x) на участке (a, b) — от сил левее сечения. M>0 — растянуты нижние волокна."""
    t = sp.Symbol('t')
    Q = 0
    M = 0
    for k, xs, v in reac:
        if xs <= a:
            if k == 'R':
                Q += v
                M += v * (X - xs)
            else:  # реактивный момент заделки (по часовой > 0)
                M += v
    for ld in p['loads']:
        if ld[0] == 'F' and ld[1] <= a:
            Q -= ld[2]
            M -= ld[2] * (X - ld[1])
        elif ld[0] == 'C' and ld[1] <= a:
            M += ld[2]
        elif ld[0] == 'q':
            _, c, d, *_ = ld
            if c <= a:
                top = X if d >= b else d
                Q -= sp.integrate(w_at(ld, t), (t, c, top))
                M -= sp.integrate(w_at(ld, t) * (X - t), (t, c, top))
    return sp.expand(Q), sp.expand(M)


def segments(p):
    pts = {0, p['length']}
    for ld in p['loads']:
        if ld[0] == 'q':
            pts |= {ld[1], ld[2]}
        else:
            pts.add(ld[1])
    for _, xs in p['supports']:
        pts.add(xs)
    pts = sorted(R(v) for v in pts)
    return list(zip(pts[:-1], pts[1:]))


# ---------------- TikZ ----------------
def scheme_tikz(p, reac, U, numeric=True):
    Lt = p['length']
    o = []
    o.append(rf'\draw[line width=1.6pt] (0,0)--({Lt*U:.3f},0);')
    for kind, xs in p['supports']:
        X0 = xs * U
        if kind == 'fix':
            sgn = -1 if xs == 0 else 1
            o.append(rf'\draw[very thick] ({X0:.3f},-0.65)--({X0:.3f},0.65);')
            o.append(rf'\foreach \yy in {{-0.6,-0.4,...,0.61}}{{\draw ({X0:.3f},\yy)--++({0.17*sgn},-0.14);}}')
        elif kind == 'pin':
            o.append(rf'\pinsup{{{X0:.3f}}}')
        else:
            o.append(rf'\rollsup{{{X0:.3f}}}')
    wmax = max([abs(v) for ld in p['loads'] if ld[0] == 'q' for v in ld[3:5]] + [1])
    for ld in p['loads']:
        if ld[0] == 'q':
            _, a, b, wa, wb, lab = ld
            up = (wa + wb) < 0
            n = max(2, int(round((b - a) * U / 0.28)))
            hs = lambda w: 0.25 + 0.5 * abs(w) / wmax if (wa != wb) else 0.6
            pts = []
            for i in range(n + 1):
                xx = a + (b - a) * i / n
                w = wa + (wb - wa) * i / n
                h = (0.6 * abs(w) / wmax if wa != wb else 0.6)
                pts.append((xx * U, h))
                if h > 0.08:
                    if up:
                        o.append(rf'\draw[-{{Stealth[length=1.8mm]}},Mc] ({xx*U:.3f},{-h:.3f})--({xx*U:.3f},-0.04);')
                    else:
                        o.append(rf'\draw[-{{Stealth[length=1.8mm]}},Mc] ({xx*U:.3f},{h:.3f})--({xx*U:.3f},0.04);')
            sg = -1 if up else 1
            o.append(r'\draw[thick,Mc] ' + '--'.join(f'({x:.3f},{sg*h:.3f})' for x, h in pts) + ';')
            mid = (a + b) / 2 * U
            hmid = max(h for _, h in pts)
            val = abs(wa) if wa == wb else abs(wb)
            txt = rf'${lab}={tex(val)}q$' if val != 1 else rf'${lab}=q$'
            if up:
                o.append(rf'\node[Mc,below,font=\small] at ({mid:.3f},{-hmid-0.02:.3f}) {{{txt}}};')
            else:
                o.append(rf'\node[Mc,above,font=\small] at ({mid:.3f},{hmid+0.02:.3f}) {{{txt}}};')
        elif ld[0] == 'F':
            _, xs, F, lab = ld
            X0 = xs * U
            txt = rf'${lab}={tex(abs(F))}ql$'
            if F > 0:
                o.append(rf'\draw[force] ({X0:.3f},1.25)--({X0:.3f},0.05) node[pos=0,above,font=\small] {{{txt}}};')
            else:
                o.append(rf'\draw[force] ({X0:.3f},0.05)--({X0:.3f},1.25) node[above,font=\small] {{{txt}}};')
        else:
            _, xs, C, lab = ld
            X0 = xs * U
            txt = rf'${lab}={tex(abs(C))}ql^2$'
            under_q = any(l2[0] == 'q' and l2[1] <= xs <= l2[2] and l2[3] + l2[4] > 0 for l2 in p['loads'])
            at_sup = any(s2 == xs for _, s2 in p['supports'])
            if under_q and not at_sup:   # рисуем под балкой
                if C > 0:
                    o.append(rf'\draw[cpl] ({X0+0.42:.3f},-0.25) arc (330:210:0.48);')
                else:
                    o.append(rf'\draw[cpl] ({X0-0.42:.3f},-0.25) arc (210:330:0.48);')
                o.append(rf'\node[acol,font=\small] at ({X0:.3f},-0.95) {{{txt}}};')
            else:
                if C > 0:  # по часовой
                    o.append(rf'\draw[cpl] ({X0-0.42:.3f},0.25) arc (150:30:0.48);')
                else:
                    o.append(rf'\draw[cpl] ({X0+0.42:.3f},0.25) arc (30:150:0.48);')
                o.append(rf'\node[acol,font=\small] at ({X0:.3f},1.5) {{{txt}}};')
    # реакции
    if numeric:
        for k, xs, v in reac:
            X0 = xs * U
            fixed_here = any(kind == 'fix' and s == xs for kind, s in p['supports'])
            if k == 'R':
                if v == 0:
                    continue
                dx = 0 if not fixed_here else (-0.75 if xs == 0 else 0.75)
                y0 = -0.75 if not fixed_here else -0.1
                lab = rf'$R={tex(abs(v))}ql$'
                if v > 0:
                    o.append(rf'\draw[react] ({X0+dx:.3f},{y0-0.9:.3f})--({X0+dx:.3f},{y0:.3f}) node[pos=0,left,font=\small] {{{lab}}};')
                else:
                    o.append(rf'\draw[react] ({X0+dx:.3f},{y0:.3f})--({X0+dx:.3f},{y0-0.9:.3f}) node[left,font=\small] {{{lab}}};')
            else:
                if v == 0:
                    continue
                sgn = -1 if xs == 0 else 1
                cx = X0 + sgn * 0.75
                lab = rf'$M_R={tex(abs(v))}ql^2$'
                if v > 0:
                    o.append(rf'\draw[rcpl] ({cx-0.42:.3f},0.3) arc (150:30:0.48);')
                else:
                    o.append(rf'\draw[rcpl] ({cx+0.42:.3f},0.3) arc (30:150:0.48);')
                o.append(rf'\node[fcol,font=\small,{"left" if xs == 0 else "right"}] at ({cx + sgn*0.3:.3f},0.9) {{{lab}}};')
    # размеры
    yd = -2.3
    for (x0, x1), lab in zip(zip(p['dims'][:-1], p['dims'][1:]), p['dimlab']):
        o.append(rf'\draw[dim] ({x0*U:.3f},{yd})--({x1*U:.3f},{yd}) node[midway,fill=white,inner sep=1pt,font=\small] {{${lab}$}};')
    for x0 in p['dims']:
        o.append(rf'\draw[thin] ({x0*U:.3f},{yd-0.15})--({x0*U:.3f},{yd+0.35});')
    return o


def diagram(segs, funcs, U, yscale, name, color, invert, labels):
    """Эпюра: funcs[i] — выражение на участке i. invert: откладывать положительные вниз (эпюра M)."""
    o = []
    s = -1 if invert else 1
    o.append(rf'\begin{{axis}}[epura,y={yscale:.4f}cm,at={{(0,0)}}]')
    for (a, b), f in zip(segs, funcs):
        n = 2 if sp.degree(f, X) <= 1 else 40
        pts = []
        for i in range(n + 1):
            xx = a + (b - a) * R(i, n)
            pts.append((float(xx), s * float(f.subs(X, xx))))
        coords = ' '.join(f'({x:.4f},{y:.4f})' for x, y in pts)
        o.append(rf'\addplot[{color},thick,fill={color}!10] coordinates {{({float(a):.4f},0) {coords} ({float(b):.4f},0)}} \closedcycle;')
        # штриховка
        for i in range(0, 1000):
            xh = float(a) + 0.12 * i / U * 2.3
            if xh >= float(b) - 1e-6:
                break
            if xh <= float(a) + 1e-6:
                continue
            yv = s * float(f.subs(X, xh))
            if abs(yv) > 1e-9:
                o.append(rf'\draw[{color}!55,very thin] (axis cs:{xh:.4f},0)--(axis cs:{xh:.4f},{yv:.4f});')
    o.append(rf'\draw[thin] (axis cs:0,0)--(axis cs:{float(segs[-1][1]):.4f},0);')
    for xx, v, side in labels:
        y = s * float(v)
        if abs(float(v)) < 1e-12:
            continue
        anch = ('above' if y > 0 else 'below')
        if side == 'l':
            anch += ' right'
        elif side == 'r':
            anch += ' left'
        o.append(rf'\node[{color},{anch},font=\scriptsize,inner sep=1.5pt] at (axis cs:{float(xx):.4f},{y:.4f}) {{${fmt(v)}$}};')
    o.append(r'\end{axis}')
    return o


def build(n, p):
    reac, res = solve(p)
    segs = segments(p)
    QM = [internal(p, reac, a, b) for a, b in segs]
    Lt = p['length']
    U = min(2.3, 12.5 / Lt)
    lines = []
    A = lines.append
    A(rf'\problem{{{n}}}{{{p["title"]}}}')
    A(r'\given{$L=l$, $L_1=2l$, $L_2=3l$; $q_1=2q$, $q_2=3q$, $P_1=-4ql$, $P_2=2ql$, $M=4ql^2$.}')
    if p['note']:
        A(r'\par ' + p['note'])
    # --- реакции ---
    A(r'\head{Опорные реакции}')
    sup = p['supports']
    names = {}
    if len(sup) == 1:
        xs = sup[0][1]
        names[('R', xs)] = 'R'
        names[('MR', xs)] = 'M_R'
    else:
        for i, (kind, xs) in enumerate(sup):
            names[('R', xs)] = 'R_' + 'AB'[i]

    def moment_terms(pt):
        """Члены уравнения ΣM относительно точки pt, против часовой > 0 (без реакций)."""
        terms = []
        for ld, (k, xc, F) in zip(p['loads'], res):
            if k == 'F':
                arm = xc - pt
                if arm == 0 or F == 0:
                    continue
                val = -F * arm
                if ld[0] == 'q':
                    _, a, b, wa, wb, _ = ld
                    if wa == wb:
                        fstr = rf'{tex(abs(wa))}\cdot{tex(b-a)}'
                    else:
                        fstr = rf'\tfrac12\cdot{tex(max(abs(wa),abs(wb)))}\cdot{tex(b-a)}'
                else:
                    fstr = tex(abs(F))
                terms.append((val, rf'{fstr}\cdot{tex(abs(arm))}'))
            else:
                terms.append((-F, tex(abs(F))))
        return terms

    def join(terms):
        s = ''
        for i, (v, t) in enumerate(terms):
            sign = '-' if v < 0 else ('+' if i else '')
            s += f' {sign} {t}'
        return s.strip()

    if len(sup) == 1:
        xs = sup[0][1]
        Rv = [v for k, s_, v in reac if k == 'R'][0]
        Mv = [v for k, s_, v in reac if k == 'MR'][0]
        ysum = []
        for ld, (k, xc, F) in zip(p['loads'], res):
            if k == 'F' and F != 0:
                if ld[0] == 'q':
                    _, a, b, wa, wb, _ = ld
                    fstr = rf'{tex(abs(wa))}\cdot{tex(b-a)}' if wa == wb else rf'\tfrac12\cdot{tex(max(abs(wa),abs(wb)))}\cdot{tex(b-a)}'
                else:
                    fstr = tex(abs(F))
                ysum.append((-F, fstr))
        A(r'\[\textstyle\sum Y = R ' + (join(ysum) if ysum[0][0] < 0 else '+ ' + join(ysum)) + r' = 0'
          rf'\;\Rightarrow\; R = {tex(Rv)}\,ql;\]')
        mt = moment_terms(xs)
        A(r'\[\textstyle\sum M_{\text{задел}} = -M_R ' + ('' if mt and mt[0][0] < 0 else '+ ') + join(mt) + r' = 0'
          rf'\;\Rightarrow\; M_R = {tex(Mv)}\,ql^2.\]')
    else:
        (ka, xa), (kb, xb) = sup
        RA = [v for k, s_, v in reac if k == 'R' and s_ == xa][0]
        RB = [v for k, s_, v in reac if k == 'R' and s_ == xb][0]
        mtA = moment_terms(xa)
        mtB = moment_terms(xb)
        dAB = xb - xa
        A(r'\[\textstyle\sum M_A = R_B\cdot' + tex(dAB) + ' ' + ('' if not mtA or mtA[0][0] < 0 else '+ ') + join(mtA)
          + rf' = 0\;\Rightarrow\; R_B = {tex(RB)}\,ql;\]')
        A(r'\[\textstyle\sum M_B = -R_A\cdot' + tex(dAB) + ' ' + ('' if not mtB or mtB[0][0] < 0 else '+ ') + join(mtB)
          + rf' = 0\;\Rightarrow\; R_A = {tex(RA)}\,ql.\]')
        A(r'$A$~— левая опора ($x=' + tex(xa) + r'l$), $B$~— правая ($x=' + tex(xb) + r'l$).')
        tot = sum(F for k, xc, F in res if k == 'F')
        A(rf'\chk $\sum Y = R_A + R_B - {tex(tot) if tot >= 0 else "(" + tex(tot) + ")"} = {tex(RA)} + {tex(RB) if RB >= 0 else "(" + tex(RB) + ")"} - {tex(tot) if tot >= 0 else "(" + tex(tot) + ")"} = 0$.')
    # --- участки ---
    A(r'\head{Поперечные силы и изгибающие моменты}')
    A(r'\begin{center}\small\renewcommand{\arraystretch}{1.5}')
    A(r'\begin{tabular}{@{}c l l c c@{}}\toprule')
    A(r'Участок & $Q_y(x)$, $ql$ & $M_x(x)$, $ql^2$ & $Q_y$ на концах & $M_x$ на концах\\\midrule')
    extremes = []
    for i, ((a, b), (Q, M)) in enumerate(zip(segs, QM)):
        Qa, Qb, Ma, Mb = Q.subs(X, a), Q.subs(X, b), M.subs(X, a), M.subs(X, b)
        A(rf'${tex(a)}\le x\le {tex(b)}$ & ${sp.latex(Q)}$ & ${sp.latex(M)}$ & ${fmt(Qa)};\ {fmt(Qb)}$ & ${fmt(Ma)};\ {fmt(Mb)}$\\')
        if sp.degree(Q, X) >= 1:
            for r_ in sp.solve(sp.Eq(Q, 0), X):
                if r_.is_real and a < r_ < b:
                    extremes.append((r_, M.subs(X, r_), i))
    A(r'\bottomrule\end{tabular}\end{center}')
    for r_, Mv, i in extremes:
        Q = QM[i][0]
        A(rf'На участке ${tex(segs[i][0])}\le x\le{tex(segs[i][1])}$ поперечная сила меняет знак: '
          rf'$Q_y = {sp.latex(Q)} = 0$ при $x_0 = {sp.latex(sp.nsimplify(r_))}'
          + (rf'\approx {dec(r_)}' if not sp.nsimplify(r_).is_Rational else '')
          + rf'\,l$. Там момент экстремален: $M_x(x_0) = {sp.latex(sp.nsimplify(sp.simplify(Mv)))}'
          + (rf'\approx {dec(Mv)}' if not sp.nsimplify(Mv).is_Rational else '') + r'\,ql^2$.')
    # максимумы
    cand_Q = []
    cand_M = []
    for (a, b), (Q, M) in zip(segs, QM):
        cand_Q += [Q.subs(X, a), Q.subs(X, b)]
        cand_M += [M.subs(X, a), M.subs(X, b)]
    cand_M += [Mv for _, Mv, _ in extremes]
    Qmax = max(cand_Q, key=lambda v: abs(float(v)))
    Mmax = max(cand_M, key=lambda v: abs(float(v)))
    # где Mmax
    # --- рисунок ---
    yQ = 1.25 / max(abs(float(v)) for v in cand_Q)
    yM = 1.4 / max(abs(float(v)) for v in cand_M)
    labQ, labM = [], []
    for (a, b), (Q, M) in zip(segs, QM):
        for xx, side in ((a, 'l'), (b, 'r')):
            labQ.append((xx, Q.subs(X, xx), side))
            labM.append((xx, M.subs(X, xx), 'c'))
    # убираем повторы M (M непрерывна, кроме мест приложения пар)
    seen = []
    labM2 = []
    for xx, v, sd in labM:
        if any(xx == x2 and sp.simplify(v - v2) == 0 for x2, v2 in seen):
            continue
        seen.append((xx, v))
        labM2.append((xx, v, sd))
    # для скачков M метки слева/справа
    labM3 = []
    for xx, v, sd in labM2:
        same_x = [w for x2, w, _ in labM2 if x2 == xx]
        if len(same_x) > 1:
            # первая — слева от точки, вторая — справа
            sd = 'r' if v == same_x[0] else 'l'
        labM3.append((xx, v, sd))
    for r_, Mv, _ in extremes:
        labM3.append((r_, Mv, 'c'))
    # убираем повторы Q на стыках без скачка
    labQ2 = []
    for i, (xx, v, sd) in enumerate(labQ):
        dup = [1 for x2, v2, sd2 in labQ2 if x2 == xx and sp.simplify(v - v2) == 0]
        if dup:
            continue
        labQ2.append((xx, v, sd))
    A(rf'\begin{{figure}}[H]\centering\def\U{{{U:.4f}}}\begin{{tikzpicture}}')
    lines.extend(scheme_tikz(p, reac, U))
    A(r'\begin{scope}[yshift=-3.85cm]')
    lines.extend(diagram(segs, [Q for Q, _ in QM], U, yQ, 'Name', 'Qc', False, labQ2))
    A(rf'\node[font=\small,left] at (-0.25,0) {{$Q_y$, $ql$}};')
    A(r'\end{scope}')
    A(r'\begin{scope}[yshift=-6.75cm]')
    lines.extend(diagram(segs, [M for _, M in QM], U, yM, 'Name', 'Mc', True, labM3))
    A(rf'\node[font=\small,left] at (-0.25,0) {{$M_x$, $ql^2$}};')
    A(r'\end{scope}')
    A(r'\end{tikzpicture}')
    A(rf'\caption{{Задача {n}: схема с найденными реакциями, эпюры $Q_y$ и $M_x$ (эпюра $M_x$~— на растянутых волокнах)}}\end{{figure}}')
    # проверка
    jumps = []
    A(r'\chk[Проверка эпюр] Скачки $Q_y$ равны сосредоточенным силам и реакциям, скачки $M_x$~— парам сил; '
      r'на каждом участке $\mathrm{d}M_x/\mathrm{d}x = Q_y$: ' +
      ', '.join(rf'$\frac{{\mathrm d}}{{\mathrm dx}}\bigl({sp.latex(M)}\bigr) = {sp.latex(sp.diff(M, X))}$'
                for (Q, M) in QM if sp.degree(M, X) >= 1) + '.')
    # где максимумы
    def where(val, cands_pos):
        return ''
    A(rf'\answer{{$|Q|_{{\max}} = {fmt(abs(Qmax))}\,ql$, $|M|_{{\max}} = {fmt(abs(Mmax)) if sp.nsimplify(Mmax).is_Rational else sp.latex(sp.nsimplify(sp.simplify(abs(Mmax)))) + r"\approx" + dec(abs(Mmax))}\,ql^2$.}}')
    with open(os.path.join(OUT, f'beam{n}.tex'), 'w') as fh:
        fh.write('\n'.join(lines) + '\n')
    print(f'--- задача {n}: реакции', [(k, str(xs), str(v)) for k, xs, v in reac], 'Qmax', Qmax, 'Mmax', Mmax,
          'extremes', [(str(r_), str(sp.simplify(m))) for r_, m, _ in extremes])
    for (a, b), (Q, M) in zip(segs, QM):
        print(f'   [{a},{b}] Q={Q}  M={M}  Q:{Q.subs(X,a)}..{Q.subs(X,b)}  M:{M.subs(X,a)}..{M.subs(X,b)}')
    # самопроверка: у правого конца Q и M должны совпасть с правой реакцией/нулём
    Qe, Me = QM[-1][0].subs(X, Lt), QM[-1][1].subs(X, Lt)
    # сила/пара/реакция в точке x = Lt
    for k, xs, v in reac:
        if xs == Lt:
            if k == 'R':
                Qe += v
            else:
                Me += v
    for ld in p['loads']:
        if ld[0] == 'F' and ld[1] == Lt:
            Qe -= ld[2]
        if ld[0] == 'C' and ld[1] == Lt:
            Me += ld[2]
    assert sp.simplify(Qe) == 0 and sp.simplify(Me) == 0, (n, Qe, Me)


if __name__ == '__main__':
    for n, p in PROBLEMS.items():
        build(n, p)
