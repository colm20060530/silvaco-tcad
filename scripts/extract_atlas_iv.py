"""Extract terminal I–V data from the verified ATLAS two-electrode SSF layout."""
import argparse
import csv
import json
import math
import shlex
from pathlib import Path

# Verified on ATLAS 5.30.0.R. Each terminal has applied V, terminal V, and I.
LAYOUT = ("6", "2", "601", "20", "3", "602", "21")


def finite(value):
    number = float(value.replace("D", "E").replace("d", "e"))
    if not math.isfinite(number):
        raise ValueError("non-finite number")
    return number


def positive(value):
    number = finite(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be positive")
    return number


def read_ssf(path, electrode):
    lines = path.read_text(encoding="ascii", errors="replace").splitlines()
    if not lines or lines[0].strip() != "v ATLAS":
        raise ValueError("expected an ATLAS SSF log beginning with 'v ATLAS'")
    names = None
    layout_seen = False
    records = []
    for line_no, line in enumerate(lines, 1):
        fields = line.split()
        if not fields:
            continue
        tag, *payload = fields
        if tag == "f":
            terminals = shlex.split(line)[1:]
            if names is not None or len(terminals) != 3 or terminals[0] != "2":
                raise ValueError(f"line {line_no}: expected one two-electrode SSF header")
            names = terminals[1:]
            if len(set(names)) != 2 or electrode not in names:
                raise ValueError(f"line {line_no}: electrode must be one of {names}")
        elif tag == "p":
            if layout_seen or names is None or tuple(payload) != LAYOUT:
                raise ValueError(f"line {line_no}: unsupported SSF column layout {payload}")
            layout_seen = True
        elif tag == "d":
            if not layout_seen or len(payload) != 6:
                raise ValueError(f"line {line_no}: data record without matching header or columns")
            try:
                values = [finite(value) for value in payload]
            except ValueError as exc:
                raise ValueError(f"line {line_no}: invalid numeric record") from exc
            start = names.index(electrode) * 3
            records.append(tuple(values[start:start + 3]))
    if not records:
        raise ValueError("expected one SSF layout header and at least one I–V record")
    return records


def crossing(points, target):
    """Return the first upward crossing, interpolated in acquisition order."""
    if points[0][1] == target:
        return points[0][0], "threshold_met"
    if points[0][1] > target:
        return None, "starts_above_threshold"
    for (v0, i0), (v1, i1) in zip(points, points[1:]):
        if i0 < target <= i1:
            return v0 + (v1 - v0) * (target - i0) / (i1 - i0), "threshold_met"
    return None, "threshold_not_reached"


def one_sweep(points, direction):
    voltages = [point[0] for point in points]
    if direction == "reverse":
        if any(v > 1e-12 for v in voltages):
            raise ValueError("reverse mode expects non-positive terminal voltages")
        voltages = [-v for v in voltages]
    elif any(v < -1e-12 for v in voltages):
        raise ValueError("forward mode expects non-negative terminal voltages")
    if any(v1 < v0 for v0, v1 in zip(voltages, voltages[1:])):
        raise ValueError("voltage reverses direction; extract one sweep at a time")
    return list(zip(voltages, (abs(current) for _, current in points)))


def fit_resistance(points, area, low, high):
    fit = [(current / area, voltage) for voltage, current in points
           if low <= current / area <= high]
    if len(fit) < 2:
        return None, len(fit)
    mean_j = sum(j for j, _ in fit) / len(fit)
    mean_v = sum(v for _, v in fit) / len(fit)
    variance = sum((j - mean_j) ** 2 for j, _ in fit)
    if variance == 0:
        return None, len(fit)
    covariance = sum((j - mean_j) * (v - mean_v) for j, v in fit)
    return covariance / variance, len(fit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--electrode", required=True)
    parser.add_argument("--area-cm2", type=positive, required=True)
    parser.add_argument("--current-scale", type=positive, required=True,
                        help="multiplier from the raw current column to total amperes")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--reverse-threshold-a", type=positive)
    mode.add_argument("--forward-target-a", type=positive)
    parser.add_argument("--fit-j", nargs=2, type=positive, metavar=("LOW", "HIGH"))
    parser.add_argument("--csv", type=Path, help="create a new normalized CSV")
    args = parser.parse_args()
    if args.fit_j and (args.reverse_threshold_a or args.fit_j[0] >= args.fit_j[1]):
        parser.error("--fit-j requires a forward sweep and LOW < HIGH")
    try:
        rows = read_ssf(args.log, args.electrode)
        current = [(v, raw * args.current_scale) for _, v, raw in rows]
        if any(not math.isfinite(i) or not math.isfinite(i / args.area_cm2) for _, i in current):
            raise ValueError("current conversion overflow")
        result = {
            "electrode": args.electrode, "samples": len(rows),
            "area_cm2": args.area_cm2, "current_scale": args.current_scale,
            "last_terminal_voltage_v": current[-1][0], "last_current_a": current[-1][1]
        }
        if args.reverse_threshold_a is not None:
            points = one_sweep(current, "reverse")
            bv, status = crossing(points, args.reverse_threshold_a)
            result.update(bv_v=bv, bv_status=status, threshold_a=args.reverse_threshold_a)
        if args.forward_target_a is not None or args.fit_j:
            points = one_sweep(current, "forward")
            if args.forward_target_a is not None:
                vf, status = crossing(points, args.forward_target_a)
                result.update(vf_v=vf, vf_status=status, target_a=args.forward_target_a)
            if args.fit_j:
                resistance, count = fit_resistance(points, args.area_cm2, *args.fit_j)
                result.update(ron_sp_ohm_cm2=resistance, fit_points=count, fit_j_a_cm2=args.fit_j)
        output = json.dumps(result, allow_nan=False, indent=2)
        if args.csv:
            with args.csv.open("x", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(("applied_v", "terminal_v", "raw_current", "current_a", "j_a_cm2"))
                for (applied, v, raw), (_, total) in zip(rows, current):
                    writer.writerow((applied, v, raw, total, total / args.area_cm2))
        print(output)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{parser.prog}: {exc}\n")


if __name__ == "__main__":
    main()
