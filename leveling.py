import math

start_point = 19
finish_point = 25
H_start = 40.63
H_finish = 36.20

d = [160.84, 160.84, 55.84, 55.84, 55.60, 55.60, 152.83, 152.83, 160.58, 160.58, 91.25, 91.25]
h_instr = [1.56, 1.40, 1.40, 1.42, 1.42, 1.43, 1.43, 1.34, 1.34, 1.38, 1.38, 1.59]
L = [2.94, 1.77, 1.54, 2.90, 1.47, 2.42, 1.44, 2.88, 1.42, 1.69, 1.65, 2.97]
KL = [-5, 44, 136, -36, -156, 220, -69, 105, 26, -19, -2, 66]
KP = [6, -43, -137, 35, 157, -220, 70, -103, -28, 18, 2, -64]
from_pt = [19, 20, 20, 21, 21, 22, 22, 23, 23, 24, 24, 25]
to_pt = [20, 19, 21, 20, 22, 21, 23, 22, 24, 23, 25, 24]


def list_min_to_deg(values):
    return [m / 60 for m in values]


KL_deg = list_min_to_deg(KL)
KP_deg = list_min_to_deg(KP)

KL_rad = [math.radians(x) for x in KL_deg]
KP_rad = [math.radians(x) for x in KP_deg]


def MO():
    return [(a + b) / 2 for a, b in zip(KL, KP)]


def v():
    return [(a - b) / 2 for a, b in zip(KL_rad, KP_rad)]


def h_shtrih():
    tanv = [math.tan(angle) for angle in v()]
    return [round(dd * t, 2) for dd, t in zip(d, tanv)]


def h():
    return [round(hs + ih - lv, 2) for hs, ih, lv in zip(h_shtrih(), h_instr, L)]


mo_res = MO()
v_res = v()
h_sh_res = h_shtrih()
h_res = h()

h_col = "h'"
header = f"{'№':>3} | {'MO':>10} | {'v':>10} | {h_col:>10} | {'h':>10}"
print(header)
print("-" * len(header))

for num, (mo, vv, hs, hh) in enumerate(zip(mo_res, v_res, h_sh_res, h_res), start=1):
    print(f"{num:>3} | {mo:>10.1f} | {vv:>10.4f} | {hs:>10.2f} | {hh:>10.2f}")

h_pr_ls = h_res[::2]
h_obr_ls = h_res[1::2]


# среднее превышение в целых сантиметрах, половина сантиметра округляется от нуля
def mean_cm(h_pr, h_obr):
    s = round(h_pr * 100) - round(h_obr * 100)
    sign = 1 if s >= 0 else -1
    return sign * ((abs(s) + 1) // 2)


h_sr_cm = [mean_cm(a, b) for a, b in zip(h_pr_ls, h_obr_ls)]
h_sr_ls = [c / 100 for c in h_sr_cm]

header = f"{'Сторона':>7} | {'h_пр':>8} | {'h_обр':>8} | {'h_ср':>8}"
print()
print(header)
print("-" * len(header))

for k, (h_pr, h_obr, h_sr) in enumerate(zip(h_pr_ls, h_obr_ls, h_sr_ls), start=1):
    print(f"{k:>7} | {h_pr:>8.2f} | {h_obr:>8.2f} | {h_sr:>8.2f}")

n = len(h_sr_ls)
d_sides = d[::2]
sum_d = sum(d_sides)

H_start_cm = round(H_start * 100)
H_finish_cm = round(H_finish * 100)

sum_h_cm = sum(h_sr_cm)
f_h_cm = sum_h_cm - (H_finish_cm - H_start_cm)

sum_h = sum_h_cm / 100
f_h = f_h_cm / 100
f_dop = sum_d / (2500 * math.sqrt(n))

status = "допустимая невязка" if abs(f_h) <= f_dop else "не в допуске"

print()
print(f"Σd = {sum_d:.2f} м")
print(f"Σhср = {sum_h:+.2f} м")
print(f"f_h = {f_h:+.2f} м")
print(f"Допуск = ±{f_dop:.3f} м")
print(f"Результат: {status}")

total_cm = -f_h_cm

delt_h_cm = [round(total_cm * d_i / sum_d) for d_i in d_sides]

ostatok = total_cm - sum(delt_h_cm)
d_copy = d_sides.copy()

while ostatok != 0:
    idx = d_copy.index(max(d_copy))
    step = 1 if ostatok > 0 else -1
    delt_h_cm[idx] += step
    ostatok -= step
    d_copy[idx] = 0

h_ispr_cm = [a + b for a, b in zip(h_sr_cm, delt_h_cm)]

print()
print(f"Проверка суммы: {sum(delt_h_cm)} см (нужно {total_cm} см)")
for k, (v_i, hc) in enumerate(zip(delt_h_cm, h_ispr_cm), start=1):
    print(f"Сторона {k}: delt_h = {v_i:+d} см, h_испр = {hc / 100:+.2f} м")

heights_cm = [H_start_cm]
print()
print(f"H{start_point} = {H_start:.2f} м")

for k, hc in enumerate(h_ispr_cm):
    new_h = heights_cm[-1] + hc
    heights_cm.append(new_h)
    print(f"h_испр({from_pt[2 * k]}-{to_pt[2 * k]}) = {hc / 100:+.2f} м  ->  H{to_pt[2 * k]} = {new_h / 100:.2f} м")

print(f"\nКонтроль: H{finish_point} = {heights_cm[-1] / 100:.2f} м (должно быть {H_finish:.2f} м)")
print("Совпало:", heights_cm[-1] == H_finish_cm)
