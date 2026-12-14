"""Readers of the photometric file formats makers publish: IES (LM-63) and EULUMDAT (LDT).

They turn the text of a file into the intensity table of the harness (cd per klm of lamp flux by gamma and C plane),
expanding the symmetry of the file into the planes the calculation interpolates. Only the text is read here; the caller
reads the file. Anything the readers do not support is an error that names it: nothing is guessed.
"""
import re

from lightingharness.core.errors import CalculationError

FULL_CIRCLE_DEG = 360.0
HALF_CIRCLE_DEG = 180.0
QUARTER_CIRCLE_DEG = 90.0
IES_TYPE_C = 1
IES_HEADER_VALUES = 13  # lamps, lumens, multiplier, counts, type, units, size (3), ballast (3)
LDT_LAMP_SET_LINES = 6
LDT_DIRECT_RATIOS = 10
LDT_FIRST_LAMP_LINE = 25  # zero-based index of the line with the number of lamp sets
LDT_SYMMETRY = {0: "none", 1: "axis", 2: "half", 3: "unsupported", 4: "quarter"}
KLM = 1000.0


def _floats(text, what):
    try:
        return [float(token) for token in re.split(r"[\s,]+", text.strip()) if token]
    except ValueError as error:
        raise CalculationError(f"{what}: a value is not a number ({error})") from error


def _take(values, count, what):
    if len(values) < count:
        raise CalculationError(f"{what}: the file ends before its {count} values")
    return values[:count], values[count:]


def _mirror(rows, centre):
    """Add the plane at ``2 * centre - angle`` for every plane below the centre (mirror symmetry about it)."""
    full = dict(rows)
    for angle, row in rows.items():
        mirrored = 2 * centre - angle
        if mirrored not in full:
            full[mirrored] = row
    return full


def expand_planes(rows, symmetry):
    """Planes 0..359.999 from the ones the file stores: ``symmetry`` is none, axis, half (0-180) or quarter (0-90)."""
    if symmetry == "axis":
        return {0.0: next(iter(rows.values()))}
    if symmetry == "quarter":
        rows = _mirror(rows, QUARTER_CIRCLE_DEG)
        symmetry = "half"
    if symmetry == "half":
        rows = {**rows, **{FULL_CIRCLE_DEG - a: r for a, r in rows.items() if 0 < a < HALF_CIRCLE_DEG}}
    return {a % FULL_CIRCLE_DEG: r for a, r in rows.items() if a < FULL_CIRCLE_DEG}


def _record(gammas, planes):
    angles = sorted(planes)
    record = {"gamma_deg": gammas, "c_deg": angles, "intensity_cd_per_klm": [planes[a] for a in angles]}
    if len(angles) == 1:
        record = {"gamma_deg": gammas, "intensity_cd_per_klm": planes[angles[0]]}
    return record


def _ies_symmetry(horizontals):
    last = horizontals[-1]
    if len(horizontals) == 1:
        return "axis"
    return {QUARTER_CIRCLE_DEG: "quarter", HALF_CIRCLE_DEG: "half", FULL_CIRCLE_DEG: "none"}.get(last, "unsupported")


def parse_ies(text, lamp_flux_lm=None):
    """``(record, info)`` of an IES LM-63 file of photometric type C.

    ``info`` has ``lamps``, ``lamp_flux_lm`` (total, from the file or the argument) and ``input_watts``. Candela are
    absolute in the file, so they are divided by the lamp flux to give cd per klm; without a flux in the file (absolute
    photometry, -1) the caller must give ``lamp_flux_lm``.
    """
    lines = text.splitlines()
    tilt = next((i for i, line in enumerate(lines) if line.strip().upper().startswith("TILT=")), None)
    if tilt is None:
        raise CalculationError("IES file: there is no TILT line")
    if lines[tilt].strip().upper() != "TILT=NONE":
        raise CalculationError("IES file: only TILT=NONE is supported")
    numbers = _floats(" ".join(lines[tilt + 1:]), "IES file")
    head, rest = _take(numbers, IES_HEADER_VALUES, "IES file header")
    lamps, lumens, multiplier, n_v, n_h, kind = head[0], head[1], head[2], int(head[3]), int(head[4]), int(head[5])
    if kind != IES_TYPE_C:
        raise CalculationError(f"IES file: photometric type {kind} is not supported (only type C)")
    gammas, rest = _take(rest, n_v, "IES vertical angles")
    horizontals, rest = _take(rest, n_h, "IES horizontal angles")
    flat, _ = _take(rest, n_v * n_h, "IES candela table")
    symmetry = _ies_symmetry(horizontals)
    if symmetry == "unsupported":
        raise CalculationError(f"IES file: the horizontal angles end at {horizontals[-1]}, which is not 0, 90, 180 or 360")
    total = lamp_flux_lm if lamp_flux_lm is not None else (lamps * lumens if lumens > 0 else None)
    if not total or total <= 0:
        raise CalculationError("IES file: it holds no lamp flux (absolute photometry): give the lamp flux")
    scale = multiplier * KLM / total
    rows = {angle: [flat[i * n_v + j] * scale for j in range(n_v)] for i, angle in enumerate(horizontals)}
    return _record(gammas, expand_planes(rows, symmetry)), {"lamps": int(lamps), "lamp_flux_lm": total, "input_watts": head[12]}


def _ldt_lines(text):
    return [line.strip() for line in text.splitlines()]


def _ldt_number(lines, index, what):
    try:
        return float(lines[index].replace(",", "."))
    except (IndexError, ValueError) as error:
        raise CalculationError(f"LDT file: line {index + 1} ({what}) is missing or not a number") from error


def parse_ldt(text):
    """``(record, info)`` of an EULUMDAT file. Intensities are already cd per klm; ``info`` has the lamps, the total lamp
    flux, the input watts and the light output ratio of the luminaire (fraction)."""
    lines = _ldt_lines(text)
    symmetry = LDT_SYMMETRY.get(int(_ldt_number(lines, 2, "symmetry")), "unsupported")
    if symmetry == "unsupported":
        raise CalculationError("LDT file: symmetry about the C90-C270 plane (Isym 3) is not supported")
    planes_n, gammas_n = int(_ldt_number(lines, 3, "number of C planes")), int(_ldt_number(lines, 5, "number of gamma angles"))
    sets = int(_ldt_number(lines, LDT_FIRST_LAMP_LINE, "lamp sets"))
    lamp_lines = lines[LDT_FIRST_LAMP_LINE + 1: LDT_FIRST_LAMP_LINE + 1 + LDT_LAMP_SET_LINES * sets]
    lamps = sum(abs(int(_ldt_number(lamp_lines, k * LDT_LAMP_SET_LINES, "lamps"))) for k in range(sets))
    flux = sum(_ldt_number(lamp_lines, k * LDT_LAMP_SET_LINES + 2, "lamp flux") for k in range(sets))
    watts = sum(_ldt_number(lamp_lines, k * LDT_LAMP_SET_LINES + 5, "watts") for k in range(sets))
    start = LDT_FIRST_LAMP_LINE + 1 + LDT_LAMP_SET_LINES * sets + LDT_DIRECT_RATIOS
    values = _floats(" ".join(lines[start:]), "LDT file")
    angles, rest = _take(values, planes_n, "LDT C angles")
    gammas, rest = _take(rest, gammas_n, "LDT gamma angles")
    flat, _ = _take(rest, planes_n * gammas_n, "LDT intensity table")
    rows = {angle: flat[i * gammas_n:(i + 1) * gammas_n] for i, angle in enumerate(angles)}
    info = {"lamps": lamps, "lamp_flux_lm": flux, "input_watts": watts,
            "output_ratio": _ldt_number(lines, 22, "light output ratio") / 100.0}
    return _record(gammas, expand_planes(rows, symmetry)), info


def parse(text, kind, lamp_flux_lm=None):
    """Read a file of the given kind, ``ies`` or ``ldt``."""
    if kind == "ies":
        return parse_ies(text, lamp_flux_lm)
    if kind == "ldt":
        return parse_ldt(text)
    raise CalculationError(f"unknown photometric file kind {kind!r}: use ies or ldt")
