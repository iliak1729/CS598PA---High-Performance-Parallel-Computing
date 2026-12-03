#!/usr/bin/env python3

import argparse
import csv
import re
from pathlib import Path


# ============================================================
# Case filename format
# ============================================================

CASE_PATTERN = re.compile(
    r"N(?P<nx>\d+)x(?P<ny>\d+)x(?P<nz>\d+)"
    r"_P(?P<px>\d+)x(?P<py>\d+)x(?P<pz>\d+)"
    r"_O(?P<overlap>\d+)"
    r"_C(?P<coarse>\d+)"
    r"_S(?P<s>\d+)"
    r"_RHS(?P<rhs>\d+)"
    r"_T(?P<target_tol>[^_]+)"
    r"_M(?P<maxit>\d+)"
    r"_rep(?P<repetition>\d+)"
)


# ============================================================
# Numerical value format
# ============================================================

NUMBER = (
    r"(?:[-+]?(?:\d+(?:\.\d*)?|\.\d+)"
    r"(?:[eE][-+]?\d+)?|nan|inf)"
)

TIMING_PATTERN = re.compile(
    rf"^\s*(.+?)\s+({NUMBER})\s+({NUMBER})"
    rf"\s+({NUMBER})%\s*$",
    re.IGNORECASE
)


# ============================================================
# Timing table definitions
# ============================================================

TIMING_FIELDS = {

    "communication": [
        "halo",
        "halo_wait",
        "allreduce_sum",
        "allreduce_max",
        "preconditioner",
    ],

    "computation": [
        "preconditioner",
        "matvec",
        "interior",
        "boundary",
        "dot",
        "vector",
    ],

    "solve": [
        "other",
        "total",
    ],

    "additional": [
        "initialization",
        "cleanup",
    ],

    "construction": [
        "allocation",
        "assembly",
        "J",
        "J_comp",
        "J_comm",
        "matvec",
        "matvec_comp",
        "matvec_comm",
        "JT",
        "JT_comp",
        "JT_comm",
        "column_reduction",
        "assembly_other",
        "factorization",
        "inversion",
        "symmetry",
        "distribution",
        "distribution_comm",
        "distribution_comp",
        "cleanup",
        "other",
        "total",
    ],

    "coarse": [
        "jacobi",
        "JT",
        "JT_comp",
        "JT_comm",
        "inverse",
        "inverse_comp",
        "inverse_comm",
        "J",
        "J_comp",
        "J_comm",
        "addition",
        "total",
    ],
}


# ============================================================
# Overall timing labels
# ============================================================

COMMUNICATION_LABELS = {
    "Halo exchange": "halo",
    "MPI_Waitall": "halo_wait",
    "Allreduce SUM": "allreduce_sum",
    "Allreduce MAX": "allreduce_max",
    "Preconditioning": "preconditioner",
}

COMPUTATION_LABELS = {
    "Preconditioning": "preconditioner",
    "Local matrix-vector": "matvec",
    "Interior stencil": "interior",
    "Boundary stencil": "boundary",
    "Local dot products": "dot",
    "Vector updates": "vector",
}

ADDITIONAL_LABELS = {
    "Initialization": "initialization",
    "Cleanup": "cleanup",
}


# ============================================================
# Function call count labels
# ============================================================

CALL_LABELS = {
    "Halo exchanges": "halo",
    "Allreduce SUM": "allreduce_sum",
    "Allreduce MAX": "allreduce_max",
    "Preconditioning": "preconditioner",
    "Matrix-vector": "matvec",
    "Dot products": "dot",
    "Vector updates": "vector",
}


# ============================================================
# Extract scalar from solver output
# ============================================================

def extract_value(text, label, converter=str, default=None):

    pattern = rf"^{re.escape(label)}:\s*(.*?)\s*$"

    match = re.search(pattern, text, re.MULTILINE)

    if match is None:
        return default

    try:
        return converter(match.group(1))
    except ValueError:
        return default


# ============================================================
# Store timing data
# ============================================================

def store_timing(data, prefix, name, avg, maximum, percentage):

    data[f"{prefix}_{name}_avg"] = float(avg)
    data[f"{prefix}_{name}_max"] = float(maximum)
    data[f"{prefix}_{name}_pct"] = float(percentage)


# ============================================================
# Parse a single simulation output
# ============================================================

def parse_file(path):

    match = CASE_PATTERN.fullmatch(path.stem)

    if match is None:
        raise ValueError("Invalid case filename")

    data = match.groupdict()

    # Convert numerical parameters
    for key in data:
        if key == "target_tol":
            data[key] = float(data[key])
        else:
            data[key] = int(data[key])

    data["campaign"] = path.parent.name
    data["raw_file"] = str(path)

    # --------------------------------------------------------
    # Grid information
    # --------------------------------------------------------

    nx = data["nx"]
    ny = data["ny"]
    nz = data["nz"]

    px = data["px"]
    py = data["py"]
    pz = data["pz"]

    s = data["s"]

    data["ranks"] = px * py * pz

    data["fine_unknowns"] = nx * ny * nz

    data["unknowns_per_rank"] = (
        data["fine_unknowns"] / data["ranks"]
    )

    if data["coarse"]:

        data["ncx"] = (nx + 1) // s - 1
        data["ncy"] = (ny + 1) // s - 1
        data["ncz"] = (nz + 1) // s - 1

        data["coarse_unknowns"] = (
            data["ncx"] * data["ncy"] * data["ncz"]
        )

    else:

        data["ncx"] = 0
        data["ncy"] = 0
        data["ncz"] = 0
        data["coarse_unknowns"] = 0

    # --------------------------------------------------------
    # Read raw output
    # --------------------------------------------------------

    text = path.read_text(errors="replace")

    # --------------------------------------------------------
    # Numerical results
    # --------------------------------------------------------

    data["iterations"] = extract_value(
        text, "Iterations", int
    )

    data["relative_residual"] = extract_value(
        text, "Relative residual", float
    )

    data["rms_error"] = extract_value(
        text, "RMS error", float
    )

    data["converged"] = int(
        extract_value(text, "Converged") == "Yes"
    )

    data["exit_code"] = extract_value(
        text, "Exit code", int
    )

    # --------------------------------------------------------
    # Main execution times
    # --------------------------------------------------------

    data["solve_time"] = extract_value(
        text,
        "Solve time",
        lambda x: float(x.split()[0])
    )

    data["coarse_setup_time"] = extract_value(
        text,
        "Coarse setup time",
        lambda x: float(x.split()[0]),
        default=0.0
    )

    data["total_time"] = (
        data["solve_time"] + data["coarse_setup_time"]
    )

    if data["iterations"] > 0:

        data["time_per_iteration"] = (
            data["solve_time"] / data["iterations"]
        )

    else:
        data["time_per_iteration"] = float("nan")

    # --------------------------------------------------------
    # Initialize timing fields
    # --------------------------------------------------------

    for prefix, names in TIMING_FIELDS.items():

        for name in names:

            data[f"{prefix}_{name}_avg"] = 0.0
            data[f"{prefix}_{name}_max"] = 0.0
            data[f"{prefix}_{name}_pct"] = 0.0

    for name in CALL_LABELS.values():
        data[f"calls_{name}"] = 0

    # --------------------------------------------------------
    # Parse timing tables
    # --------------------------------------------------------

    section = None

    construction_index = 0
    coarse_index = 0

    for line in text.splitlines():

        stripped = line.strip()

        # Identify current section
        if stripped == "COMMUNICATION":
            section = "communication"
            continue

        elif stripped == "COMPUTATION":
            section = "computation"
            continue

        elif stripped == "Additional Timings (Inclusive)":
            section = "additional"
            continue

        elif stripped == "Function Call Counts (Rank 0)":
            section = "calls"
            continue

        elif stripped == "Coarse Inverse Construction":
            section = "construction"
            continue

        elif stripped == "Coarse Preconditioning Breakdown":
            section = "coarse"
            continue

        # ----------------------------------------------------
        # Function call counts
        # ----------------------------------------------------

        if section == "calls":

            for label, name in CALL_LABELS.items():

                call_match = re.fullmatch(
                    rf"{re.escape(label)}\s+(\d+)",
                    stripped
                )

                if call_match:

                    data[f"calls_{name}"] = int(
                        call_match.group(1)
                    )

                    break

            continue

        # ----------------------------------------------------
        # Match timing row
        # ----------------------------------------------------

        timing_match = TIMING_PATTERN.fullmatch(line)

        if timing_match is None:
            continue

        label, avg, maximum, percentage = (
            timing_match.groups()
        )

        label = label.strip()

        # ----------------------------------------------------
        # Overall solver timings
        # ----------------------------------------------------

        if section == "communication":

            if label in COMMUNICATION_LABELS:

                store_timing(
                    data,
                    "communication",
                    COMMUNICATION_LABELS[label],
                    avg,
                    maximum,
                    percentage
                )

        elif section == "computation":

            if label in COMPUTATION_LABELS:

                store_timing(
                    data,
                    "computation",
                    COMPUTATION_LABELS[label],
                    avg,
                    maximum,
                    percentage
                )

            elif label == "Other":

                store_timing(
                    data,
                    "solve",
                    "other",
                    avg,
                    maximum,
                    percentage
                )

            elif label == "Total solve time":

                store_timing(
                    data,
                    "solve",
                    "total",
                    avg,
                    maximum,
                    percentage
                )

        # ----------------------------------------------------
        # Additional timings
        # ----------------------------------------------------

        elif section == "additional":

            if label in ADDITIONAL_LABELS:

                store_timing(
                    data,
                    "additional",
                    ADDITIONAL_LABELS[label],
                    avg,
                    maximum,
                    percentage
                )

        # ----------------------------------------------------
        # Coarse inverse construction
        # ----------------------------------------------------

        elif section == "construction":

            names = TIMING_FIELDS["construction"]

            if construction_index >= len(names):
                raise ValueError(
                    "Unexpected construction timing row"
                )

            store_timing(
                data,
                "construction",
                names[construction_index],
                avg,
                maximum,
                percentage
            )

            construction_index += 1

        # ----------------------------------------------------
        # Coarse preconditioning
        # ----------------------------------------------------

        elif section == "coarse":

            names = TIMING_FIELDS["coarse"]

            if coarse_index >= len(names):
                raise ValueError(
                    "Unexpected coarse timing row"
                )

            store_timing(
                data,
                "coarse",
                names[coarse_index],
                avg,
                maximum,
                percentage
            )

            coarse_index += 1

    # --------------------------------------------------------
    # Validate parsed results
    # --------------------------------------------------------

    if not data["converged"]:
        raise ValueError("Simulation did not converge")

    if data["exit_code"] != 0:
        raise ValueError("Nonzero or missing exit code")

    if data["solve_total_max"] <= 0.0:
        raise ValueError("Missing overall timing table")

    if data["coarse"]:

        if construction_index != len(
            TIMING_FIELDS["construction"]
        ):
            raise ValueError(
                "Incomplete construction timing table"
            )

        if coarse_index != len(
            TIMING_FIELDS["coarse"]
        ):
            raise ValueError(
                "Incomplete coarse timing table"
            )

    # --------------------------------------------------------
    # Derived timing quantities
    # --------------------------------------------------------

    data["communication_total_avg"] = (
        data["communication_halo_avg"]
        + data["communication_allreduce_sum_avg"]
        + data["communication_allreduce_max_avg"]
        + data["communication_preconditioner_avg"]
    )

    data["computation_total_avg"] = (
        data["computation_preconditioner_avg"]
        + data["computation_matvec_avg"]
        + data["computation_dot_avg"]
        + data["computation_vector_avg"]
    )

    data["timing_accounted_avg"] = (
        data["communication_total_avg"]
        + data["computation_total_avg"]
        + data["solve_other_avg"]
    )

    data["timing_accounting_error"] = (
        data["solve_total_avg"]
        - data["timing_accounted_avg"]
    )

    return data


# ============================================================
# Write CSV file
# ============================================================

def write_csv(path, rows):

    if not rows:
        return

    fieldnames = list(rows[0].keys())

    with path.open("w", newline="") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(rows)


# ============================================================
# Parse complete results directory
# ============================================================

def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "results_dir",
        type=Path,
        help="Results directory to parse"
    )

    args = parser.parse_args()

    results_dir = args.results_dir
    raw_dir = results_dir / "raw"

    if not raw_dir.is_dir():

        parser.error(
            f"Raw results directory not found: {raw_dir}"
        )

    total_parsed = 0
    total_failed = 0

    # Each subdirectory corresponds to one campaign
    for campaign_dir in sorted(raw_dir.iterdir()):

        if not campaign_dir.is_dir():
            continue

        rows = []

        for path in sorted(campaign_dir.glob("*.out")):

            # Only parse successfully completed runs
            done_file = Path(str(path) + ".done")

            if not done_file.exists():
                continue

            try:

                data = parse_file(path)

                rows.append(data)

                total_parsed += 1

            except (ValueError, TypeError, OSError) as error:

                print(
                    f"[PARSE ERROR] {path.name}: {error}"
                )

                total_failed += 1

        if not rows:
            continue

        output_file = (
            results_dir / f"{campaign_dir.name}.csv"
        )

        write_csv(output_file, rows)

        print(
            f"[CSV] {output_file}: "
            f"{len(rows)} simulations"
        )

    print()
    print("========================================")
    print(f"Successfully parsed: {total_parsed}")
    print(f"Parsing errors:      {total_failed}")
    print("========================================")

    return int(total_failed > 0)


if __name__ == "__main__":
    raise SystemExit(main())