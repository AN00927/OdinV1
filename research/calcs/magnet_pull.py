"""Pull between two small disc magnets face to face (the forearm lid's magnet catch, job R2).

ESTIMATE (E). Model: two identical coaxial, axially magnetised cylinders, attracting, in the magnetic-charge
model (each end face carries a surface charge +-M, M = Br / mu0), integrated numerically. It ignores the magnets'
own demagnetisation and any misalignment, so treat the numbers as +-20 %.

Calibration (from memory, unverified): a supplier lists a Ø5 x 2 N45 disc at about 0.65 kg (6.4 N) on a thick
steel plate. A magnet on thick steel pulls like two magnets at contact (mirror image). This model gives 5.6 N
for Ø5 x 2 at Br 1.33 T (N45) at 0.2 mm, so it agrees within the expected error.

Run: python -I research/calcs/magnet_pull.py
Import: from magnet_pull import pull; pull(D_mm, L_mm, gap_mm, Br=1.18) -> N (positive = attraction)

Gap = everything between the two magnet faces: plastic skin, glue, the lid's seating gap. The tiny-gap end
(< 0.1 mm) is not resolved by the grid; don't use it.
"""
import numpy as np

MU0 = 4e-7 * np.pi
BR = {"N35": 1.18, "N42": 1.30, "N45": 1.33, "N52": 1.43}   # remanence, typical mid values (T)


def _face_pair(R, dz, nr=60, nt=180):
    """Integral of dz / r^3 over two coaxial discs of radius R at axial distance dz (unit charge density).
    By symmetry a point on disc 1 is put at (r1, 0) and weighted by its ring's area."""
    r1 = (np.arange(nr) + 0.5) / nr * R
    w1 = 2 * np.pi * r1 * (R / nr)
    r2 = (np.arange(nr) + 0.5) / nr * R
    t2 = (np.arange(nt) + 0.5) / nt * 2 * np.pi
    RR2, TT2 = np.meshgrid(r2, t2, indexing="ij")
    w2 = (RR2 * (R / nr) * (2 * np.pi / nt)).ravel()
    x2, y2 = (RR2 * np.cos(TT2)).ravel(), (RR2 * np.sin(TT2)).ravel()
    tot = 0.0
    for a, wa in zip(r1, w1):
        d2 = (x2 - a) ** 2 + y2 ** 2 + dz ** 2
        tot += wa * np.sum(w2 * dz / d2 ** 1.5)
    return tot


def pull(D_mm, L_mm, gap_mm, Br=BR["N35"]):
    """Attraction (N) between two identical disc magnets (dia D, length L, mm) face to face at `gap_mm`."""
    R, L, g = D_mm / 2e3, L_mm / 1e3, gap_mm / 1e3
    M = Br / MU0
    faces_a = [(0.0, +1), (-L, -1)]          # magnet A: north face up at z 0
    faces_b = [(g, -1), (g + L, +1)]          # magnet B: south face down at z g (attracting)
    F = sum(sa * sb * _face_pair(R, zb - za) for za, sa in faces_a for zb, sb in faces_b)
    return -MU0 / (4 * np.pi) * M * M * F


if __name__ == "__main__":
    gaps = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0, 1.5]
    print("N35 (Br 1.18 T): pull between two identical disc magnets face to face, N per pair (E, +-20 %)")
    print("gap (mm) " + "".join(f"{g:6.1f}" for g in gaps))
    for D, L in [(3, 2), (4, 2), (5, 1), (5, 2), (6, 2), (6, 3)]:
        print(f"Ø{D} x {L}   " + "".join(f"{pull(D, L, g):6.2f}" for g in gaps))
