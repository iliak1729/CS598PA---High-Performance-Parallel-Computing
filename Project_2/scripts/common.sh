#!/bin/bash

# ============================================================
# Initialize results directories
# ============================================================

initialize_results()
{
    mkdir -p "$RESULTS_DIR/raw"

    (
        flock -x 200 || exit 1

        if [[ ! -f "$RESULTS_DIR/skipped.csv" ]]; then
            echo "campaign,nx,ny,nz,px,py,pz,overlap,coarse,s,reason" \
                > "$RESULTS_DIR/skipped.csv"
        fi

        if [[ ! -f "$RESULTS_DIR/failed.csv" ]]; then
            echo "campaign,case,exit_code,raw_file" \
                > "$RESULTS_DIR/failed.csv"
        fi

    ) 200>"$RESULTS_DIR/.logs.lock"
}

# ============================================================
# Concurrent logging
# ============================================================

append_log()
{
    local logfile=$1
    local entry=$2

    (
        flock -x 200 || exit 1

        printf '%s\n' "$entry" >> "$logfile"

    ) 200>"$RESULTS_DIR/.logs.lock"
}

# ============================================================
# Balanced processor decomposition
# ============================================================

get_decomposition()
{
    local p=$1

    case "$p" in
        1)   echo "1 1 1" ;;
        2)   echo "2 1 1" ;;
        4)   echo "2 2 1" ;;
        8)   echo "2 2 2" ;;
        16)  echo "4 2 2" ;;
        32)  echo "4 4 2" ;;
        64)  echo "4 4 4" ;;
        128) echo "8 4 4" ;;
        256) echo "8 8 4" ;;
        512) echo "8 8 8" ;;

        *)
            echo "Unsupported processor count: $p" >&2
            return 1
            ;;
    esac
}

# ============================================================
# Configuration validation
# ============================================================

# ============================================================
# Check configuration feasibility
# ============================================================

valid_configuration()
{
    local nx=$1
    local ny=$2
    local nz=$3

    local px=$4
    local py=$5
    local pz=$6

    local coarse=$7
    local s=$8

    INVALID_REASON=""

    # ========================================================
    # Fine-grid decomposition
    # ========================================================

    if (( nx < px || ny < py || nz < pz )); then

        INVALID_REASON="Insufficient fine-grid unknowns"

        return 1

    fi

    # ========================================================
    # Fine-grid workload restriction
    # ========================================================

    local local_nx local_ny local_nz
    local local_unknowns

    local_nx=$(( (nx + px - 1) / px ))
    local_ny=$(( (ny + py - 1) / py ))
    local_nz=$(( (nz + pz - 1) / pz ))

    local_unknowns=$(( local_nx * local_ny * local_nz ))

    if (( local_unknowns > MAX_FINE_UNKNOWNS_PER_RANK )); then

        INVALID_REASON="Fine unknown limit per rank exceeded"

        return 1

    fi

    # ========================================================
    # No coarse correction
    # ========================================================

    if (( coarse == 0 )); then

        return 0

    fi

    # ========================================================
    # Coarsening factor
    # ========================================================

    if (( s < 2 )); then

        INVALID_REASON="Invalid coarsening factor"

        return 1

    fi

    # ========================================================
    # Coarse-grid alignment
    # ========================================================

    if (( (nx + 1) % (s * px) != 0 ||
          (ny + 1) % (s * py) != 0 ||
          (nz + 1) % (s * pz) != 0 )); then

        INVALID_REASON="Incompatible coarse-grid alignment"

        return 1

    fi

    # ========================================================
    # Coarse-grid dimensions
    # ========================================================

    local ncx ncy ncz
    local coarse_unknowns

    ncx=$(( (nx + 1) / s - 1 ))
    ncy=$(( (ny + 1) / s - 1 ))
    ncz=$(( (nz + 1) / s - 1 ))

    if (( ncx < px || ncy < py || ncz < pz )); then

        INVALID_REASON="Insufficient coarse-grid unknowns"

        return 1

    fi

    # ========================================================
    # Coarse-grid workload restriction
    # ========================================================

    coarse_unknowns=$(( ncx * ncy * ncz ))

    if (( coarse_unknowns > MAX_COARSE_UNKNOWNS )); then

        INVALID_REASON="Coarse unknown limit exceeded"

        return 1

    fi

    return 0
}

# ============================================================
# Record skipped configurations
# ============================================================

log_skipped()
{
    local campaign=$1
    local nx=$2
    local ny=$3
    local nz=$4

    local px=$5
    local py=$6
    local pz=$7

    local overlap=$8
    local coarse=$9
    local s=${10}
    local reason=${11}

    append_log \
        "$RESULTS_DIR/skipped.csv" \
        "$campaign,$nx,$ny,$nz,$px,$py,$pz,$overlap,$coarse,$s,$reason"

    printf "[SKIP] %s: %s\n" "$campaign" "$reason"
}

# ============================================================
# Execute a single simulation
# ============================================================

run_case()
{
    local campaign=$1

    local nx=$2
    local ny=$3
    local nz=$4

    local px=$5
    local py=$6
    local pz=$7

    local overlap=$8
    local coarse=$9
    local s=${10}

    local rhs=${11}
    local tol=${12}
    local maxit=${13}
    local repetition=${14}

    local p=$(( px * py * pz ))

    # Use one canonical coarsening factor when disabled
    if (( coarse == 0 )); then
        s=8
    fi

    # Validate configuration
    if ! valid_configuration \
        "$nx" "$ny" "$nz" \
        "$px" "$py" "$pz" \
        "$coarse" "$s"; then

        log_skipped \
            "$campaign" \
            "$nx" "$ny" "$nz" \
            "$px" "$py" "$pz" \
            "$overlap" "$coarse" "$s" \
            "$INVALID_REASON"

        return 0
    fi

    # Construct unique case identifier
    local case_name="N${nx}x${ny}x${nz}"
    case_name+="_P${px}x${py}x${pz}"
    case_name+="_O${overlap}_C${coarse}_S${s}"
    case_name+="_RHS${rhs}_T${tol}_M${maxit}"
    case_name+="_rep${repetition}"

    local raw_dir="$RESULTS_DIR/raw/$campaign"

    mkdir -p "$raw_dir"

    local raw_file="$raw_dir/${case_name}.out"

    # Resume completed simulations
    if (( RESUME == 1 )) &&
       [[ -f "${raw_file}.done" ]] &&
       [[ -f "$raw_file" ]]; then

        printf "[EXISTS] %s\n" "$case_name"

        return 0
    fi
    rm -f "${raw_file}.done"
    printf "[RUN] %s\n" "$case_name"

    local exit_code=0

    # Record the exact command and solver output
    {
        printf "Campaign: %s\n" "$campaign"
        printf "Repetition: %d\n" "$repetition"

        printf "Command: "
        printf "%q " \
            "$MPI_LAUNCHER" "${MPI_ARGS[@]}" \
            -n "$p" "$EXECUTABLE" \
            "$nx" "$ny" "$nz" \
            "$px" "$py" "$pz" \
            "$overlap" "$coarse" "$s" \
            "$rhs" "$tol" "$maxit"

        printf "\n\n"

        "$MPI_LAUNCHER" "${MPI_ARGS[@]}" \
            -n "$p" "$EXECUTABLE" \
            "$nx" "$ny" "$nz" \
            "$px" "$py" "$pz" \
            "$overlap" "$coarse" "$s" \
            "$rhs" "$tol" "$maxit" \
            < /dev/null || exit_code=$?

        printf "\nExit code: %d\n" "$exit_code"

    } > "$raw_file" 2>&1

    # Check execution result
    if (( exit_code != 0 )); then

        printf "[FAIL] %s (exit code %d)\n" \
            "$case_name" "$exit_code"

        append_log \
            "$RESULTS_DIR/failed.csv" \
            "$campaign,$case_name,$exit_code,$raw_file"

        return 0
    fi

    # Verify explicit numerical convergence
    if ! grep -Eq '^Converged:[[:space:]]+Yes' "$raw_file"; then

        printf "[FAIL] %s (convergence not confirmed)\n" \
            "$case_name"

        append_log \
            "$RESULTS_DIR/failed.csv" \
            "$campaign,$case_name,not_converged,$raw_file"

        return 0
    fi

    # Mark successfully completed case
    touch "${raw_file}.done"

    printf "[DONE] %s\n" "$case_name"

    return 0
}

# ============================================================
# Generate unique processor decomposition shapes
# ============================================================

get_all_decompositions()
{
    local p=$1
    local px py pz

    for ((pz = 1; pz <= p; ++pz)); do

        if (( p % pz != 0 )); then
            continue
        fi

        for ((py = pz; py <= p / pz; ++py)); do

            if (( p % (py * pz) != 0 )); then
                continue
            fi

            px=$(( p / (py * pz) ))

            if (( px < py )); then
                continue
            fi

            echo "$px $py $pz"

        done

    done
}