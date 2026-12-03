#!/bin/bash

# ============================================================
# Processor decomposition sensitivity campaign
# ============================================================

run_decomposition()
{
    local campaign="decomposition"

    printf "\n"
    printf "========================================\n"
    printf "Processor Decomposition Campaign\n"
    printf "========================================\n"

    local n p px py pz
    local overlap coarse s rep

    # ========================================================
    # Grid resolution
    # ========================================================

    for n in "${DECOMPOSITION_GRID_SIZES[@]}"; do

        # ====================================================
        # Processor count
        # ====================================================

        for p in "${DECOMPOSITION_PROCESS_COUNTS[@]}"; do

            # ================================================
            # Processor decomposition
            # ================================================

            while read -r px py pz; do

                printf "\n"
                printf -- "----------------------------------------\n"
                printf "Grid: %d x %d x %d\n" "$n" "$n" "$n"
                printf "Ranks: %d\n" "$p"
                printf "Decomposition: %d x %d x %d\n" \
                    "$px" "$py" "$pz"
                printf -- "----------------------------------------\n"

                # ============================================
                # Overlap options
                # ============================================

                for overlap in "${OVERLAP_OPTIONS[@]}"; do

                    # ========================================
                    # Coarse correction options
                    # ========================================

                    for coarse in "${COARSE_OPTIONS[@]}"; do

                        if (( coarse == 0 )); then

                            # ================================
                            # Without coarse correction
                            # ================================

                            for ((rep = 1; rep <= REPETITIONS; ++rep)); do

                                run_case \
                                    "$campaign" \
                                    "$n" "$n" "$n" \
                                    "$px" "$py" "$pz" \
                                    "$overlap" 0 8 \
                                    "$PERFORMANCE_RHS" \
                                    "$PERFORMANCE_TOL" \
                                    "$PERFORMANCE_MAXIT" \
                                    "$rep"

                            done

                        else

                            # ================================
                            # With coarse correction
                            # ================================

                            for s in "${DECOMPOSITION_COARSENING_FACTORS[@]}"; do

                                if ! valid_configuration \
                                    "$n" "$n" "$n" \
                                    "$px" "$py" "$pz" \
                                    1 "$s"; then

                                    log_skipped \
                                        "$campaign" \
                                        "$n" "$n" "$n" \
                                        "$px" "$py" "$pz" \
                                        "$overlap" 1 "$s" \
                                        "$INVALID_REASON"

                                    continue
                                fi

                                for ((rep = 1; rep <= REPETITIONS; ++rep)); do

                                    run_case \
                                        "$campaign" \
                                        "$n" "$n" "$n" \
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

            done < <(get_all_decompositions "$p")

        done

    done
}