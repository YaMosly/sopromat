"""Расчёт балки, вариант 001 (схема 0, рис. 1.4): точные дроби + численные значения.
Ось x от левой шарнирно-неподвижной опоры A вправо, прогиб v вверх положителен.
Пишет таблицы для pgfplots в src/data и печатает все числа для пояснительной записки."""
from fractions import Fraction as Fr
import math, os

OUT = os.path.join(os.path.dirname(__file__), '..', 'src', 'data')
os.makedirs(OUT, exist_ok=True)

q = 19e3        # Н/м
l = 1.1         # м
F_ = 1          # F = ql   (в долях ql)
M_ = 0          # M = 0
E = 2e11        # Па
sig = 160e6     # Па
tau_adm = 100e6
L = 6 * l
f_adm = L / 400

# --- реакции (в долях ql) ---
RB = (Fr(F_) * 1 + 3 * Fr(9, 2)) / 6          # ΣM_A = 0
RA = F_ + 3 - RB
print('RA =', RA, 'ql =', float(RA) * q * l / 1e3, 'кН')
print('RB =', RB, 'ql =', float(RB) * q * l / 1e3, 'кН')

def Q(xi):  # xi = x/l, результат в долях ql
    r = RA
    if xi > 1: r -= F_
    if xi > 3: r -= (xi - 3)
    return r

def Mb(xi):  # в долях ql^2
    r = RA * xi
    if xi > 1: r -= F_ * (xi - 1)
    if xi > 3: r -= Fr(1, 2) * (xi - 3) ** 2
    return r

x0 = 3 + (RA - F_)
print('Q=0 at x/l =', x0, float(x0), 'x =', float(x0) * l)
for xi in [0, 1, 3, Fr(4), x0, 5, 6]:
    print(f'  x/l={str(xi):>5}: Q={str(Q(xi)):>7} ({float(Q(xi))*q*l/1e3:8.3f} кН)  M={str(Mb(xi)):>8} ({float(Mb(xi))*q*l*l/1e3:8.3f} кН·м)')
Mmax = Mb(x0)
Mmax_SI = float(Mmax) * q * l * l
print('Mmax =', Mmax, '=', float(Mmax), 'ql^2 =', Mmax_SI / 1e3, 'кН·м')
print('ql =', q * l / 1e3, 'кН; ql^2 =', q * l * l / 1e3, 'кН·м; ql^4 =', q * l ** 4, 'Н·м^3')

# --- прочность: W = b h^2/6 = 25 b^3/6 ---
W_req = Mmax_SI / sig
b_req = (6 * W_req / 25) ** (1 / 3)
print(f'W_req = {W_req*1e6:.2f} см3, b_req = {b_req*100:.3f} см, h = {5*b_req*100:.3f} см')

# --- начальные параметры: EI v = EI th0 x + RA x^3/6 - F<x-l>^3/6 - q<x-3l>^4/24 ---
# в долях ql^4 (x в долях l)
def EIv_noth(xi):
    r = RA * Fr(xi) ** 3 / 6
    if xi > 1: r -= F_ * (Fr(xi) - 1) ** 3 / 6
    if xi > 3: r -= (Fr(xi) - 3) ** 4 / 24
    return r
th0 = -EIv_noth(6) / 6
print('EI th0 =', th0, '=', float(th0), 'ql^3')

def EIv(xi):
    return th0 * xi + (RA * xi ** 3 / 6 - (F_ * (xi - 1) ** 3 / 6 if xi > 1 else 0) - ((xi - 3) ** 4 / 24 if xi > 3 else 0))
def EIth(xi):
    return th0 + RA * xi ** 2 / 2 - (F_ * (xi - 1) ** 2 / 2 if xi > 1 else 0) - ((xi - 3) ** 3 / 6 if xi > 3 else 0)

thB = EIth(Fr(6))
print('EI thB =', thB, '=', float(thB))
# точка max прогиба: EIth = 0, ищем на участке 1..3: th0 + RA x^2/2 - (x-1)^2/2 = 0
lo, hi = 0.0, 6.0
# бисекция по знаку
a, b = 2.0, 4.0
print('th(1)=', float(EIth(1)), 'th(3)=', float(EIth(3)), 'th(4)=', float(EIth(4)))
a, b = (1.0, 3.0) if float(EIth(1)) * float(EIth(3)) < 0 else (3.0, 6.0)
for _ in range(200):
    m = (a + b) / 2
    if float(EIth(a)) * float(EIth(m)) <= 0: b = m
    else: a = m
xf = (a + b) / 2
EIvmax = float(EIv(xf))
print(f'max deflection at x/l = {xf:.5f} (x = {xf*l:.4f} м), EI v = {EIvmax:.5f} ql^4')
# корень лежит на участке 3l..6l: th0 + RA x^2/2 - (x-1)^2/2 - (x-3)^3/6 = 0, решаем Ньютоном
xn = 3.0
for it in range(6):
    g = float(EIth(xn)); dg = float(RA) * xn - (xn - 1) - (xn - 3) ** 2 / 2
    print(f'  Newton it{it}: x={xn:.6f} g={g:.6f}')
    xn -= g / dg
for xi in [1, 2, 3, 4, 5]:
    print(f'  EIv({xi}) = {EIv(Fr(xi))} = {float(EIv(Fr(xi))):.5f}; EIth = {EIth(Fr(xi))} = {float(EIth(Fr(xi))):.5f}')

# --- Мор (численно) для проверки прогиба в точке xf ---
def m_unit(xi, a):   # единичная сила вниз в точке a (в долях l), пролёт 6
    RAu = (6 - a) / 6
    return RAu * xi - (xi - a if xi > a else 0)
N = 60000
s = 0.0
for i in range(N):
    xi = 6 * (i + 0.5) / N
    s += float(Mb(xi)) * m_unit(xi, xf) * 6 / N
print('Mohr: EI*f (вниз) =', s, 'ql^4')

ql4 = q * l ** 4
I_req = abs(EIvmax) * ql4 / (E * f_adm)
b_stiff = (12 * I_req / 125) ** 0.25
print(f'[f] = {f_adm*1000:.2f} мм; I_req = {I_req*1e8:.1f} см4; b_stiff = {b_stiff*100:.3f} см; h = {5*b_stiff*100:.3f}')

def sect(bcm):
    b = bcm / 100; h = 5 * b
    I = b * h ** 3 / 12; W = b * h * h / 6; A = b * h
    f = abs(EIvmax) * ql4 / (E * I)
    s = Mmax_SI / W
    t = 1.5 * float(RB) * q * l / A
    print(f'b={bcm} см h={5*bcm} см: A={A*1e4:.2f} см2 I={I*1e8:.1f} см4 W={W*1e6:.1f} см3 '
          f'sigma={s/1e6:.1f} МПа ({(s/sig-1)*100:+.1f}%) tau={t/1e6:.2f} МПа f={f*1000:.2f} мм ({f/f_adm*100:.1f}% от [f])  mass/m={A*7850:.1f} кг')
for bc in [4.6, 4.7, 5.4, 5.5]:
    sect(bc)

# --- данные для эпюр ---
def dump(name, fn, segs, n=60):
    with open(os.path.join(OUT, name), 'w') as fh:
        fh.write('x y\n')
        for (s0, s1) in segs:
            for i in range(n + 1):
                xi = s0 + (s1 - s0) * i / n
                fh.write(f'{xi:.5f} {fn(xi):.6f}\n')
segs = [(0, 1), (1, 3), (3, 6)]
eps = 1e-9
dump('Q.dat', lambda x: float(Q(min(max(x, 0), 6) if x not in (1, 3) else x)), [(0, 1 - eps), (1 + eps, 3), (3, 6)], 2)
dump('M.dat', lambda x: float(Mb(x)), segs)
dump('v.dat', lambda x: float(EIv(x)), segs)
dump('th.dat', lambda x: float(EIth(x)), segs)

# прогибы/углы в ключевых точках для выбранного сечения
b = 0.055; I = b * (5 * b) ** 3 / 12; EI = E * I
print('EI =', EI, 'Н·м2')
for xi in [0, 1, 2, 3, xf, 4, 5, 6]:
    print(f'  x/l={float(xi):.4f}: v={float(EIv(xi))*ql4/EI*1000:8.3f} мм  th={float(EIth(xi))*q*l**3/EI*1000:8.4f} мрад')
