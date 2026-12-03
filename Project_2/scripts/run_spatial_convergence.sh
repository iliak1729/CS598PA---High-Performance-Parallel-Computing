#!/bin/bash

# ============================================================
# Spatial convergence campaign
# ============================================================

run_spatial_convergence()
{
    local campaign="spatial_convergence"

    printf "\n"
    printf "========================================\n"
    printf "Spatial Convergence Campaign\n"
    printf "========================================\n"

    local px py pz
    local n overlap s

    read -r px py pz <<< "$(get_decomposition "$CONVERGENCE_RANKS")"

    for n in "${CONVERGENCE_GRID_SIZES[@]}"; do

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

            for s in "${CONVERGENCE_COARSENING_FACTORS[@]}"; do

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
}