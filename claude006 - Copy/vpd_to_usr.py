#!/usr/bin/env python3
"""
Convert Valeport .vpd raw data to iSURVEY .usr profile format.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, List

try:
    import gsw  # type: ignore
except ImportError:  # pragma: no cover
    gsw = None

try:
    import matplotlib.pyplot as plt  # type: ignore
except ImportError:  # pragma: no cover
    plt = None


@dataclass
class Sample:
    depth_m: float
    pressure_bar: float
    conductivity_ms_cm: float
    sound_velocity_m_s: float


@dataclass
class VpdMetadata:
    timestamp: str = ""
    instrument: str = ""
    serial_number: str = ""


def _parse_vpd_samples(path: Path) -> tuple[VpdMetadata, List[Sample]]:
    in_data = False
    saw_units_row = False
    metadata = VpdMetadata()
    samples: List[Sample] = []

    # Valeport exports may contain non-UTF-8 characters (e.g. NBSP in headers).
    try:
        handle = path.open("r", encoding="utf-8-sig", newline="")
        handle.read(1)
        handle.seek(0)
    except UnicodeDecodeError:
        handle = path.open("r", encoding="cp1252", newline="")

    with handle:
        reader = csv.reader(handle, delimiter="\t")
        for row in reader:
            if not row:
                continue

            first = row[0].strip()
            if first.startswith("Instrument="):
                metadata.instrument = first.split("=", 1)[1].strip()
            elif first.startswith("Serial_Number="):
                metadata.serial_number = first.split("=", 1)[1].strip()
            elif first.startswith("Time_Stamp="):
                metadata.timestamp = first.split("=", 1)[1].strip()
            if first == "[Data]":
                in_data = True
                continue
            if not in_data:
                continue

            if first.startswith("Date/Time"):
                continue
            if not saw_units_row:
                # Skip line with units (m, PSU, etc.).
                saw_units_row = True
                continue

            if len(row) < 8:
                continue

            try:
                depth_m = float(row[1])
                pressure_bar = float(row[2])
                conductivity = float(row[4])
                sound_velocity = float(row[7])
            except ValueError:
                continue

            samples.append(
                Sample(
                    depth_m=depth_m,
                    pressure_bar=pressure_bar,
                    conductivity_ms_cm=conductivity,
                    sound_velocity_m_s=sound_velocity,
                )
            )

    if not samples:
        raise ValueError(f"No data rows parsed from {path}")
    return metadata, samples


def _extract_downcast(
    samples: Iterable[Sample],
    conductivity_threshold: float,
    min_depth_m: float,
) -> List[Sample]:
    seawater = [s for s in samples if s.conductivity_ms_cm >= conductivity_threshold]
    if not seawater:
        raise ValueError(
            "No seawater segment found. Try lowering conductivity threshold."
        )

    max_idx = max(range(len(seawater)), key=lambda i: seawater[i].depth_m)
    downcast = seawater[: max_idx + 1]

    # Keep non-decreasing depths, allowing tiny sensor noise.
    monotonic: List[Sample] = []
    last_depth = float("-inf")
    for s in downcast:
        if s.depth_m + 0.02 < last_depth:
            continue
        monotonic.append(s)
        last_depth = s.depth_m

    return [s for s in monotonic if s.depth_m >= min_depth_m]


def _decimate_by_depth(samples: Iterable[Sample], interval_m: float) -> List[Sample]:
    selected: List[Sample] = []
    last_depth = float("-inf")
    for sample in samples:
        if not selected or sample.depth_m - last_depth >= interval_m:
            selected.append(sample)
            last_depth = sample.depth_m
    return selected


def _trim_bottom_tail(
    samples: List[Sample],
    use_pressure_depth: bool,
    pressure_to_depth_factor: float,
    drop_last_depth_m: float,
) -> List[Sample]:
    if drop_last_depth_m <= 0 or len(samples) < 2:
        return samples

    if use_pressure_depth:
        max_depth = max(s.pressure_bar * pressure_to_depth_factor for s in samples)
        keep_limit = max_depth - drop_last_depth_m
        trimmed = [
            s for s in samples if (s.pressure_bar * pressure_to_depth_factor) <= keep_limit
        ]
    else:
        max_depth = max(s.depth_m for s in samples)
        keep_limit = max_depth - drop_last_depth_m
        trimmed = [s for s in samples if s.depth_m <= keep_limit]

    # Guardrail: never return empty due to aggressive trim.
    return trimmed if trimmed else samples


def _write_usr(
    path: Path,
    samples: Iterable[Sample],
    use_pressure_depth: bool,
    pressure_to_depth_factor: float,
    use_unesco_depth: bool,
    latitude: float,
) -> None:
    lines = ["iSURVEY 18991230_0000"]
    for sample in samples:
        if use_unesco_depth:
            if gsw is None:
                raise RuntimeError(
                    "UNESCO/TEOS-10 depth requires 'gsw'. Install with: pip install gsw"
                )
            # z_from_p returns negative depth (z coordinate). Pressure is in dbar.
            depth = -float(gsw.z_from_p(sample.pressure_bar, latitude))
        elif use_pressure_depth:
            depth = sample.pressure_bar * pressure_to_depth_factor
        else:
            depth = sample.depth_m
        lines.append(f"{depth:.3f},{sample.sound_velocity_m_s:.3f}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _format_timestamp(text: str) -> str:
    if not text:
        return ""
    for fmt in ("%Y.%m.%d %H:%M:%S.%f", "%Y.%m.%d %H:%M:%S"):
        try:
            dt = datetime.strptime(text, fmt)
            return dt.strftime("%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
    return text


def _depth_of(
    sample: Sample,
    use_pressure_depth: bool,
    pressure_to_depth_factor: float,
    use_unesco_depth: bool,
    latitude: float,
) -> float:
    if use_unesco_depth:
        if gsw is None:
            raise RuntimeError(
                "UNESCO/TEOS-10 depth requires 'gsw'. Install with: pip install gsw"
            )
        return -float(gsw.z_from_p(sample.pressure_bar, latitude))
    if use_pressure_depth:
        return sample.pressure_bar * pressure_to_depth_factor
    return sample.depth_m


def _write_pdf_report(
    path: Path,
    metadata: VpdMetadata,
    samples: List[Sample],
    input_vpd: Path,
    output_usr: Path,
    depth_mode_label: str,
    use_pressure_depth: bool,
    pressure_to_depth_factor: float,
    use_unesco_depth: bool,
    latitude: float,
) -> None:
    if plt is None:
        raise RuntimeError(
            "PDF report requires matplotlib. Install with: pip install matplotlib"
        )
    depths = [
        _depth_of(
            s,
            use_pressure_depth=use_pressure_depth,
            pressure_to_depth_factor=pressure_to_depth_factor,
            use_unesco_depth=use_unesco_depth,
            latitude=latitude,
        )
        for s in samples
    ]
    sv = [s.sound_velocity_m_s for s in samples]

    fig = plt.figure(figsize=(8.27, 11.69))
    ax = fig.add_subplot(111)
    ax.plot(sv, depths, color="tab:blue", linewidth=1.5)
    ax.set_xlabel("Sound velocity (m/s)")
    ax.set_ylabel("Depth (m)")
    ax.set_title("SVP QA Report")
    ax.invert_yaxis()
    ax.grid(True, alpha=0.25)

    ts = _format_timestamp(metadata.timestamp) or "unknown"
    instrument = metadata.instrument or "unknown"
    serial = metadata.serial_number or "unknown"
    depth_min = min(depths) if depths else 0.0
    depth_max = max(depths) if depths else 0.0
    sv_min = min(sv) if sv else 0.0
    sv_max = max(sv) if sv else 0.0
    info = (
        f"Input: {input_vpd.name}\n"
        f"Output: {output_usr.name}\n"
        f"Timestamp: {ts}\n"
        f"Instrument: {instrument}\n"
        f"Serial: {serial}\n"
        f"Depth mode: {depth_mode_label}\n"
        f"Rows: {len(samples)}\n"
        f"Depth range: {depth_min:.3f} - {depth_max:.3f} m\n"
        f"SV range: {sv_min:.3f} - {sv_max:.3f} m/s"
    )
    fig.text(
        0.11,
        0.08,
        info,
        fontsize=9,
        family="monospace",
        va="bottom",
        ha="left",
    )
    fig.tight_layout(rect=[0.06, 0.16, 0.98, 0.98])
    fig.savefig(path, format="pdf")
    plt.close(fig)


@dataclass
class ProcessOptions:
    conductivity_threshold: float = 20.0
    min_depth: float = 1.0
    interval: float = 0.75
    match_existing: bool = False
    use_pressure_depth: bool = False
    pressure_to_depth_factor: float = 1.0
    drop_last_depth: float = 0.0
    use_unesco_depth: bool = False
    latitude: float = 60.0
    report_pdf: Path | None = None


def _apply_presets(options: ProcessOptions) -> ProcessOptions:
    if options.match_existing:
        options.use_pressure_depth = True
        options.pressure_to_depth_factor = 0.991
        if options.min_depth == 1.0:
            options.min_depth = 1.2
        if options.drop_last_depth == 0.0:
            options.drop_last_depth = 0.8
    return options


def process_vpd_file(input_vpd: Path, output_usr: Path, options: ProcessOptions) -> int:
    options = _apply_presets(options)
    metadata, samples = _parse_vpd_samples(input_vpd)
    downcast = _extract_downcast(
        samples=samples,
        conductivity_threshold=options.conductivity_threshold,
        min_depth_m=options.min_depth,
    )
    decimated = _decimate_by_depth(downcast, options.interval)
    decimated = _trim_bottom_tail(
        decimated,
        use_pressure_depth=options.use_pressure_depth,
        pressure_to_depth_factor=options.pressure_to_depth_factor,
        drop_last_depth_m=options.drop_last_depth,
    )
    if not decimated:
        raise ValueError("No output rows left after filtering; adjust parameters.")

    _write_usr(
        output_usr,
        decimated,
        use_pressure_depth=options.use_pressure_depth,
        pressure_to_depth_factor=options.pressure_to_depth_factor,
        use_unesco_depth=options.use_unesco_depth,
        latitude=options.latitude,
    )

    if options.use_unesco_depth:
        depth_mode_label = f"UNESCO/TEOS-10 (lat={options.latitude})"
    elif options.use_pressure_depth:
        depth_mode_label = f"pressure*{options.pressure_to_depth_factor}"
    else:
        depth_mode_label = "Depth column from VPD"

    if options.report_pdf:
        _write_pdf_report(
            path=options.report_pdf,
            metadata=metadata,
            samples=decimated,
            input_vpd=input_vpd,
            output_usr=output_usr,
            depth_mode_label=depth_mode_label,
            use_pressure_depth=options.use_pressure_depth,
            pressure_to_depth_factor=options.pressure_to_depth_factor,
            use_unesco_depth=options.use_unesco_depth,
            latitude=options.latitude,
        )
    return len(decimated)


def process_vpd_directory(directory: Path, options: ProcessOptions) -> list[Path]:
    files = sorted(directory.glob("*.vpd"))
    if not files:
        raise ValueError(f"No .vpd files found in {directory}")
    written: list[Path] = []
    for vpd in files:
        usr_path = vpd.with_name(f"{vpd.stem}_SVP.usr")
        file_options = ProcessOptions(**vars(options))
        if options.report_pdf:
            file_options.report_pdf = vpd.with_name(f"{vpd.stem}_SVP_QA.pdf")
        rows = process_vpd_file(vpd, usr_path, file_options)
        print(f"{vpd.name} -> {usr_path.name} ({rows} rows)")
        if file_options.report_pdf:
            print(f"  PDF: {file_options.report_pdf.name}")
        written.append(usr_path)
    return written


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Convert Valeport .vpd raw cast data to iSURVEY .usr."
    )
    parser.add_argument("input_vpd", nargs="?", type=Path, help="Path to input .vpd file")
    parser.add_argument(
        "--batch-dir",
        type=Path,
        help="Process all .vpd files in this directory.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Output .usr path. Defaults to same base name as input.",
    )
    parser.add_argument(
        "--conductivity-threshold",
        type=float,
        default=20.0,
        help="Minimum conductivity (mS/cm) to treat samples as seawater (default: 20.0).",
    )
    parser.add_argument(
        "--min-depth",
        type=float,
        default=1.0,
        help="Discard samples shallower than this depth in meters (default: 1.0).",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=0.75,
        help="Minimum depth spacing between output rows in meters (default: 0.75).",
    )
    parser.add_argument(
        "--match-existing",
        action="store_true",
        help="Preset tuned to match existing project .usr output style.",
    )
    parser.add_argument(
        "--use-pressure-depth",
        action="store_true",
        help="Compute depth from pressure instead of using Depth column.",
    )
    parser.add_argument(
        "--pressure-to-depth-factor",
        type=float,
        default=1.0,
        help="Multiply pressure by this factor to get depth in meters (default: 1.0).",
    )
    parser.add_argument(
        "--drop-last-depth",
        type=float,
        default=0.0,
        help="Drop samples in the last X meters near max depth (default: 0.0).",
    )
    parser.add_argument(
        "--use-unesco-depth",
        action="store_true",
        help="Use UNESCO/TEOS-10 pressure->depth conversion (requires gsw package).",
    )
    parser.add_argument(
        "--latitude",
        type=float,
        default=60.0,
        help="Latitude in decimal degrees for UNESCO/TEOS-10 depth conversion (default: 60.0).",
    )
    parser.add_argument(
        "--report-pdf",
        type=Path,
        help="Optional output path for 1-page QA PDF report.",
    )
    args = parser.parse_args()
    options = ProcessOptions(
        conductivity_threshold=args.conductivity_threshold,
        min_depth=args.min_depth,
        interval=args.interval,
        match_existing=args.match_existing,
        use_pressure_depth=args.use_pressure_depth,
        pressure_to_depth_factor=args.pressure_to_depth_factor,
        drop_last_depth=args.drop_last_depth,
        use_unesco_depth=args.use_unesco_depth,
        latitude=args.latitude,
        report_pdf=args.report_pdf,
    )

    if args.batch_dir:
        process_vpd_directory(args.batch_dir, options)
        return 0

    if not args.input_vpd:
        raise ValueError("Provide input_vpd or --batch-dir")

    input_vpd: Path = args.input_vpd
    output_usr = args.output if args.output else input_vpd.with_suffix(".usr")
    rows = process_vpd_file(input_vpd, output_usr, options)
    print(f"Wrote {rows} rows to: {output_usr}")
    if options.report_pdf:
        print(f"Wrote QA PDF to: {options.report_pdf}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
