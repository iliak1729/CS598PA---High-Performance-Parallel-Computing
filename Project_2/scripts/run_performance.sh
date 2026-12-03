#!/bin/bash

# ============================================================
# Unified performance campaign
# ============================================================

run_performance()
{
    local campaign="performance"

    printf "\n"
    printf "========================================\n"
    printf "Unified Performance Campaign\n"
    printf "========================================\n"

    local n p px py pz
    local overlap coarse s rep

    # ========================================================
    # Grid resolution
    # ========================================================

    local -a ranks_for_grid

    for n in "${GRID_SIZES[@]}"; do

        read -r -a ranks_for_grid <<< "${PERFORMANCE_PROCESS_COUNTS[$n]}"

        for p in "${ranks_for_grid[@]}"; do

            read -r px py pz <<< "$(get_decomposition "$p")"

            printf "\n"
            printf -- "----------------------------------------\n"
            printf "Grid: %d x %d x %d\n" "$n" "$n" "$n"
            printf "Ranks: %d\n" "$p"
            printf "Decomposition: %d x %d x %d\n" \
                "$px" "$py" "$pz"
            printf -- "----------------------------------------\n"

            # ================================================
            # Overlap options
            # ================================================

            for overlap in "${OVERLAP_OPTIONS[@]}"; do

                # ============================================
                # Coarse correction options
                # ============================================

                for coarse in "${COARSE_OPTIONS[@]}"; do

                    if (( coarse == 0 )); then

                        # ====================================
                        # Without coarse correction
                        # ====================================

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

                        # ====================================
                        # With coarse correction
                        # ====================================

                        for s in "${COARSENING_FACTORS[@]}"; do

                            # Check feasibility once per configuration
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

                            # Run all repetitions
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

        done

    done
}