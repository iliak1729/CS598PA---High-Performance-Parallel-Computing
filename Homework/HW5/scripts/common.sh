#!/bin/bash

# ==========================================================
# Project configuration
# ==========================================================

# Locate the scripts directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Locate the project directory
PROJECT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

# Move to the project directory
cd "$PROJECT_DIR"

# ==========================================================
# Load selected configuration
# ==========================================================

CONFIG_FILE="${CONFIG_FILE:-${SCRIPT_DIR}/config_local.sh}"

if [[ ! -f "$CONFIG_FILE" ]]; then
    echo "ERROR: Configuration file not found: $CONFIG_FILE"
    exit 1
fi

source "$CONFIG_FILE"

# Create output directories
mkdir -p "$RESULTS_DIR"
mkdir -p "$RAW_DIR"

# Ensure consistent numerical formatting
export LC_ALL=C


# ==========================================================
# Initialize a CSV file
# ==========================================================

init_csv() {

    local csv_file="$1"

    local header="solver,mode,N,nx,ny,n,n_interior,h"
    header+=",ranks,px,py,points_per_rank"
    header+=",digits,tolerance,maxiter,repetition"
    header+=",lambda_min,lambda_max,kappa,sqrt_kappa"
    header+=",spectral_radius,cg_factor"
    header+=",estimated_iterations,theoretical_iterations"
    header+=",iterations,iteration_ratio"
    header+=",initial_residual,final_residual,relative_residual"
    header+=",algebraic_error_bound,rms_error,residual_checks"
    header+=",time_total,flops_per_iter,total_flops,gflops"
    header+=",halo_calls,sum_calls,max_calls"
    header+=",time_avg,time_halo,time_sum,time_max,time_other"
    header+=",halo_pct,sum_pct,max_pct,other_pct"
    header+=",exit_code,status"

    echo "$header" > "$csv_file"
}


# ==========================================================
# Extract solver output and append to CSV
# ==========================================================

extract_results() {

    local csv_file="$1"
    local log_file="$2"
    local solver="$3"
    local mode="$4"
    local N="$5"
    local ranks="$6"
    local digits="$7"
    local maxiter="$8"
    local repetition="$9"
    local exit_code="${10}"

    awk \
        -v solver="$solver" \
        -v mode="$mode" \
        -v N="$N" \
        -v ranks="$ranks" \
        -v digits="$digits" \
        -v maxiter="$maxiter" \
        -v repetition="$repetition" \
        -v exit_code="$exit_code" '

        # --------------------------------------------------
        # Remove leading and trailing whitespace
        # --------------------------------------------------

        function trim(s) {
            sub(/^[[:space:]]+/, "", s)
            sub(/[[:space:]]+$/, "", s)
            return s
        }

        # --------------------------------------------------
        # Extract the first numerical value
        # --------------------------------------------------

        function value(key, fields) {

            if (!(key in data))
                return "NaN"

            split(data[key], fields, /[[:space:]]+/)

            return fields[1]
        }

        # --------------------------------------------------
        # Search for either of two possible labels
        # --------------------------------------------------

        function either(key1, key2) {

            if (key1 in data)
                return value(key1)

            return value(key2)
        }

        # --------------------------------------------------
        # Store solver output as key-value pairs
        # --------------------------------------------------

        {
            separator = index($0, ":")

            if (separator > 0) {

                key = trim(substr($0, 1, separator - 1))
                val = trim(substr($0, separator + 1))

                data[key] = val
            }
        }

        # --------------------------------------------------
        # Process extracted values
        # --------------------------------------------------

        END {

            OFS = ","

            # Grid information
            nx = N - 1
            ny = N - 1

            n = N * N
            n_interior = nx * ny

            h = 1.0 / N

            points_per_rank = n / ranks

            # Processor decomposition
            if ("Processor decomposition" in data) {

                split(data["Processor decomposition"],
                      decomposition, /[[:space:]]+/)

                px = decomposition[1]
                py = decomposition[3]

            } else if (ranks == 1) {

                px = 1
                py = 1

            } else {

                px = "NaN"
                py = "NaN"
            }

            # Numerical parameters
            tolerance = value("Tolerance")

            lambda_min = value("Minimum eigenvalue")
            lambda_max = value("Maximum eigenvalue")

            kappa = value("Condition number")
            sqrt_kappa = value("Sqrt condition number")

            if (sqrt_kappa == "NaN" && kappa != "NaN")
                sqrt_kappa = sqrt(kappa)

            spectral_radius = value("Spectral radius")
            cg_factor = value("CG convergence factor")

            # Iteration information
            estimated_iterations = either("Estimated iterations (d*k)", "Estimated iterations")

            theoretical_iterations = either("Theoretical iterations", "Energy norm iteration bound")

            iterations = value("Actual iterations")

            iteration_ratio = either("Ratio k/(d*kappa)", "Ratio k/(d*sqrt(kappa))")

            # Calculate ratio if not explicitly reported
            if (iteration_ratio == "NaN" &&
                iterations != "NaN" &&
                kappa != "NaN" && kappa > 0) {

                if (solver == "par_jpcg")
                    iteration_ratio = iterations / (digits * sqrt(kappa))
                else
                    iteration_ratio = iterations / (digits * kappa)
            }

            # Residual and error information
            initial_residual = value("Initial residual")
            final_residual = value("Final residual")
            relative_residual = value("Relative residual")

            algebraic_error = either("Algebraic error bound", "Estimated algebraic bound")

            rms_error = value("RMS discretization error")
            residual_checks = value("True residual checks")

            # Performance information
            time_total = either("Wall-clock time", "CPU time")

            flops_per_iter = value("FLOPs per iteration")
            total_flops = value("Total FLOPs")
            gflops = value("Performance (GFLOPS)")

            # Communication counters
            halo_calls = value("Halo exchange calls")
            sum_calls = value("Allreduce SUM calls")
            max_calls = value("Allreduce MAX calls")

            # Communication timings
            time_avg = value("Average execution time")
            time_halo = value("Average halo time")
            time_sum = value("Average Allreduce SUM time")
            time_max = value("Average Allreduce MAX time")
            time_other = value("Average other time")

            # Communication percentages
            halo_pct = value("Halo exchange cost")
            sum_pct = value("Allreduce SUM cost")
            max_pct = value("Allreduce MAX cost")
            other_pct = value("Other cost")

            # Determine simulation status
            if (exit_code != 0) {

                status = "failed"

            } else if (iterations == "NaN" ||
                       time_total == "NaN") {

                status = "parse_error"

            } else if (mode == "fixed") {

                if (iterations == maxiter &&
                    data["Benchmark completed"] == "Yes")
                    status = "ok"
                else
                    status = "incomplete"

            } else {

                if (data["Converged"] == "Yes")
                    status = "ok"

                else if (data["Converged"] == "No")
                    status = "not_converged"

                else if (algebraic_error != "NaN" &&
                         tolerance != "NaN" &&
                         algebraic_error ~ /^[0-9.+eE-]+$/ &&
                         algebraic_error + 0 <= tolerance + 0)
                    status = "ok"

                else
                    status = "unverified"
            }

            # Increase precision of calculated values
            OFMT = "%.12g"
            CONVFMT = "%.12g"

            # Write CSV row
            print solver, mode, N, nx, ny, n, n_interior, h, \
                  ranks, px, py, points_per_rank, \
                  digits, tolerance, maxiter, repetition, \
                  lambda_min, lambda_max, kappa, sqrt_kappa, \
                  spectral_radius, cg_factor, \
                  estimated_iterations, theoretical_iterations, \
                  iterations, iteration_ratio, \
                  initial_residual, final_residual, relative_residual, \
                  algebraic_error, rms_error, residual_checks, \
                  time_total, flops_per_iter, total_flops, gflops, \
                  halo_calls, sum_calls, max_calls, \
                  time_avg, time_halo, time_sum, time_max, time_other, \
                  halo_pct, sum_pct, max_pct, other_pct, \
                  exit_code, status
        }

    ' "$log_file" >> "$csv_file"
}


# ==========================================================
# Execute a simulation
# ==========================================================

run_case() {

    local csv_file="$1"
    local solver="$2"
    local N="$3"
    local ranks="$4"
    local digits="$5"
    local maxiter="${6:-0}"
    local repetition="${7:-1}"

    # Convert N to number of interior grid points
    local nx=$((N - 1))

    # Determine execution mode
    local mode="convergence"

    if (( maxiter > 0 )); then
        mode="fixed"
    fi

    # Determine executable
    local executable

    case "$solver" in

        ser_jacobi)
            executable="$SER_JACOBI"
            ;;

        par_jacobi)
            executable="$PAR_JACOBI"
            ;;

        par_jpcg)
            executable="$PAR_JPCG"
            ;;

        *)
            echo "ERROR: Unknown solver: $solver" >&2
            return 1
            ;;
    esac

    # Check simulation parameters
    if (( N < 2 || ranks < 1 || digits < 1 ||
          maxiter < 0 || repetition < 1 )); then

        echo "ERROR: Invalid simulation parameters." >&2
        return 1
    fi

    # Serial Jacobi only supports convergence mode
    if [[ "$solver" == "ser_jacobi" ]]; then

        if (( ranks != 1 || maxiter != 0 )); then
            echo "ERROR: Invalid serial Jacobi parameters." >&2
            return 1
        fi
    fi

    # Check executable
    if [[ ! -x "$executable" ]]; then

        echo "ERROR: Executable not found: $executable" >&2
        return 1
    fi

    # Determine experiment name
    local experiment

    experiment="$(basename "$csv_file" .csv)"

    # Create experiment-specific raw log directory
    local log_dir="${RAW_DIR}/${experiment}"

    mkdir -p "$log_dir"

    # Construct raw log filename
    local log_file

    log_file="${log_dir}/${solver}_N${N}_P${ranks}"
    log_file+="_d${digits}_k${maxiter}_r${repetition}.log"

    # Construct execution command
    local command=()

    if [[ "$solver" == "ser_jacobi" ]]; then

        command=("$executable" "$nx" "$digits")

    else

        command=(
            "${MPI_LAUNCHER[@]}"
            "$MPI_RANK_FLAG"
            "$ranks"
            "$executable"
            "$nx"
            "$digits"
        )

        # Optional fixed iteration count
        if (( maxiter > 0 )); then

            command+=("$maxiter")
        fi
    fi

    # Print simulation information
    printf "%-12s N=%-5d P=%-3d d=%-2d k=%-7d rep=%d\n" \
        "$solver" "$N" "$ranks" "$digits" "$maxiter" "$repetition"

    # Execute simulation and record exit code
    local exit_code=0

    "${command[@]}" > "$log_file" 2>&1 || exit_code=$?

    # Extract results and append to CSV
    extract_results \
        "$csv_file" \
        "$log_file" \
        "$solver" \
        "$mode" \
        "$N" \
        "$ranks" \
        "$digits" \
        "$maxiter" \
        "$repetition" \
        "$exit_code"

    # Check recorded simulation status
    local status

    status="$(tail -n 1 "$csv_file")"
    status="${status##*,}"

    if [[ "$status" != "ok" ]]; then

        echo "WARNING: Simulation status: $status" >&2
        echo "         See $log_file" >&2

    fi

    # Continue sweeping even if an individual simulation fails
    return 0
}