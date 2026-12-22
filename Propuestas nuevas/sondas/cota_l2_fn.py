import csv, math, statistics as st
def L2(w, C):
    best = math.ceil(sum(w)/C)
    for a in sorted(set([0] + [x for x in w if 2*x <= C])):
        J1 = [x for x in w if x > C - a]; J2 = [x for x in w if C/2 < x <= C - a]; J3 = [x for x in w if a <= x <= C/2]
        best = max(best, len(J1) + len(J2) + max(0, math.ceil((sum(J3) - (len(J2)*C - sum(J2))) / C)))
    return best
