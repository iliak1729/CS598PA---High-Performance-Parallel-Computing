#!/bin/bash

# ============================================================
# Numerical validation campaign
# ============================================================

run_validation()
{
    local campaign="validation"

    printf "\n"
    printf "========================================\n"
    printf "Numerical Validation Campaign\n"
    printf "========================================\n"

    for n in "${VALIDATION_GRID_SIZES[@]}"; do

        for p in "${VALIDATION_PROCESS_COUNTS[@]}"; do

            local px py pz

            read -r px py pz <<< "$(get_decomposition "$p")"

            for overlap in 0 1; do

                # =================================================
                # Without coarse correction
                # =================================================

                run_case \
                    "$campaign" \
                    "$n" "$n" "$n" \
                    "$px" "$py" "$pz" \
                    "$overlap" 0 8 \
                    "$VALIDATION_RHS" \
                    "$VALIDATION_TOL" \
                    "$VALIDATION_MAXIT" \
                    1

                # =================================================
                # With coarse correction
                # =================================================

                for s in "${VALIDATION_COARSENING_FACTORS[@]}"; do

                    run_case \
                        "$campaign" \
                        "$n" "$n" "$n" \
                        "$px" "$py" "$pz" \
                        "$overlap" 1 "$s" \
                        "$VALIDATION_RHS" \
                        "$VALIDATION_TOL" \
                        "$VALIDATION_MAXIT" \
                        1

                done

            done

        done

    done
}