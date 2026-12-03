#!/bin/bash

# ============================================================
# Weak scaling campaign
# ============================================================

run_weak_scaling()
{
    local campaign="weak_scaling"

    printf "\n"
    printf "========================================\n"
    printf "Weak Scaling Campaign\n"
    printf "========================================\n"

    local p px py pz
    local nx ny nz
    local overlap coarse s rep

    local intervals="$WEAK_SCALING_LOCAL_INTERVALS"

    # ========================================================
    # Processor count
    # ========================================================

    for p in "${WEAK_SCALING_PROCESS_COUNTS[@]}"; do

        read -r px py pz <<< "$(get_decomposition "$p")"

        # ====================================================
        # Maintain approximately constant local grid size
        # ====================================================

        nx=$(( intervals * px - 1 ))
        ny=$(( intervals * py - 1 ))
        nz=$(( intervals * pz - 1 ))

        printf "\n"
        printf -- "----------------------------------------\n"
        printf "Global grid: %d x %d x %d\n" "$nx" "$ny" "$nz"
        printf "Ranks: %d\n" "$p"
        printf "Decomposition: %d x %d x %d\n" \
            "$px" "$py" "$pz"
        printf "Nominal local intervals: %d\n" "$intervals"
        printf -- "----------------------------------------\n"

        # ====================================================
        # Overlap options
        # ====================================================

        for overlap in "${OVERLAP_OPTIONS[@]}"; do

            # ================================================
            # Coarse correction options
            # ================================================

            for coarse in "${COARSE_OPTIONS[@]}"; do

                if (( coarse == 0 )); then

                    # ========================================
                    # Without coarse correction
                    # ========================================

                    for ((rep = 1; rep <= REPETITIONS; ++rep)); do

                        run_case \
                            "$campaign" \
                            "$nx" "$ny" "$nz" \
                            "$px" "$py" "$pz" \
                            "$overlap" 0 8 \
                            "$PERFORMANCE_RHS" \
                            "$PERFORMANCE_TOL" \
                            "$PERFORMANCE_MAXIT" \
                            "$rep"

                    done

                else

                    # ========================================
                    # With coarse correction
                    # ========================================

                    for s in "${WEAK_SCALING_COARSENING_FACTORS[@]}"; do

                        # Check feasibility before repetitions
                        if ! valid_configuration \
                            "$nx" "$ny" "$nz" \
                            "$px" "$py" "$pz" \
                            1 "$s"; then

                            log_skipped \
                                "$campaign" \
                                "$nx" "$ny" "$nz" \
                                "$px" "$py" "$pz" \
                                "$overlap" 1 "$s" \
                                "$INVALID_REASON"

                            continue
                        fi

                        # Run all repetitions
                        for ((rep = 1; rep <= REPETITIONS; ++rep)); do

                            run_case \
                                "$campaign" \
                                "$nx" "$ny" "$nz" \
                                "$px" "$py" "$pz" \
                                "$overlap" 1 "$s" \
                                "$PERFORMANCE_RHS" \
                                "$PERFORMANCE_TOL" \
                                "$PERFORMANCE_MAXIT" \
                                "$rep"

                        done

                    done

                fi

            done

        done

    done
}