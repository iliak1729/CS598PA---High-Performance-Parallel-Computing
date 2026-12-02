import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
from pathlib import Path

# ============================================================
# Configuration
# ============================================================

USE_CLUSTER = True
SHOW_PLOTS = True

baseDirectory = Path("./Homework/HW5/")

if USE_CLUSTER:
    dataDirectory = baseDirectory / "results_cluster"
    figureDirectory = baseDirectory / "figures/cluster"
else:
    dataDirectory = baseDirectory / "results"
    figureDirectory = baseDirectory / "figures/local"

figureDirectory.mkdir(parents=True, exist_ok=True)

# ============================================================
# Numerical convergence
# ============================================================

PLOT_1 = True
PLOT_2 = True
PLOT_3 = True
PLOT_4 = True
PLOT_5 = True
PLOT_6 = True
PLOT_7 = True
PLOT_8 = True

# ============================================================
# Parallel numerical validation
# ============================================================

PLOT_9 = True
PLOT_10 = True
PLOT_11 = True
PLOT_12 = True

# ============================================================
# Computational performance
# ============================================================

PLOT_13 = True
PLOT_14 = True
PLOT_15 = True
PLOT_16 = True
PLOT_17 = True
PLOT_18 = True
PLOT_19 = True
PLOT_20 = True
PLOT_21 = True

# ============================================================
# Communication analysis
# ============================================================

PLOT_22 = True
PLOT_23 = True
PLOT_24 = True
PLOT_25 = True
PLOT_26 = True
PLOT_27 = True

# ============================================================
# Benchmark reliability
# ============================================================

PLOT_28 = True
PLOT_29 = True

# ============================================================
# Load Serial Jacobi Convergence Data
# ============================================================

jacobi_data = np.genfromtxt(
    dataDirectory / "jacobi_convergence.csv",
    delimiter=",",
    names=True,
    dtype=None,
    encoding="utf-8",
    ndmin=1
)

# Retain successful simulations
jacobi_data = jacobi_data[jacobi_data["status"] == "ok"]

# Extract arrays
jacobi_N = jacobi_data["N"]
jacobi_h = jacobi_data["h"]
jacobi_digits = jacobi_data["digits"]
jacobi_kappa = jacobi_data["kappa"]
jacobi_iterations = jacobi_data["iterations"]
jacobi_estimated_iterations = jacobi_data["estimated_iterations"]
jacobi_theoretical_iterations = jacobi_data["theoretical_iterations"]
jacobi_iteration_ratio = jacobi_data["iteration_ratio"]

jacobi_relative_residual = jacobi_data["relative_residual"]
jacobi_algebraic_error = jacobi_data["algebraic_error_bound"]
jacobi_rms_error = jacobi_data["rms_error"]

jacobi_tolerance = jacobi_data["tolerance"]
jacobi_time = jacobi_data["time_total"]
jacobi_gflops = jacobi_data["gflops"]

# ============================================================
# Load JPCG Convergence Data
# ============================================================

jpcg_data = np.genfromtxt(
    dataDirectory / "jpcg_convergence.csv",
    delimiter=",",
    names=True,
    dtype=None,
    encoding="utf-8",
    ndmin=1
)

# Retain successful simulations
jpcg_data = jpcg_data[jpcg_data["status"] == "ok"]

# Extract arrays
jpcg_N = jpcg_data["N"]
jpcg_h = jpcg_data["h"]
jpcg_ranks = jpcg_data["ranks"]
jpcg_digits = jpcg_data["digits"]
jpcg_kappa = jpcg_data["kappa"]
jpcg_sqrt_kappa = jpcg_data["sqrt_kappa"]

jpcg_iterations = jpcg_data["iterations"]
jpcg_estimated_iterations = jpcg_data["estimated_iterations"]
jpcg_theoretical_iterations = jpcg_data["theoretical_iterations"]
jpcg_iteration_ratio = jpcg_data["iteration_ratio"]

jpcg_relative_residual = jpcg_data["relative_residual"]
jpcg_algebraic_error = jpcg_data["algebraic_error_bound"]
jpcg_rms_error = jpcg_data["rms_error"]

jpcg_tolerance = jpcg_data["tolerance"]
jpcg_time = jpcg_data["time_total"]
jpcg_gflops = jpcg_data["gflops"]
jpcg_residual_checks = jpcg_data["residual_checks"]

# ============================================================
# Load Parallel Validation Data
# ============================================================

validation_data = np.genfromtxt(
    dataDirectory / "parallel_validation.csv",
    delimiter=",",
    names=True,
    dtype=None,
    encoding="utf-8",
    ndmin=1
)

# Retain successful simulations
validation_data = validation_data[
    validation_data["status"] == "ok"
]

# Extract arrays
validation_solver = validation_data["solver"]
validation_N = validation_data["N"]
validation_h = validation_data["h"]
validation_ranks = validation_data["ranks"]
validation_px = validation_data["px"]
validation_py = validation_data["py"]

validation_digits = validation_data["digits"]
validation_tolerance = validation_data["tolerance"]

validation_iterations = validation_data["iterations"]
validation_relative_residual = validation_data["relative_residual"]
validation_algebraic_error = validation_data["algebraic_error_bound"]
validation_rms_error = validation_data["rms_error"]

validation_time = validation_data["time_total"]
validation_gflops = validation_data["gflops"]

# ============================================================
# Load Spatial Convergence Data
# ============================================================

spatial_data = np.genfromtxt(
    dataDirectory / "spatial_convergence.csv",
    delimiter=",",
    names=True,
    dtype=None,
    encoding="utf-8",
    ndmin=1
)

# Retain successful simulations
spatial_data = spatial_data[spatial_data["status"] == "ok"]

# Extract arrays
spatial_N = spatial_data["N"]
spatial_h = spatial_data["h"]
spatial_ranks = spatial_data["ranks"]

spatial_digits = spatial_data["digits"]
spatial_tolerance = spatial_data["tolerance"]

spatial_iterations = spatial_data["iterations"]
spatial_relative_residual = spatial_data["relative_residual"]
spatial_algebraic_error = spatial_data["algebraic_error_bound"]
spatial_rms_error = spatial_data["rms_error"]

spatial_time = spatial_data["time_total"]
spatial_residual_checks = spatial_data["residual_checks"]

# ============================================================
# Load Parallel Performance Data
# ============================================================

performance_data = np.genfromtxt(
    dataDirectory / "parallel_performance.csv",
    delimiter=",",
    names=True,
    dtype=None,
    encoding="utf-8",
    ndmin=1
)

# Retain successful simulations
performance_data = performance_data[
    performance_data["status"] == "ok"
]

# Extract problem information
performance_solver = performance_data["solver"]
performance_N = performance_data["N"]
performance_n = performance_data["n"]
performance_n_interior = performance_data["n_interior"]
performance_h = performance_data["h"]

# Extract processor information
performance_ranks = performance_data["ranks"]
performance_px = performance_data["px"]
performance_py = performance_data["py"]
performance_points_per_rank = performance_data["points_per_rank"]

# Extract benchmark information
performance_iterations = performance_data["iterations"]
performance_repetition = performance_data["repetition"]

# Extract performance information
performance_time = performance_data["time_total"]
performance_flops_per_iter = performance_data["flops_per_iter"]
performance_total_flops = performance_data["total_flops"]
performance_gflops = performance_data["gflops"]

# Extract communication counters
performance_halo_calls = performance_data["halo_calls"]
performance_sum_calls = performance_data["sum_calls"]
performance_max_calls = performance_data["max_calls"]

# Extract communication times
performance_time_avg = performance_data["time_avg"]
performance_time_halo = performance_data["time_halo"]
performance_time_sum = performance_data["time_sum"]
performance_time_max = performance_data["time_max"]
performance_time_other = performance_data["time_other"]

# Extract communication percentages
performance_halo_pct = performance_data["halo_pct"]
performance_sum_pct = performance_data["sum_pct"]
performance_max_pct = performance_data["max_pct"]
performance_other_pct = performance_data["other_pct"]

# ============================================================
# Data loading summary
# ============================================================

print("============================================")
print("          SIMULATION DATA LOADED")
print("============================================")

print(f"Jacobi convergence cases:   {len(jacobi_data)}")
print(f"JPCG convergence cases:     {len(jpcg_data)}")
print(f"Parallel validation cases:  {len(validation_data)}")
print(f"Spatial convergence cases:  {len(spatial_data)}")
print(f"Performance cases:          {len(performance_data)}")

print("============================================")


# ============================================================
# Plot 1: Jacobi - Iteration Scaling
# Actual Iterations vs d*kappa
# ============================================================

if PLOT_1:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    d_unique = np.sort(np.unique(jacobi_digits))

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(d_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over requested accuracy
    # --------------------------------------------------------

    for i, d in enumerate(d_unique):

        mask_d = (jacobi_digits == d)

        # Calculate theoretical iteration estimate
        x_values = d * jacobi_kappa[mask_d]

        # Extract actual iteration counts
        y_values = jacobi_iterations[mask_d]

        # Sort by horizontal axis
        order = np.argsort(x_values)

        x_values = x_values[order]
        y_values = y_values[order]

        # Plot curve for requested accuracy
        ax.plot(
            x_values,
            y_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$d={d}$"
        )

    # --------------------------------------------------------
    # Theoretical iteration scaling
    # --------------------------------------------------------

    x_min = np.min(jacobi_digits * jacobi_kappa)
    x_max = np.max(jacobi_digits * jacobi_kappa)

    x_reference = np.geomspace(x_min, x_max, 100)

    ax.plot(
        x_reference,
        x_reference,
        color="black",
        linestyle="--",
        linewidth=2,
        label=r"$k=d\kappa$"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"$d\kappa$")
    ax.set_ylabel(r"Number of Iterations, $k$")

    ax.set_title("Jacobi: Iteration Scaling")

    ax.set_xscale("log")
    ax.set_yscale("log")

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(title="Requested Accuracy")

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_1_Jacobi_Iteration_Scaling"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )
    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 2: JPCG - Iteration Scaling
# Actual Iterations vs d*sqrt(kappa)
# ============================================================

if PLOT_2:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    d_unique = np.sort(np.unique(jpcg_digits))

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(d_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over requested accuracy
    # --------------------------------------------------------

    for i, d in enumerate(d_unique):

        mask_d = (jpcg_digits == d)

        # Calculate theoretical iteration estimate
        x_values = d * jpcg_sqrt_kappa[mask_d]

        # Extract actual iteration counts
        y_values = jpcg_iterations[mask_d]

        # Sort by horizontal axis
        order = np.argsort(x_values)

        x_values = x_values[order]
        y_values = y_values[order]

        # Plot curve for requested accuracy
        ax.plot(
            x_values,
            y_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$d={d}$"
        )

    # --------------------------------------------------------
    # Theoretical iteration scaling
    # --------------------------------------------------------

    x_min = np.min(jpcg_digits * jpcg_sqrt_kappa)
    x_max = np.max(jpcg_digits * jpcg_sqrt_kappa)

    x_reference = np.geomspace(x_min, x_max, 100)

    ax.plot(
        x_reference,
        x_reference,
        color="black",
        linestyle="--",
        linewidth=2,
        label=r"$k=d\sqrt{\kappa}$"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"$d\sqrt{\kappa}$")
    ax.set_ylabel(r"Number of Iterations, $k$")

    ax.set_title("JPCG: Iteration Scaling")

    ax.set_xscale("log")
    ax.set_yscale("log")

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(title="Requested Accuracy")

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_2_JPCG_Iteration_Scaling"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 3: Jacobi - Normalized Iteration Count
# k/(d*kappa) vs N
# ============================================================

if PLOT_3:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    d_unique = np.sort(np.unique(jacobi_digits))

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(d_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over requested accuracy
    # --------------------------------------------------------

    for i, d in enumerate(d_unique):

        mask_d = (jacobi_digits == d)

        # Extract grid resolutions
        x_values = jacobi_N[mask_d]

        # Calculate normalized iteration counts
        y_values = (
            jacobi_iterations[mask_d] /
            (d * jacobi_kappa[mask_d])
        )

        # Sort by grid resolution
        order = np.argsort(x_values)

        x_values = x_values[order]
        y_values = y_values[order]

        # Plot curve for requested accuracy
        ax.plot(
            x_values,
            y_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$d={d}$"
        )

    # --------------------------------------------------------
    # Theoretical reference
    # --------------------------------------------------------

    ax.axhline(
        1.0,
        color="black",
        linestyle="--",
        linewidth=2,
        label=r"$k=d\kappa$"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Grid Resolution, $N$")
    ax.set_ylabel(r"$k/(d\kappa)$")

    ax.set_title("Jacobi: Normalized Iteration Count")

    ax.set_xscale("log", base=2)

    N_all = np.sort(np.unique(jacobi_N))
    ax.set_xticks(N_all)
    ax.set_xticklabels(N_all)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(title="Requested Accuracy")

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_3_Jacobi_Normalized_Iterations"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 4: JPCG - Normalized Iteration Count
# k/(d*sqrt(kappa)) vs N
# ============================================================

if PLOT_4:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    d_unique = np.sort(np.unique(jpcg_digits))

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(d_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over requested accuracy
    # --------------------------------------------------------

    for i, d in enumerate(d_unique):

        mask_d = (jpcg_digits == d)

        # Extract grid resolutions
        x_values = jpcg_N[mask_d]

        # Calculate normalized iteration counts
        y_values = (
            jpcg_iterations[mask_d] /
            (d * jpcg_sqrt_kappa[mask_d])
        )

        # Sort by grid resolution
        order = np.argsort(x_values)

        x_values = x_values[order]
        y_values = y_values[order]

        # Plot curve for requested accuracy
        ax.plot(
            x_values,
            y_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$d={d}$"
        )

    # --------------------------------------------------------
    # Theoretical reference
    # --------------------------------------------------------

    ax.axhline(
        1.0,
        color="black",
        linestyle="--",
        linewidth=2,
        label=r"$k=d\sqrt{\kappa}$"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Grid Resolution, $N$")
    ax.set_ylabel(r"$k/(d\sqrt{\kappa})$")

    ax.set_title("JPCG: Normalized Iteration Count")

    ax.set_xscale("log", base=2)

    N_all = np.sort(np.unique(jpcg_N))
    ax.set_xticks(N_all)
    ax.set_xticklabels(N_all)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(title="Requested Accuracy")

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_4_JPCG_Normalized_Iterations"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)
# ============================================================
# Plot 5: Jacobi vs JPCG - Iteration Count Comparison
# ============================================================

if PLOT_5:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    d_plot = 6

    colors = plt.cm.viridis(
        np.linspace(0, 0.8, 2)
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Extract Jacobi data
    # --------------------------------------------------------

    mask_jacobi = (jacobi_digits == d_plot)

    N_jacobi = jacobi_N[mask_jacobi]
    k_jacobi = jacobi_iterations[mask_jacobi]

    order = np.argsort(N_jacobi)

    N_jacobi = N_jacobi[order]
    k_jacobi = k_jacobi[order]

    # --------------------------------------------------------
    # Extract JPCG data
    # --------------------------------------------------------

    mask_jpcg = (jpcg_digits == d_plot)

    N_jpcg = jpcg_N[mask_jpcg]
    k_jpcg = jpcg_iterations[mask_jpcg]

    order = np.argsort(N_jpcg)

    N_jpcg = N_jpcg[order]
    k_jpcg = k_jpcg[order]

    # --------------------------------------------------------
    # Plot Jacobi iteration counts
    # --------------------------------------------------------

    ax.plot(
        N_jacobi,
        k_jacobi,
        marker="o",
        linestyle="-",
        linewidth=2,
        markersize=6,
        color=colors[0],
        label="Jacobi"
    )

    # --------------------------------------------------------
    # Plot JPCG iteration counts
    # --------------------------------------------------------

    ax.plot(
        N_jpcg,
        k_jpcg,
        marker="s",
        linestyle="-",
        linewidth=2,
        markersize=6,
        color=colors[1],
        label="JPCG"
    )

    # --------------------------------------------------------
    # Jacobi theoretical scaling: O(N^2)
    # --------------------------------------------------------

    N_ref = N_jacobi[0]
    k_ref = k_jacobi[0]

    jacobi_reference = k_ref * (N_jacobi / N_ref)**2

    ax.plot(
        N_jacobi,
        jacobi_reference,
        color="black",
        linestyle="--",
        linewidth=2,
        label=r"$O(N^2)$"
    )

    # --------------------------------------------------------
    # JPCG theoretical scaling: O(N)
    # --------------------------------------------------------

    N_ref = N_jpcg[0]
    k_ref = k_jpcg[0]

    jpcg_reference = k_ref * (N_jpcg / N_ref)

    ax.plot(
        N_jpcg,
        jpcg_reference,
        color="black",
        linestyle=":",
        linewidth=2,
        label=r"$O(N)$"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Grid Resolution, $N$")
    ax.set_ylabel(r"Number of Iterations, $k$")

    ax.set_title(
        rf"Jacobi vs. JPCG: Iteration Count Comparison ($d={d_plot}$)"
    )

    ax.set_xscale("log", base=2)
    ax.set_yscale("log")

    N_all = np.union1d(N_jacobi, N_jpcg)

    ax.set_xticks(N_all)
    ax.set_xticklabels(N_all)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend()

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_5_Iteration_Comparison"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)
# ============================================================
# Plot 6: Algebraic Accuracy Verification
# Algebraic Error Bound vs Requested Tolerance
# ============================================================

if PLOT_6:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    colors = plt.cm.viridis(
        np.linspace(0, 0.8, 2)
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Filter valid Jacobi data
    # --------------------------------------------------------

    mask_jacobi = (
        np.isfinite(jacobi_algebraic_error) &
        (jacobi_algebraic_error > 0) &
        (jacobi_tolerance > 0)
    )

    tolerance_jacobi = jacobi_tolerance[mask_jacobi]
    error_jacobi = jacobi_algebraic_error[mask_jacobi]

    # --------------------------------------------------------
    # Filter valid JPCG data
    # --------------------------------------------------------

    mask_jpcg = (
        np.isfinite(jpcg_algebraic_error) &
        (jpcg_algebraic_error > 0) &
        (jpcg_tolerance > 0)
    )

    tolerance_jpcg = jpcg_tolerance[mask_jpcg]
    error_jpcg = jpcg_algebraic_error[mask_jpcg]

    # --------------------------------------------------------
    # Plot Jacobi algebraic error bounds
    # --------------------------------------------------------

    ax.scatter(
        tolerance_jacobi,
        error_jacobi,
        marker="o",
        s=65,
        alpha=0.8,
        facecolors="none",
        edgecolors=colors[0],
        linewidths=1.5,
        label="Jacobi"
    )

    # --------------------------------------------------------
    # Plot JPCG algebraic error bounds
    # --------------------------------------------------------

    ax.scatter(
        tolerance_jpcg,
        error_jpcg,
        marker="s",
        s=65,
        alpha=0.8,
        facecolors="none",
        edgecolors=colors[1],
        linewidths=1.5,
        label="JPCG"
    )

    # --------------------------------------------------------
    # Requested accuracy reference
    # --------------------------------------------------------

    tolerance_all = np.union1d(
        tolerance_jacobi,
        tolerance_jpcg
    )

    x_min = np.min(tolerance_all)
    x_max = np.max(tolerance_all)

    x_reference = np.geomspace(
        x_min,
        x_max,
        100
    )

    ax.plot(
        x_reference,
        x_reference,
        color="black",
        linestyle="--",
        linewidth=2,
        label=r"$E_{\mathrm{alg,bound}}=10^{-d}$"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Requested Algebraic Tolerance, $10^{-d}$")

    ax.set_ylabel(
        r"Relative Algebraic Error Bound, $E_{\mathrm{alg,bound}}$"
    )

    ax.set_title("Jacobi vs. JPCG: Algebraic Accuracy Verification")

    ax.set_xscale("log")
    ax.set_yscale("log")

    ax.set_xticks(tolerance_all)

    ax.set_xticklabels([
        rf"$10^{{{int(np.round(np.log10(tol)))}}}$"
        for tol in tolerance_all
    ])

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend()

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_6_Algebraic_Accuracy"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

    # --------------------------------------------------------
    # Print algebraic accuracy verification
    # --------------------------------------------------------

    jacobi_accuracy_ratio = (
        error_jacobi / tolerance_jacobi
    )

    jpcg_accuracy_ratio = (
        error_jpcg / tolerance_jpcg
    )

    print("============================================")
    print("       ALGEBRAIC ACCURACY VERIFICATION")
    print("============================================")

    print(
        f"Jacobi maximum error/tolerance: "
        f"{np.max(jacobi_accuracy_ratio):.6e}"
    )

    print(
        f"JPCG maximum error/tolerance:   "
        f"{np.max(jpcg_accuracy_ratio):.6e}"
    )

    print(
        f"Jacobi tolerance violations:   "
        f"{np.sum(jacobi_accuracy_ratio > 1.0)}"
    )

    print(
        f"JPCG tolerance violations:     "
        f"{np.sum(jpcg_accuracy_ratio > 1.0)}"
    )

    print("============================================")

# ============================================================
# Plot 7: Spatial Convergence
# RMS Error vs Grid Spacing
# ============================================================

if PLOT_7:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    colors = plt.cm.viridis(
        np.linspace(0, 0.8, 2)
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Extract spatial convergence data
    # --------------------------------------------------------

    h_values = spatial_h.copy()
    error_values = spatial_rms_error.copy()

    # Sort from coarse to fine resolution
    order = np.argsort(h_values)[::-1]

    h_values = h_values[order]
    error_values = error_values[order]

    # --------------------------------------------------------
    # Plot numerical results
    # --------------------------------------------------------

    ax.plot(
        h_values,
        error_values,
        marker="o",
        linestyle="-",
        linewidth=2,
        markersize=6,
        color=colors[0],
        label="Numerical Results"
    )

    # --------------------------------------------------------
    # Second-order convergence reference
    # --------------------------------------------------------

    h_ref = h_values[0]
    error_ref = error_values[0]

    second_order = error_ref * (h_values / h_ref)**2

    ax.plot(
        h_values,
        second_order,
        color="black",
        linestyle="--",
        linewidth=2,
        label=r"$O(h^2)$"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Grid Spacing, $h$")
    ax.set_ylabel(r"RMS Error")

    ax.set_title("Spatial Convergence")

    ax.set_xscale("log", base=2)
    ax.set_yscale("log")

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend()

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_7_Spatial_Convergence"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

    # --------------------------------------------------------
    # Calculate global observed convergence order
    # --------------------------------------------------------

    slope, intercept = np.polyfit(
        np.log(h_values),
        np.log(error_values),
        1
    )

    print("============================================")
    print("          SPATIAL CONVERGENCE")
    print("============================================")

    print(f"Observed convergence order: {slope:.6f}")
    print(f"Error coefficient:          {np.exp(intercept):.6e}")

    print("============================================")

# ============================================================
# Plot 8: Observed Spatial Convergence Order
# Convergence Order vs Grid Resolution
# ============================================================

if PLOT_8:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    colors = plt.cm.viridis(
        np.linspace(0, 0.8, 2)
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Extract spatial convergence data
    # --------------------------------------------------------

    N_values = spatial_N.copy()
    h_values = spatial_h.copy()
    error_values = spatial_rms_error.copy()

    # Sort from coarse to fine resolution
    order = np.argsort(N_values)

    N_values = N_values[order]
    h_values = h_values[order]
    error_values = error_values[order]

    # --------------------------------------------------------
    # Calculate observed convergence orders
    # --------------------------------------------------------

    convergence_order = (
        np.log(error_values[:-1] / error_values[1:]) /
        np.log(h_values[:-1] / h_values[1:])
    )

    # Associate each convergence order with the finer grid
    N_order = N_values[1:]

    # --------------------------------------------------------
    # Plot observed convergence order
    # --------------------------------------------------------

    ax.plot(
        N_order,
        convergence_order,
        marker="o",
        linestyle="-",
        linewidth=2,
        markersize=6,
        color=colors[0],
        label="Observed Convergence Order"
    )

    # --------------------------------------------------------
    # Theoretical second-order reference
    # --------------------------------------------------------

    ax.axhline(
        2.0,
        color="black",
        linestyle="--",
        linewidth=2,
        label="Second-Order Convergence"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Grid Resolution, $N$")
    ax.set_ylabel(r"Observed Convergence Order, $p$")

    ax.set_title("Observed Spatial Convergence Order")

    ax.set_xscale("log", base=2)

    ax.set_xticks(N_order)
    ax.set_xticklabels(N_order)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend()

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_8_Spatial_Convergence_Order"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

    # --------------------------------------------------------
    # Print observed convergence orders
    # --------------------------------------------------------

    print("================================================")
    print("        OBSERVED SPATIAL CONVERGENCE ORDER")
    print("================================================")

    print(f"{'Coarse N':>10} {'Fine N':>10} {'Order':>15}")

    print("------------------------------------------------")

    for i in range(len(convergence_order)):

        print(
            f"{N_values[i]:>10d} "
            f"{N_values[i+1]:>10d} "
            f"{convergence_order[i]:>15.6f}"
        )

    print("================================================")

    print(
        f"Mean convergence order:  "
        f"{np.mean(convergence_order):.6f}"
    )

    print(
        f"Final convergence order: "
        f"{convergence_order[-1]:.6f}"
    )

    print("================================================")

# ============================================================
# Plot 9: Parallel Validation - Processor Independence
# Iteration Count vs MPI Ranks
# ============================================================

if PLOT_9:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    N_unique = np.sort(np.unique(validation_N))

    colors = plt.cm.viridis(
        np.linspace(0, 0.8, len(N_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    solvers = ["par_jacobi", "par_jpcg"]
    solver_labels = ["Jacobi", "JPCG"]

    markers = ["o", "s"]
    linestyles = ["-", "--"]

    # --------------------------------------------------------
    # Loop over grid resolutions and solvers
    # --------------------------------------------------------

    for i, N in enumerate(N_unique):

        for j, solver in enumerate(solvers):

            mask = (
                (validation_N == N) &
                (validation_solver == solver)
            )

            if not np.any(mask):
                continue

            # Extract MPI rank counts and iteration counts
            x_values = validation_ranks[mask]
            y_values = validation_iterations[mask]

            # Sort by MPI rank count
            order = np.argsort(x_values)

            x_values = x_values[order]
            y_values = y_values[order]

            # Plot numerical results
            ax.plot(
                x_values,
                y_values,
                marker=markers[j],
                linestyle=linestyles[j],
                linewidth=2,
                markersize=6,
                color=colors[i],
                label=rf"{solver_labels[j]}, $N={N}$"
            )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Number of MPI Ranks, $P$")
    ax.set_ylabel(r"Number of Iterations, $k$")

    ax.set_title("Parallel Validation: Iteration Count")

    ax.set_xscale("log", base=2)
    ax.set_yscale("log")

    P_all = np.sort(np.unique(validation_ranks))

    ax.set_xticks(P_all)
    ax.set_xticklabels(P_all)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend()

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_9_Parallel_Iteration_Validation"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 10: Parallel Validation - Processor Independence
# RMS Error vs MPI Ranks
# ============================================================

if PLOT_10:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    N_unique = np.sort(np.unique(validation_N))

    colors = plt.cm.viridis(
        np.linspace(0, 0.8, len(N_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    solvers = ["par_jacobi", "par_jpcg"]
    solver_labels = ["Jacobi", "JPCG"]

    markers = ["o", "s"]
    linestyles = ["-", "--"]

    # --------------------------------------------------------
    # Loop over grid resolutions and solvers
    # --------------------------------------------------------

    for i, N in enumerate(N_unique):

        for j, solver in enumerate(solvers):

            mask = (
                (validation_N == N) &
                (validation_solver == solver)
            )

            if not np.any(mask):
                continue

            # Extract MPI rank counts and RMS errors
            x_values = validation_ranks[mask]
            y_values = validation_rms_error[mask]

            # Sort by MPI rank count
            order = np.argsort(x_values)

            x_values = x_values[order]
            y_values = y_values[order]

            # Plot numerical results
            ax.plot(
                x_values,
                y_values,
                marker=markers[j],
                linestyle=linestyles[j],
                linewidth=2,
                markersize=6,
                color=colors[i],
                label=rf"{solver_labels[j]}, $N={N}$"
            )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Number of MPI Ranks, $P$")
    ax.set_ylabel(r"RMS Error")

    ax.set_title("Parallel Validation: RMS Error")

    ax.set_xscale("log", base=2)
    ax.set_yscale("log")

    P_all = np.sort(np.unique(validation_ranks))

    ax.set_xticks(P_all)
    ax.set_xticklabels(P_all)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend()

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_10_Parallel_RMS_Validation"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

    # --------------------------------------------------------
    # Quantify processor independence
    # --------------------------------------------------------

    print("====================================================")
    print("          PARALLEL NUMERICAL VALIDATION")
    print("====================================================")

    print(
        f"{'Solver':>10} "
        f"{'N':>6} "
        f"{'Delta k':>10} "
        f"{'Max Rel. Error Diff.':>22}"
    )

    print("----------------------------------------------------")

    for N in N_unique:

        for j, solver in enumerate(solvers):

            mask = (
                (validation_N == N) &
                (validation_solver == solver)
            )

            mask_serial = (
                mask &
                (validation_ranks == 1)
            )

            if not np.any(mask_serial):
                continue

            # Single-rank reference values
            k_ref = validation_iterations[mask_serial][0]
            error_ref = validation_rms_error[mask_serial][0]

            # Maximum deviation in iteration count
            delta_k = np.max(
                np.abs(
                    validation_iterations[mask] - k_ref
                )
            )

            # Maximum relative deviation in RMS error
            if error_ref > 0:

                delta_error = np.max(
                    np.abs(
                        validation_rms_error[mask] - error_ref
                    ) / error_ref
                )

            else:

                delta_error = np.nan

            print(
                f"{solver_labels[j]:>10} "
                f"{N:>6d} "
                f"{delta_k:>10.0f} "
                f"{delta_error:>22.6e}"
            )

    print("====================================================")

# ============================================================
# Plot 11: Parallel Validation - Time-to-Solution
# Solver Time vs MPI Ranks
# ============================================================

if PLOT_11:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    N_unique = np.sort(np.unique(validation_N))

    colors = plt.cm.viridis(
        np.linspace(0, 0.8, len(N_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    solvers = ["par_jacobi", "par_jpcg"]
    solver_labels = ["Jacobi", "JPCG"]

    markers = ["o", "s"]
    linestyles = ["-", "--"]

    # --------------------------------------------------------
    # Loop over grid resolutions and solvers
    # --------------------------------------------------------

    for i, N in enumerate(N_unique):

        for j, solver in enumerate(solvers):

            mask = (
                (validation_N == N) &
                (validation_solver == solver) &
                np.isfinite(validation_time) &
                (validation_time > 0)
            )

            if not np.any(mask):
                continue

            # Extract MPI rank counts and solver times
            x_values = validation_ranks[mask]
            y_values = validation_time[mask]

            # Sort by MPI rank count
            order = np.argsort(x_values)

            x_values = x_values[order]
            y_values = y_values[order]

            # Plot numerical results
            ax.plot(
                x_values,
                y_values,
                marker=markers[j],
                linestyle=linestyles[j],
                linewidth=2,
                markersize=6,
                color=colors[i],
                label=rf"{solver_labels[j]}, $N={N}$"
            )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Number of MPI Ranks, $P$")
    ax.set_ylabel(r"Time-to-Solution (s)")

    ax.set_title("Jacobi vs. JPCG: Time-to-Solution")

    ax.set_xscale("log", base=2)
    ax.set_yscale("log")

    P_all = np.sort(np.unique(validation_ranks))

    ax.set_xticks(P_all)
    ax.set_xticklabels(P_all)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend()

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_11_Time_to_Solution"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 12: Jacobi vs JPCG - Algorithmic Speedup
# Time-to-Solution Ratio vs MPI Ranks
# ============================================================

if PLOT_12:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    N_unique = np.sort(np.unique(validation_N))

    colors = plt.cm.viridis(
        np.linspace(0, 0.8, len(N_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    d_plot = 6

    # --------------------------------------------------------
    # Loop over grid resolutions
    # --------------------------------------------------------

    for i, N in enumerate(N_unique):

        # Select the requested grid resolution and accuracy
        mask_N = (
            (validation_N == N) &
            (validation_digits == d_plot) &
            np.isfinite(validation_time) &
            (validation_time > 0)
        )

        # Identify available MPI rank counts
        ranks_jacobi = validation_ranks[
            mask_N &
            (validation_solver == "par_jacobi")
        ]

        ranks_jpcg = validation_ranks[
            mask_N &
            (validation_solver == "par_jpcg")
        ]

        # Retain rank counts available for both solvers
        P_unique = np.intersect1d(
            ranks_jacobi,
            ranks_jpcg
        )

        x_values = []
        speedup_values = []

        # ----------------------------------------------------
        # Calculate algorithmic speedup
        # ----------------------------------------------------

        for P in P_unique:

            mask_jacobi = (
                mask_N &
                (validation_ranks == P) &
                (validation_solver == "par_jacobi")
            )

            mask_jpcg = (
                mask_N &
                (validation_ranks == P) &
                (validation_solver == "par_jpcg")
            )

            # Extract solver times
            T_jacobi = np.median(
                validation_time[mask_jacobi]
            )

            T_jpcg = np.median(
                validation_time[mask_jpcg]
            )

            # Calculate algorithmic speedup
            speedup = T_jacobi / T_jpcg

            x_values.append(P)
            speedup_values.append(speedup)

        if len(x_values) == 0:
            continue

        # Convert to NumPy arrays
        x_values = np.array(x_values)
        speedup_values = np.array(speedup_values)

        # Sort by MPI rank count
        order = np.argsort(x_values)

        x_values = x_values[order]
        speedup_values = speedup_values[order]

        # Plot algorithmic speedup
        ax.plot(
            x_values,
            speedup_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$N={N}$"
        )

        # Print maximum algorithmic speedup
        max_idx = np.argmax(speedup_values)

        print(
            f"N={N:4d}: "
            f"Maximum JPCG speedup = "
            f"{speedup_values[max_idx]:.4f}x "
            f"at P={x_values[max_idx]}"
        )

    # --------------------------------------------------------
    # Equal performance reference
    # --------------------------------------------------------

    ax.axhline(
        1.0,
        color="black",
        linestyle="--",
        linewidth=2,
        label="Equal Performance"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Number of MPI Ranks, $P$")

    ax.set_ylabel(
        r"Algorithmic Speedup, "
        r"$T_{\mathrm{Jacobi}}/T_{\mathrm{JPCG}}$"
    )

    ax.set_title(
        rf"JPCG Algorithmic Speedup ($d={d_plot}$)"
    )

    ax.set_xscale("log", base=2)
    ax.set_yscale("log")

    P_all = np.sort(np.unique(validation_ranks))

    ax.set_xticks(P_all)
    ax.set_xticklabels(P_all)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(title="Grid Resolution")

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_12_Algorithmic_Speedup"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 13: Jacobi - Computational Performance
# GFLOPS vs Grid Resolution
# ============================================================

if PLOT_13:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    mask_solver = (
        (performance_solver == "par_jacobi") &
        np.isfinite(performance_time) &
        np.isfinite(performance_total_flops) &
        (performance_time > 0) &
        (performance_total_flops > 0)
    )

    P_unique = np.sort(
        np.unique(performance_ranks[mask_solver])
    )

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(P_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    max_gflops = -np.inf
    max_N = None
    max_P = None

    # --------------------------------------------------------
    # Loop over MPI rank counts
    # --------------------------------------------------------

    for i, P in enumerate(P_unique):

        mask_P = (
            mask_solver &
            (performance_ranks == P)
        )

        N_unique = np.sort(
            np.unique(performance_N[mask_P])
        )

        x_values = []
        gflops_values = []

        # ----------------------------------------------------
        # Loop over grid resolutions
        # ----------------------------------------------------

        for N in N_unique:

            mask = (
                mask_P &
                (performance_N == N)
            )

            # Median execution time across repetitions
            Tp = np.median(
                performance_time[mask]
            )

            # Total floating-point operations
            total_flops = np.median(
                performance_total_flops[mask]
            )

            # Calculate computational performance
            gflops = total_flops / (1e9 * Tp)

            x_values.append(N)
            gflops_values.append(gflops)

            # Track maximum computational performance
            if gflops > max_gflops:

                max_gflops = gflops
                max_N = N
                max_P = P

        # ----------------------------------------------------
        # Plot curve for this MPI rank count
        # ----------------------------------------------------

        ax.plot(
            x_values,
            gflops_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$P={P}$"
        )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Grid Resolution, $N$")
    ax.set_ylabel("Computational Performance (GFLOPS)")

    ax.set_title("Jacobi: Computational Performance")

    ax.set_xscale("log", base=2)

    N_all = np.sort(
        np.unique(performance_N[mask_solver])
    )

    ax.set_xticks(N_all)
    ax.set_xticklabels(N_all)

    ax.set_ylim(bottom=0)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        title="MPI Ranks",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_13_Jacobi_GFLOPS"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

    # --------------------------------------------------------
    # Print maximum computational performance
    # --------------------------------------------------------

    print("================================================")
    print("           JACOBI PEAK PERFORMANCE")
    print("================================================")

    if max_N is not None:

        print(f"Maximum GFLOPS:  {max_gflops:.6f}")
        print(f"Grid resolution: {max_N}")
        print(f"MPI ranks:       {max_P}")
        print(f"GFLOPS per rank: {max_gflops / max_P:.6f}")

    else:

        print("No valid Jacobi performance measurements.")

    print("================================================")

# ============================================================
# Plot 14: JPCG - Computational Performance
# GFLOPS vs Grid Resolution
# ============================================================

if PLOT_14:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    mask_solver = (
        (performance_solver == "par_jpcg") &
        np.isfinite(performance_time) &
        np.isfinite(performance_total_flops) &
        (performance_time > 0) &
        (performance_total_flops > 0)
    )

    P_unique = np.sort(
        np.unique(performance_ranks[mask_solver])
    )

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(P_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    max_gflops = -np.inf
    max_N = None
    max_P = None

    # --------------------------------------------------------
    # Loop over MPI rank counts
    # --------------------------------------------------------

    for i, P in enumerate(P_unique):

        mask_P = (
            mask_solver &
            (performance_ranks == P)
        )

        N_unique = np.sort(
            np.unique(performance_N[mask_P])
        )

        x_values = []
        gflops_values = []

        # ----------------------------------------------------
        # Loop over grid resolutions
        # ----------------------------------------------------

        for N in N_unique:

            mask = (
                mask_P &
                (performance_N == N)
            )

            # Median execution time across repetitions
            Tp = np.median(
                performance_time[mask]
            )

            # Total floating-point operations
            total_flops = np.median(
                performance_total_flops[mask]
            )

            # Calculate computational performance
            gflops = total_flops / (1e9 * Tp)

            x_values.append(N)
            gflops_values.append(gflops)

            # Track maximum computational performance
            if gflops > max_gflops:

                max_gflops = gflops
                max_N = N
                max_P = P

        # ----------------------------------------------------
        # Plot curve for this MPI rank count
        # ----------------------------------------------------

        ax.plot(
            x_values,
            gflops_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$P={P}$"
        )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Grid Resolution, $N$")
    ax.set_ylabel("Computational Performance (GFLOPS)")

    ax.set_title("JPCG: Computational Performance")

    ax.set_xscale("log", base=2)

    N_all = np.sort(
        np.unique(performance_N[mask_solver])
    )

    ax.set_xticks(N_all)
    ax.set_xticklabels(N_all)

    ax.set_ylim(bottom=0)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        title="MPI Ranks",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_14_JPCG_GFLOPS"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

    # --------------------------------------------------------
    # Print maximum computational performance
    # --------------------------------------------------------

    print("================================================")
    print("            JPCG PEAK PERFORMANCE")
    print("================================================")

    if max_N is not None:

        print(f"Maximum GFLOPS:  {max_gflops:.6f}")
        print(f"Grid resolution: {max_N}")
        print(f"MPI ranks:       {max_P}")
        print(f"GFLOPS per rank: {max_gflops / max_P:.6f}")

    else:

        print("No valid JPCG performance measurements.")

    print("================================================")

# ============================================================
# Plot 15: Jacobi - Strong Scaling
# Parallel Speedup vs MPI Ranks
# ============================================================

if PLOT_15:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    mask_solver = (
        (performance_solver == "par_jacobi") &
        np.isfinite(performance_time) &
        (performance_time > 0)
    )

    N_unique = np.sort(
        np.unique(performance_N[mask_solver])
    )

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(N_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over grid resolutions
    # --------------------------------------------------------

    for i, N in enumerate(N_unique):

        mask_N = (
            mask_solver &
            (performance_N == N)
        )

        P_unique = np.sort(
            np.unique(performance_ranks[mask_N])
        )

        # ----------------------------------------------------
        # Single-rank reference time
        # ----------------------------------------------------

        mask_serial = (
            mask_N &
            (performance_ranks == 1)
        )

        if not np.any(mask_serial):

            print(f"Skipping Jacobi N={N}: No single-rank data")
            continue

        T1 = np.median(
            performance_time[mask_serial]
        )

        x_values = []
        speedup_values = []

        # ----------------------------------------------------
        # Calculate parallel speedup
        # ----------------------------------------------------

        for P in P_unique:

            mask = (
                mask_N &
                (performance_ranks == P)
            )

            Tp = np.median(
                performance_time[mask]
            )

            speedup = T1 / Tp

            x_values.append(P)
            speedup_values.append(speedup)

        # ----------------------------------------------------
        # Plot curve for this grid resolution
        # ----------------------------------------------------

        ax.plot(
            x_values,
            speedup_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$N={N}$"
        )

    # --------------------------------------------------------
    # Ideal parallel speedup
    # --------------------------------------------------------

    P_all = np.sort(
        np.unique(performance_ranks[mask_solver])
    )

    ax.plot(
        P_all,
        P_all,
        color="black",
        linestyle="--",
        linewidth=2,
        label="Ideal Speedup"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Number of MPI Ranks, $P$")
    ax.set_ylabel(r"Parallel Speedup, $S_P$")

    ax.set_title("Jacobi: Strong Scaling")

    ax.set_xscale("log", base=2)
    ax.set_yscale("log", base=2)

    ax.set_xticks(P_all)
    ax.set_xticklabels(P_all)

    ax.yaxis.set_major_formatter(ScalarFormatter())

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        title="Grid Resolution",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_15_Jacobi_Strong_Scaling"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 16: JPCG - Strong Scaling
# Parallel Speedup vs MPI Ranks
# ============================================================

if PLOT_16:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    mask_solver = (
        (performance_solver == "par_jpcg") &
        np.isfinite(performance_time) &
        (performance_time > 0)
    )

    N_unique = np.sort(
        np.unique(performance_N[mask_solver])
    )

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(N_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over grid resolutions
    # --------------------------------------------------------

    for i, N in enumerate(N_unique):

        mask_N = (
            mask_solver &
            (performance_N == N)
        )

        P_unique = np.sort(
            np.unique(performance_ranks[mask_N])
        )

        # ----------------------------------------------------
        # Single-rank reference time
        # ----------------------------------------------------

        mask_serial = (
            mask_N &
            (performance_ranks == 1)
        )

        if not np.any(mask_serial):

            print(f"Skipping JPCG N={N}: No single-rank data")
            continue

        T1 = np.median(
            performance_time[mask_serial]
        )

        x_values = []
        speedup_values = []

        # ----------------------------------------------------
        # Calculate parallel speedup
        # ----------------------------------------------------

        for P in P_unique:

            mask = (
                mask_N &
                (performance_ranks == P)
            )

            Tp = np.median(
                performance_time[mask]
            )

            speedup = T1 / Tp

            x_values.append(P)
            speedup_values.append(speedup)

        # ----------------------------------------------------
        # Plot curve for this grid resolution
        # ----------------------------------------------------

        ax.plot(
            x_values,
            speedup_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$N={N}$"
        )

    # --------------------------------------------------------
    # Ideal parallel speedup
    # --------------------------------------------------------

    P_all = np.sort(
        np.unique(performance_ranks[mask_solver])
    )

    ax.plot(
        P_all,
        P_all,
        color="black",
        linestyle="--",
        linewidth=2,
        label="Ideal Speedup"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Number of MPI Ranks, $P$")
    ax.set_ylabel(r"Parallel Speedup, $S_P$")

    ax.set_title("JPCG: Strong Scaling")

    ax.set_xscale("log", base=2)
    ax.set_yscale("log", base=2)

    ax.set_xticks(P_all)
    ax.set_xticklabels(P_all)

    ax.yaxis.set_major_formatter(ScalarFormatter())

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        title="Grid Resolution",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_16_JPCG_Strong_Scaling"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 17: Jacobi - Parallel Efficiency
# Parallel Efficiency vs MPI Ranks
# ============================================================

if PLOT_17:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    mask_solver = (
        (performance_solver == "par_jacobi") &
        np.isfinite(performance_time) &
        (performance_time > 0)
    )

    N_unique = np.sort(
        np.unique(performance_N[mask_solver])
    )

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(N_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over grid resolutions
    # --------------------------------------------------------

    for i, N in enumerate(N_unique):

        mask_N = (
            mask_solver &
            (performance_N == N)
        )

        P_unique = np.sort(
            np.unique(performance_ranks[mask_N])
        )

        # ----------------------------------------------------
        # Single-rank reference time
        # ----------------------------------------------------

        mask_serial = (
            mask_N &
            (performance_ranks == 1)
        )

        if not np.any(mask_serial):

            print(f"Skipping Jacobi N={N}: No single-rank data")
            continue

        T1 = np.median(
            performance_time[mask_serial]
        )

        x_values = []
        efficiency_values = []

        # ----------------------------------------------------
        # Calculate parallel efficiency
        # ----------------------------------------------------

        for P in P_unique:

            mask = (
                mask_N &
                (performance_ranks == P)
            )

            Tp = np.median(
                performance_time[mask]
            )

            efficiency = 100.0 * T1 / (P * Tp)

            x_values.append(P)
            efficiency_values.append(efficiency)

        # ----------------------------------------------------
        # Plot curve for this grid resolution
        # ----------------------------------------------------

        ax.plot(
            x_values,
            efficiency_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$N={N}$"
        )

    # --------------------------------------------------------
    # Ideal parallel efficiency
    # --------------------------------------------------------

    ax.axhline(
        100.0,
        color="black",
        linestyle="--",
        linewidth=2,
        label="Ideal Efficiency"
    )

    # --------------------------------------------------------
    # 80 percent efficiency reference
    # --------------------------------------------------------

    ax.axhline(
        80.0,
        color="black",
        linestyle=":",
        linewidth=2,
        label="80% Efficiency"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Number of MPI Ranks, $P$")
    ax.set_ylabel(r"Parallel Efficiency, $E_P$ (%)")

    ax.set_title("Jacobi: Parallel Efficiency")

    ax.set_xscale("log", base=2)

    P_all = np.sort(
        np.unique(performance_ranks[mask_solver])
    )

    ax.set_xticks(P_all)
    ax.set_xticklabels(P_all)

    ax.set_ylim(bottom=0)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        title="Grid Resolution",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_17_Jacobi_Parallel_Efficiency"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 18: JPCG - Parallel Efficiency
# Parallel Efficiency vs MPI Ranks
# ============================================================

if PLOT_18:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    mask_solver = (
        (performance_solver == "par_jpcg") &
        np.isfinite(performance_time) &
        (performance_time > 0)
    )

    N_unique = np.sort(
        np.unique(performance_N[mask_solver])
    )

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(N_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over grid resolutions
    # --------------------------------------------------------

    for i, N in enumerate(N_unique):

        mask_N = (
            mask_solver &
            (performance_N == N)
        )

        P_unique = np.sort(
            np.unique(performance_ranks[mask_N])
        )

        # ----------------------------------------------------
        # Single-rank reference time
        # ----------------------------------------------------

        mask_serial = (
            mask_N &
            (performance_ranks == 1)
        )

        if not np.any(mask_serial):

            print(f"Skipping JPCG N={N}: No single-rank data")
            continue

        T1 = np.median(
            performance_time[mask_serial]
        )

        x_values = []
        efficiency_values = []

        # ----------------------------------------------------
        # Calculate parallel efficiency
        # ----------------------------------------------------

        for P in P_unique:

            mask = (
                mask_N &
                (performance_ranks == P)
            )

            Tp = np.median(
                performance_time[mask]
            )

            efficiency = 100.0 * T1 / (P * Tp)

            x_values.append(P)
            efficiency_values.append(efficiency)

        # ----------------------------------------------------
        # Plot curve for this grid resolution
        # ----------------------------------------------------

        ax.plot(
            x_values,
            efficiency_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$N={N}$"
        )

    # --------------------------------------------------------
    # Ideal parallel efficiency
    # --------------------------------------------------------

    ax.axhline(
        100.0,
        color="black",
        linestyle="--",
        linewidth=2,
        label="Ideal Efficiency"
    )

    # --------------------------------------------------------
    # 80 percent efficiency reference
    # --------------------------------------------------------

    ax.axhline(
        80.0,
        color="black",
        linestyle=":",
        linewidth=2,
        label="80% Efficiency"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Number of MPI Ranks, $P$")
    ax.set_ylabel(r"Parallel Efficiency, $E_P$ (%)")

    ax.set_title("JPCG: Parallel Efficiency")

    ax.set_xscale("log", base=2)

    P_all = np.sort(
        np.unique(performance_ranks[mask_solver])
    )

    ax.set_xticks(P_all)
    ax.set_xticklabels(P_all)

    ax.set_ylim(bottom=0)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        title="Grid Resolution",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_18_JPCG_Parallel_Efficiency"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 19: Jacobi - Workload Efficiency
# Parallel Efficiency vs n/P
# ============================================================

if PLOT_19:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    mask_solver = (
        (performance_solver == "par_jacobi") &
        np.isfinite(performance_time) &
        (performance_time > 0)
    )

    P_unique = np.sort(
        np.unique(performance_ranks[mask_solver])
    )

    # Exclude single-rank efficiency
    P_unique = P_unique[P_unique > 1]

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(P_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over MPI rank counts
    # --------------------------------------------------------

    for i, P in enumerate(P_unique):

        mask_P = (
            mask_solver &
            (performance_ranks == P)
        )

        N_unique = np.sort(
            np.unique(performance_N[mask_P])
        )

        x_values = []
        efficiency_values = []

        # ----------------------------------------------------
        # Loop over grid resolutions
        # ----------------------------------------------------

        for N in N_unique:

            mask_N = (
                mask_solver &
                (performance_N == N)
            )

            # Single-rank reference
            mask_serial = (
                mask_N &
                (performance_ranks == 1)
            )

            if not np.any(mask_serial):

                print(f"Skipping Jacobi N={N}: No single-rank data")
                continue

            T1 = np.median(
                performance_time[mask_serial]
            )

            # Parallel execution time
            mask_parallel = (
                mask_N &
                (performance_ranks == P)
            )

            Tp = np.median(
                performance_time[mask_parallel]
            )

            # Calculate workload per MPI rank
            workload = N**2 / P

            # Calculate parallel efficiency
            efficiency = 100.0 * T1 / (P * Tp)

            x_values.append(workload)
            efficiency_values.append(efficiency)

        if len(x_values) == 0:
            continue

        # ----------------------------------------------------
        # Sort by workload per MPI rank
        # ----------------------------------------------------

        order = np.argsort(x_values)

        x_values = np.array(x_values)[order]
        efficiency_values = np.array(efficiency_values)[order]

        # ----------------------------------------------------
        # Plot curve for this MPI rank count
        # ----------------------------------------------------

        ax.plot(
            x_values,
            efficiency_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$P={P}$"
        )

    # --------------------------------------------------------
    # Ideal parallel efficiency
    # --------------------------------------------------------

    ax.axhline(
        100.0,
        color="black",
        linestyle="--",
        linewidth=2,
        label="Ideal Efficiency"
    )

    # --------------------------------------------------------
    # 80 percent efficiency reference
    # --------------------------------------------------------

    ax.axhline(
        80.0,
        color="black",
        linestyle=":",
        linewidth=2,
        label="80% Efficiency"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Workload per MPI Rank, $n/P$")
    ax.set_ylabel(r"Parallel Efficiency, $E_P$ (%)")

    ax.set_title("Jacobi: Workload Efficiency")

    ax.set_xscale("log", base=2)

    ax.set_ylim(bottom=0)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        title="MPI Ranks",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_19_Jacobi_Workload_Efficiency"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )
    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 20: JPCG - Workload Efficiency
# Parallel Efficiency vs n/P
# ============================================================

if PLOT_20:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    mask_solver = (
        (performance_solver == "par_jpcg") &
        np.isfinite(performance_time) &
        (performance_time > 0)
    )

    P_unique = np.sort(
        np.unique(performance_ranks[mask_solver])
    )

    # Exclude single-rank efficiency
    P_unique = P_unique[P_unique > 1]

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(P_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over MPI rank counts
    # --------------------------------------------------------

    for i, P in enumerate(P_unique):

        mask_P = (
            mask_solver &
            (performance_ranks == P)
        )

        N_unique = np.sort(
            np.unique(performance_N[mask_P])
        )

        x_values = []
        efficiency_values = []

        # ----------------------------------------------------
        # Loop over grid resolutions
        # ----------------------------------------------------

        for N in N_unique:

            mask_N = (
                mask_solver &
                (performance_N == N)
            )

            # Single-rank reference
            mask_serial = (
                mask_N &
                (performance_ranks == 1)
            )

            if not np.any(mask_serial):

                print(f"Skipping JPCG N={N}: No single-rank data")
                continue

            T1 = np.median(
                performance_time[mask_serial]
            )

            # Parallel execution time
            mask_parallel = (
                mask_N &
                (performance_ranks == P)
            )

            Tp = np.median(
                performance_time[mask_parallel]
            )

            # Calculate workload per MPI rank
            workload = N**2 / P

            # Calculate parallel efficiency
            efficiency = 100.0 * T1 / (P * Tp)

            x_values.append(workload)
            efficiency_values.append(efficiency)

        if len(x_values) == 0:
            continue

        # ----------------------------------------------------
        # Sort by workload per MPI rank
        # ----------------------------------------------------

        order = np.argsort(x_values)

        x_values = np.array(x_values)[order]
        efficiency_values = np.array(efficiency_values)[order]

        # ----------------------------------------------------
        # Plot curve for this MPI rank count
        # ----------------------------------------------------

        ax.plot(
            x_values,
            efficiency_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$P={P}$"
        )

    # --------------------------------------------------------
    # Ideal parallel efficiency
    # --------------------------------------------------------

    ax.axhline(
        100.0,
        color="black",
        linestyle="--",
        linewidth=2,
        label="Ideal Efficiency"
    )

    # --------------------------------------------------------
    # 80 percent efficiency reference
    # --------------------------------------------------------

    ax.axhline(
        80.0,
        color="black",
        linestyle=":",
        linewidth=2,
        label="80% Efficiency"
    )

    # --------------------------------------------------------how()
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Workload per MPI Rank, $n/P$")
    ax.set_ylabel(r"Parallel Efficiency, $E_P$ (%)")

    ax.set_title("JPCG: Workload Efficiency")

    ax.set_xscale("log", base=2)

    ax.set_ylim(bottom=0)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        title="MPI Ranks",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_20_JPCG_Workload_Efficiency"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )
    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)

# ============================================================
# Plot 21: Jacobi vs JPCG - Workload Efficiency at P=16
# Determination of the 80% Efficiency Threshold
# ============================================================

if PLOT_21:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    P_plot = 16
    target_efficiency = 80.0

    solvers = ["par_jacobi", "par_jpcg"]
    solver_labels = ["Jacobi", "JPCG"]

    markers = ["o", "s"]

    colors = plt.cm.viridis(
        np.linspace(0, 0.8, len(solvers))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    curves_plotted = 0

    print("================================================")
    print("          80% PARALLEL EFFICIENCY")
    print("================================================")
    print(f"MPI ranks: {P_plot}")

    # --------------------------------------------------------
    # Loop over solvers
    # --------------------------------------------------------

    for i, solver in enumerate(solvers):

        mask_solver = (
            (performance_solver == solver) &
            np.isfinite(performance_time) &
            (performance_time > 0)
        )

        mask_P = (
            mask_solver &
            (performance_ranks == P_plot)
        )

        N_unique = np.sort(
            np.unique(performance_N[mask_P])
        )

        x_values = []
        efficiency_values = []

        # ----------------------------------------------------
        # Loop over grid resolutions
        # ----------------------------------------------------

        for N in N_unique:

            mask_N = (
                mask_solver &
                (performance_N == N)
            )

            # Single-rank reference
            mask_serial = (
                mask_N &
                (performance_ranks == 1)
            )

            if not np.any(mask_serial):
                continue

            T1 = np.median(
                performance_time[mask_serial]
            )

            # Parallel execution time
            mask_parallel = (
                mask_N &
                (performance_ranks == P_plot)
            )

            Tp = np.median(
                performance_time[mask_parallel]
            )

            # Calculate workload and efficiency
            workload = N**2 / P_plot

            efficiency = 100.0 * T1 / (P_plot * Tp)

            x_values.append(workload)
            efficiency_values.append(efficiency)

        if len(x_values) == 0:

            print(
                f"{solver_labels[i]}: "
                f"No valid data available at P={P_plot}"
            )

            continue

        # ----------------------------------------------------
        # Sort by workload per MPI rank
        # ----------------------------------------------------

        order = np.argsort(x_values)

        x_values = np.array(x_values)[order]
        efficiency_values = np.array(efficiency_values)[order]

        # ----------------------------------------------------
        # Plot workload efficiency
        # ----------------------------------------------------

        ax.plot(
            x_values,
            efficiency_values,
            marker=markers[i],
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=solver_labels[i]
        )

        curves_plotted += 1

        # ----------------------------------------------------
        # Determine the 80% efficiency threshold
        # ----------------------------------------------------

        workload_08 = None

        # Identify the first measured point at or above 80%
        above_target = np.where(
            efficiency_values >= target_efficiency
        )[0]

        if len(above_target) == 0:

            print(
                f"{solver_labels[i]}: "
                "80% efficiency not reached."
            )

        elif above_target[0] == 0:

            print(
                f"{solver_labels[i]}: "
                "80% efficiency already reached at "
                "the smallest measured workload."
            )

            print(
                f"    Threshold <= {x_values[0]:.6e}"
            )

        else:

            j = above_target[0]

            # Neighboring workloads
            x1 = x_values[j - 1]
            x2 = x_values[j]

            # Neighboring efficiencies
            E1 = efficiency_values[j - 1]
            E2 = efficiency_values[j]

            # ------------------------------------------------
            # Interpolation in logarithmic workload space
            # ------------------------------------------------

            log_x08 = (
                np.log(x1) +
                (target_efficiency - E1) /
                (E2 - E1) *
                (np.log(x2) - np.log(x1))
            )

            workload_08 = np.exp(log_x08)

            # Corresponding global problem size
            n_08 = P_plot * workload_08

            # Corresponding grid resolution
            N_08 = np.sqrt(n_08)

            print(f"{solver_labels[i]}:")

            print(
                f"    Workload bracket: "
                f"[{x1:.6e}, {x2:.6e}]"
            )

            print(
                f"    Workload n_0.8/P: {workload_08:.6e}"
            )

            print(
                f"    Global size n_0.8: {n_08:.6e}"
            )

            print(
                f"    Grid resolution N_0.8: {N_08:.2f}"
            )

            # Check whether efficiency falls below 80% again
            if np.any(
                efficiency_values[j:] < target_efficiency
            ):

                print(
                    "    Warning: Efficiency falls below "
                    "80% again at larger workloads."
                )

        # ----------------------------------------------------
        # Plot estimated efficiency threshold
        # ----------------------------------------------------

        if workload_08 is not None:

            ax.axvline(
                workload_08,
                color=colors[i],
                linestyle=":",
                linewidth=2,
                alpha=0.8
            )

            ax.scatter(
                workload_08,
                target_efficiency,
                marker="D",
                s=80,
                color=colors[i],
                zorder=5
            )

    print("================================================")

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    if curves_plotted > 0:

        ax.axhline(
            100.0,
            color="black",
            linestyle="--",
            linewidth=2,
            label="Ideal Efficiency"
        )

        ax.axhline(
            target_efficiency,
            color="black",
            linestyle=":",
            linewidth=2,
            label="80% Efficiency"
        )

        ax.set_xlabel(r"Workload per MPI Rank, $n/P$")
        ax.set_ylabel(r"Parallel Efficiency, $E_P$ (%)")

        ax.set_title(
            rf"Jacobi vs. JPCG: Workload Efficiency ($P={P_plot}$)"
        )

        ax.set_xscale("log", base=2)

        ax.set_ylim(bottom=0)

        ax.grid(
            True,
            which="both",
            alpha=0.3
        )

        ax.legend()

        plt.tight_layout()

        # ----------------------------------------------------
        # Save and display
        # ----------------------------------------------------

        filename = figureDirectory / "Plot_21_Efficiency_n08"

        plt.savefig(
            str(filename) + ".pdf",
            bbox_inches="tight"
        )

        plt.savefig(
            str(filename) + ".png",
            dpi=300,
            bbox_inches="tight"
        )

        if SHOW_PLOTS:
            plt.show()

    plt.close(fig)

# ============================================================
# Plot 22: Jacobi - Communication Breakdown
# Execution Time Distribution vs Workload per MPI Rank
# ============================================================

if PLOT_22:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    P_plot = 16

    colors = plt.cm.viridis(
        np.linspace(0.1, 0.85, 3)
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    mask_solver = (
        (performance_solver == "par_jacobi") &
        (performance_ranks == P_plot) &
        np.isfinite(performance_time) &
        np.isfinite(performance_time_avg) &
        np.isfinite(performance_time_halo) &
        np.isfinite(performance_time_sum) &
        np.isfinite(performance_time_max) &
        np.isfinite(performance_time_other) &
        (performance_time > 0) &
        (performance_time_avg > 0)
    )

    N_unique = np.sort(
        np.unique(performance_N[mask_solver])
    )

    workload_values = []
    halo_values = []
    reduction_values = []
    other_values = []

    # --------------------------------------------------------
    # Loop over grid resolutions
    # --------------------------------------------------------

    for N in N_unique:

        mask = (
            mask_solver &
            (performance_N == N)
        )

        # Extract indices of available repetitions
        indices = np.where(mask)[0]

        # Median execution time
        Tp = np.median(
            performance_time[indices]
        )

        # Select repetition closest to the median
        idx = indices[
            np.argmin(
                np.abs(performance_time[indices] - Tp)
            )
        ]

        # ----------------------------------------------------
        # Extract timing components
        # ----------------------------------------------------

        T_avg = performance_time_avg[idx]

        T_halo = performance_time_halo[idx]

        T_reduce = (
            performance_time_sum[idx] +
            performance_time_max[idx]
        )

        T_other = performance_time_other[idx]

        # ----------------------------------------------------
        # Calculate timing percentages
        # ----------------------------------------------------

        halo_pct = 100.0 * T_halo / T_avg

        reduction_pct = 100.0 * T_reduce / T_avg

        other_pct = 100.0 * T_other / T_avg

        # Calculate workload per rank
        workload = N**2 / P_plot

        workload_values.append(workload)
        halo_values.append(halo_pct)
        reduction_values.append(reduction_pct)
        other_values.append(other_pct)

    # --------------------------------------------------------
    # Check whether data is available
    # --------------------------------------------------------

    if len(workload_values) == 0:

        print(
            f"Skipping Plot 22: "
            f"No Jacobi data at P={P_plot}"
        )

    else:

        # ----------------------------------------------------
        # Convert to NumPy arrays
        # ----------------------------------------------------

        workload_values = np.array(workload_values)
        halo_values = np.array(halo_values)
        reduction_values = np.array(reduction_values)
        other_values = np.array(other_values)

        # ----------------------------------------------------
        # Sort by workload
        # ----------------------------------------------------

        order = np.argsort(workload_values)

        workload_values = workload_values[order]
        halo_values = halo_values[order]
        reduction_values = reduction_values[order]
        other_values = other_values[order]

        # Equally spaced bar positions
        x_positions = np.arange(len(workload_values))

        bar_width = 0.7

        # ----------------------------------------------------
        # Plot other computation and overhead
        # ----------------------------------------------------

        ax.bar(
            x_positions,
            other_values,
            width=bar_width,
            color=colors[0],
            edgecolor="black",
            linewidth=0.5,
            label="Other Computation and Overhead"
        )

        # ----------------------------------------------------
        # Plot halo exchange
        # ----------------------------------------------------

        ax.bar(
            x_positions,
            halo_values,
            width=bar_width,
            bottom=other_values,
            color=colors[1],
            edgecolor="black",
            linewidth=0.5,
            label="Halo Exchange"
        )

        # ----------------------------------------------------
        # Plot global reductions
        # ----------------------------------------------------

        ax.bar(
            x_positions,
            reduction_values,
            width=bar_width,
            bottom=other_values + halo_values,
            color=colors[2],
            edgecolor="black",
            linewidth=0.5,
            label="Global Reductions"
        )

        # ----------------------------------------------------
        # Formatting
        # ----------------------------------------------------

        ax.set_xlabel(r"Workload per MPI Rank, $n/P$")
        ax.set_ylabel("Percentage of Execution Time (%)")

        ax.set_title(
            rf"Jacobi: Communication Breakdown ($P={P_plot}$)"
        )

        ax.set_xticks(x_positions)

        ax.set_xticklabels([
            f"{workload:,.0f}"
            for workload in workload_values
        ], rotation=45)

        ax.set_ylim(0, 100)

        ax.set_axisbelow(True)

        ax.grid(
            True,
            axis="y",
            alpha=0.3
        )

        ax.legend(
            bbox_to_anchor=(1.02, 1),
            loc="upper left"
        )

        plt.tight_layout()

        # ----------------------------------------------------
        # Save and display
        # ----------------------------------------------------

        filename = figureDirectory / "Plot_22_Jacobi_Communication"

        plt.savefig(
            str(filename) + ".pdf",
            bbox_inches="tight"
        )

        plt.savefig(
            str(filename) + ".png",
            dpi=300,
            bbox_inches="tight"
        )

        if SHOW_PLOTS:
            plt.show()

    plt.close(fig)

# ============================================================
# Plot 23: JPCG - Communication Breakdown
# Execution Time Distribution vs Workload per MPI Rank
# ============================================================

if PLOT_23:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    P_plot = 16

    colors = plt.cm.viridis(
        np.linspace(0.1, 0.85, 3)
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    mask_solver = (
        (performance_solver == "par_jpcg") &
        (performance_ranks == P_plot) &
        np.isfinite(performance_time) &
        np.isfinite(performance_time_avg) &
        np.isfinite(performance_time_halo) &
        np.isfinite(performance_time_sum) &
        np.isfinite(performance_time_max) &
        np.isfinite(performance_time_other) &
        (performance_time > 0) &
        (performance_time_avg > 0)
    )

    N_unique = np.sort(
        np.unique(performance_N[mask_solver])
    )

    workload_values = []
    halo_values = []
    reduction_values = []
    other_values = []

    # --------------------------------------------------------
    # Loop over grid resolutions
    # --------------------------------------------------------

    for N in N_unique:

        mask = (
            mask_solver &
            (performance_N == N)
        )

        # Extract indices of available repetitions
        indices = np.where(mask)[0]

        # Median execution time
        Tp = np.median(
            performance_time[indices]
        )

        # Select repetition closest to the median
        idx = indices[
            np.argmin(
                np.abs(performance_time[indices] - Tp)
            )
        ]

        # ----------------------------------------------------
        # Extract timing components
        # ----------------------------------------------------

        T_avg = performance_time_avg[idx]

        T_halo = performance_time_halo[idx]

        T_reduce = (
            performance_time_sum[idx] +
            performance_time_max[idx]
        )

        T_other = performance_time_other[idx]

        # ----------------------------------------------------
        # Calculate timing percentages
        # ----------------------------------------------------

        halo_pct = 100.0 * T_halo / T_avg

        reduction_pct = 100.0 * T_reduce / T_avg

        other_pct = 100.0 * T_other / T_avg

        # Calculate workload per rank
        workload = N**2 / P_plot

        workload_values.append(workload)
        halo_values.append(halo_pct)
        reduction_values.append(reduction_pct)
        other_values.append(other_pct)

    # --------------------------------------------------------
    # Check whether data is available
    # --------------------------------------------------------

    if len(workload_values) == 0:

        print(
            f"Skipping Plot 23: "
            f"No JPCG data at P={P_plot}"
        )

    else:

        # ----------------------------------------------------
        # Convert to NumPy arrays
        # ----------------------------------------------------

        workload_values = np.array(workload_values)
        halo_values = np.array(halo_values)
        reduction_values = np.array(reduction_values)
        other_values = np.array(other_values)

        # ----------------------------------------------------
        # Sort by workload
        # ----------------------------------------------------

        order = np.argsort(workload_values)

        workload_values = workload_values[order]
        halo_values = halo_values[order]
        reduction_values = reduction_values[order]
        other_values = other_values[order]

        # Equally spaced bar positions
        x_positions = np.arange(len(workload_values))

        bar_width = 0.7

        # ----------------------------------------------------
        # Plot other computation and overhead
        # ----------------------------------------------------

        ax.bar(
            x_positions,
            other_values,
            width=bar_width,
            color=colors[0],
            edgecolor="black",
            linewidth=0.5,
            label="Other Computation and Overhead"
        )

        # ----------------------------------------------------
        # Plot halo exchange
        # ----------------------------------------------------

        ax.bar(
            x_positions,
            halo_values,
            width=bar_width,
            bottom=other_values,
            color=colors[1],
            edgecolor="black",
            linewidth=0.5,
            label="Halo Exchange"
        )

        # ----------------------------------------------------
        # Plot global reductions
        # ----------------------------------------------------

        ax.bar(
            x_positions,
            reduction_values,
            width=bar_width,
            bottom=other_values + halo_values,
            color=colors[2],
            edgecolor="black",
            linewidth=0.5,
            label="Global Reductions"
        )

        # ----------------------------------------------------
        # Formatting
        # ----------------------------------------------------

        ax.set_xlabel(r"Workload per MPI Rank, $n/P$")
        ax.set_ylabel("Percentage of Execution Time (%)")

        ax.set_title(
            rf"JPCG: Communication Breakdown ($P={P_plot}$)"
        )

        ax.set_xticks(x_positions)

        ax.set_xticklabels([
            f"{workload:,.0f}"
            for workload in workload_values
        ], rotation=45)

        ax.set_ylim(0, 100)

        ax.set_axisbelow(True)

        ax.grid(
            True,
            axis="y",
            alpha=0.3
        )

        ax.legend(
            bbox_to_anchor=(1.02, 1),
            loc="upper left"
        )

        plt.tight_layout()

        # ----------------------------------------------------
        # Save and display
        # ----------------------------------------------------

        filename = figureDirectory / "Plot_23_JPCG_Communication"

        plt.savefig(
            str(filename) + ".pdf",
            bbox_inches="tight"
        )

        plt.savefig(
            str(filename) + ".png",
            dpi=300,
            bbox_inches="tight"
        )

        if SHOW_PLOTS:
            plt.show()

    plt.close(fig)

# ============================================================
# Plot 24: Halo Exchange Cost
# Average Time per Halo Exchange vs MPI Ranks
# ============================================================

if PLOT_24:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    N_plot = [64, 256, 1024, 4096]

    solvers = ["par_jacobi", "par_jpcg"]
    solver_labels = ["Jacobi", "JPCG"]

    markers = ["o", "s"]
    linestyles = ["-", "--"]

    N_unique = np.intersect1d(
        N_plot,
        np.unique(performance_N)
    )

    colors = plt.cm.viridis(
        np.linspace(0, 0.9, len(N_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over grid resolutions and solvers
    # --------------------------------------------------------

    for i, N in enumerate(N_unique):

        for j, solver in enumerate(solvers):

            mask_solver = (
                (performance_solver == solver) &
                (performance_N == N) &
                (performance_ranks > 1) &
                np.isfinite(performance_time_halo) &
                np.isfinite(performance_halo_calls) &
                (performance_time_halo > 0) &
                (performance_halo_calls > 0)
            )

            P_unique = np.sort(
                np.unique(performance_ranks[mask_solver])
            )

            x_values = []
            halo_time_values = []

            # ------------------------------------------------
            # Loop over MPI rank counts
            # ------------------------------------------------

            for P in P_unique:

                mask = (
                    mask_solver &
                    (performance_ranks == P)
                )

                # Average time per halo exchange for each run
                halo_times = (
                    performance_time_halo[mask] /
                    performance_halo_calls[mask]
                )

                # Median across benchmark repetitions
                halo_time = np.median(halo_times)

                # Convert seconds to microseconds
                halo_time *= 1e6

                x_values.append(P)
                halo_time_values.append(halo_time)

            if len(x_values) == 0:
                continue

            # ------------------------------------------------
            # Plot halo exchange cost
            # ------------------------------------------------

            ax.plot(
                x_values,
                halo_time_values,
                marker=markers[j],
                linestyle=linestyles[j],
                linewidth=2,
                markersize=6,
                color=colors[i],
                label=rf"{solver_labels[j]}, $N={N}$"
            )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Number of MPI Ranks, $P$")

    ax.set_ylabel(
        r"Time per Halo Exchange ($\mu$s)"
    )

    ax.set_title("Jacobi vs. JPCG: Halo Exchange Cost")

    ax.set_xscale("log", base=2)
    ax.set_yscale("log")

    P_all = np.sort(
        np.unique(performance_ranks)
    )

    P_all = P_all[P_all > 1]

    ax.set_xticks(P_all)
    ax.set_xticklabels(P_all)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_24_Halo_Exchange_Cost"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()

    plt.close(fig)

# ============================================================
# Plot 25: Global Reduction Cost
# Average Time per Global Sum Reduction vs MPI Ranks
# ============================================================

if PLOT_25:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    N_plot = [64, 256, 1024, 4096]

    solvers = ["par_jacobi", "par_jpcg"]
    solver_labels = ["Jacobi", "JPCG"]

    markers = ["o", "s"]
    linestyles = ["-", "--"]

    N_unique = np.intersect1d(
        N_plot,
        np.unique(performance_N)
    )

    colors = plt.cm.viridis(
        np.linspace(0, 0.9, len(N_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over grid resolutions and solvers
    # --------------------------------------------------------

    for i, N in enumerate(N_unique):

        for j, solver in enumerate(solvers):

            mask_solver = (
                (performance_solver == solver) &
                (performance_N == N) &
                (performance_ranks > 1) &
                np.isfinite(performance_time_sum) &
                np.isfinite(performance_sum_calls) &
                (performance_time_sum > 0) &
                (performance_sum_calls > 0)
            )

            P_unique = np.sort(
                np.unique(performance_ranks[mask_solver])
            )

            x_values = []
            reduction_time_values = []

            # ------------------------------------------------
            # Loop over MPI rank counts
            # ------------------------------------------------

            for P in P_unique:

                mask = (
                    mask_solver &
                    (performance_ranks == P)
                )

                # Average time per reduction for each run
                reduction_times = (
                    performance_time_sum[mask] /
                    performance_sum_calls[mask]
                )

                # Median across benchmark repetitions
                reduction_time = np.median(
                    reduction_times
                )

                # Convert seconds to microseconds
                reduction_time *= 1e6

                x_values.append(P)
                reduction_time_values.append(
                    reduction_time
                )

            if len(x_values) == 0:
                continue

            # ------------------------------------------------
            # Plot global reduction cost
            # ------------------------------------------------

            ax.plot(
                x_values,
                reduction_time_values,
                marker=markers[j],
                linestyle=linestyles[j],
                linewidth=2,
                markersize=6,
                color=colors[i],
                label=rf"{solver_labels[j]}, $N={N}$"
            )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Number of MPI Ranks, $P$")

    ax.set_ylabel(
        r"Time per Global Sum Reduction ($\mu$s)"
    )

    ax.set_title("Jacobi vs. JPCG: Global Reduction Cost")

    ax.set_xscale("log", base=2)
    ax.set_yscale("log")

    P_all = np.sort(
        np.unique(performance_ranks)
    )

    P_all = P_all[P_all > 1]

    ax.set_xticks(P_all)
    ax.set_xticklabels(P_all)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_25_Global_Reduction_Cost"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()

    plt.close(fig)

# ============================================================
# Plot 26: Total Communication Overhead
# Communication Percentage vs Workload per MPI Rank
# ============================================================

if PLOT_26:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    P_plot = [2, 4, 8, 16, 32, 64, 128]

    solvers = ["par_jacobi", "par_jpcg"]
    solver_labels = ["Jacobi", "JPCG"]

    markers = ["o", "s"]
    linestyles = ["-", "--"]

    P_unique = np.intersect1d(
        P_plot,
        np.unique(performance_ranks)
    )

    colors = plt.cm.viridis(
        np.linspace(0, 0.9, len(P_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over MPI rank counts and solvers
    # --------------------------------------------------------

    for i, P in enumerate(P_unique):

        for j, solver in enumerate(solvers):

            mask_solver = (
                (performance_solver == solver) &
                (performance_ranks == P) &
                np.isfinite(performance_time) &
                np.isfinite(performance_time_avg) &
                np.isfinite(performance_time_halo) &
                np.isfinite(performance_time_sum) &
                np.isfinite(performance_time_max) &
                (performance_time > 0) &
                (performance_time_avg > 0)
            )

            N_unique = np.sort(
                np.unique(performance_N[mask_solver])
            )

            x_values = []
            communication_values = []

            # ------------------------------------------------
            # Loop over grid resolutions
            # ------------------------------------------------

            for N in N_unique:

                mask = (
                    mask_solver &
                    (performance_N == N)
                )

                # Extract indices of benchmark repetitions
                indices = np.where(mask)[0]

                # Median execution time
                Tp = np.median(
                    performance_time[indices]
                )

                # Select repetition closest to median
                idx = indices[
                    np.argmin(
                        np.abs(
                            performance_time[indices] - Tp
                        )
                    )
                ]

                # --------------------------------------------
                # Extract timing components
                # --------------------------------------------

                T_avg = performance_time_avg[idx]

                T_halo = performance_time_halo[idx]

                T_sum = performance_time_sum[idx]

                T_max = performance_time_max[idx]

                # Total communication time
                T_comm = T_halo + T_sum + T_max

                # Communication percentage
                communication_pct = (
                    100.0 * T_comm / T_avg
                )

                # Workload per MPI rank
                workload = N**2 / P

                x_values.append(workload)

                communication_values.append(
                    communication_pct
                )

            if len(x_values) == 0:
                continue

            # ------------------------------------------------
            # Sort by workload per MPI rank
            # ------------------------------------------------

            order = np.argsort(x_values)

            x_values = np.array(x_values)[order]

            communication_values = np.array(
                communication_values
            )[order]

            # ------------------------------------------------
            # Plot communication overhead
            # ------------------------------------------------

            ax.plot(
                x_values,
                communication_values,
                marker=markers[j],
                linestyle=linestyles[j],
                linewidth=2,
                markersize=6,
                color=colors[i],
                label=rf"{solver_labels[j]}, $P={P}$"
            )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(
        r"Workload per MPI Rank, $n/P$"
    )

    ax.set_ylabel("Communication Overhead (%)")

    ax.set_title(
        "Jacobi vs. JPCG: Total Communication Overhead"
    )

    ax.set_xscale("log", base=2)

    ax.set_ylim(0, 100)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_26_Communication_Overhead"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()

    plt.close(fig)

# ============================================================
# Plot 27: Jacobi vs JPCG - Time per Iteration
# ============================================================

if PLOT_27:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    P_plot = [1, 4, 16, 64, 128]

    solvers = ["par_jacobi", "par_jpcg"]
    solver_labels = ["Jacobi", "JPCG"]

    markers = ["o", "s"]
    linestyles = ["-", "--"]

    P_unique = np.intersect1d(
        P_plot,
        np.unique(performance_ranks)
    )

    colors = plt.cm.viridis(
        np.linspace(0, 0.9, len(P_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Loop over MPI rank counts and solvers
    # --------------------------------------------------------

    for i, P in enumerate(P_unique):

        for j, solver in enumerate(solvers):

            mask_solver = (
                (performance_solver == solver) &
                (performance_ranks == P) &
                np.isfinite(performance_time) &
                np.isfinite(performance_iterations) &
                (performance_time > 0) &
                (performance_iterations > 0)
            )

            N_unique = np.sort(
                np.unique(performance_N[mask_solver])
            )

            x_values = []
            iteration_time_values = []

            # ------------------------------------------------
            # Loop over grid resolutions
            # ------------------------------------------------

            for N in N_unique:

                mask = (
                    mask_solver &
                    (performance_N == N)
                )

                # Calculate time per iteration for each run
                iteration_times = (
                    performance_time[mask] /
                    performance_iterations[mask]
                )

                # Median across benchmark repetitions
                iteration_time = np.median(
                    iteration_times
                )

                # Convert seconds to microseconds
                iteration_time *= 1e6

                x_values.append(N)
                iteration_time_values.append(
                    iteration_time
                )

            if len(x_values) == 0:
                continue

            # ------------------------------------------------
            # Plot iteration cost
            # ------------------------------------------------

            ax.plot(
                x_values,
                iteration_time_values,
                marker=markers[j],
                linestyle=linestyles[j],
                linewidth=2,
                markersize=6,
                color=colors[i],
                label=rf"{solver_labels[j]}, $P={P}$"
            )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Grid Resolution, $N$")

    ax.set_ylabel(
        r"Time per Iteration ($\mu$s)"
    )

    ax.set_title(
        "Jacobi vs. JPCG: Time per Iteration"
    )

    ax.set_xscale("log", base=2)
    ax.set_yscale("log")

    N_all = np.sort(
        np.unique(performance_N)
    )

    ax.set_xticks(N_all)
    ax.set_xticklabels(N_all)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_27_Time_Per_Iteration"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()

    plt.close(fig)

# ============================================================
# Plot 28: Jacobi - Benchmark Timing Variability
# Coefficient of Variation vs Grid Resolution
# ============================================================

if PLOT_28:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    mask_solver = (
        (performance_solver == "par_jacobi") &
        np.isfinite(performance_time) &
        (performance_time > 0)
    )

    P_unique = np.sort(
        np.unique(performance_ranks[mask_solver])
    )

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(P_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    max_cv = -np.inf
    max_N = None
    max_P = None

    all_cv_values = []

    # --------------------------------------------------------
    # Loop over MPI rank counts
    # --------------------------------------------------------

    for i, P in enumerate(P_unique):

        mask_P = (
            mask_solver &
            (performance_ranks == P)
        )

        N_unique = np.sort(
            np.unique(performance_N[mask_P])
        )

        x_values = []
        cv_values = []

        # ----------------------------------------------------
        # Loop over grid resolutions
        # ----------------------------------------------------

        for N in N_unique:

            mask = (
                mask_P &
                (performance_N == N)
            )

            # Extract benchmark execution times
            times = performance_time[mask]

            # At least two repetitions are required
            if len(times) < 2:
                continue

            # Calculate mean execution time
            mean_time = np.mean(times)

            # Calculate sample standard deviation
            std_time = np.std(times, ddof=1)

            # Calculate coefficient of variation
            cv = 100.0 * std_time / mean_time

            x_values.append(N)
            cv_values.append(cv)

            all_cv_values.append(cv)

            # Track maximum timing variability
            if cv > max_cv:

                max_cv = cv
                max_N = N
                max_P = P

        if len(x_values) == 0:
            continue

        # ----------------------------------------------------
        # Plot curve for this MPI rank count
        # ----------------------------------------------------

        ax.plot(
            x_values,
            cv_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$P={P}$"
        )

    # --------------------------------------------------------
    # Timing variability reference lines
    # --------------------------------------------------------

    ax.axhline(
        5.0,
        color="black",
        linestyle="--",
        linewidth=2,
        label="5% Variability"
    )

    ax.axhline(
        10.0,
        color="black",
        linestyle=":",
        linewidth=2,
        label="10% Variability"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Grid Resolution, $N$")

    ax.set_ylabel(
        "Coefficient of Variation (%)"
    )

    ax.set_title(
        "Jacobi: Benchmark Timing Variability"
    )

    ax.set_xscale("log", base=2)

    N_all = np.sort(
        np.unique(performance_N[mask_solver])
    )

    ax.set_xticks(N_all)
    ax.set_xticklabels(N_all)

    ax.set_ylim(bottom=0)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        title="MPI Ranks",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_28_Jacobi_Timing_Variability"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()

    plt.close(fig)

    # --------------------------------------------------------
    # Print benchmark reliability statistics
    # --------------------------------------------------------

    print("================================================")
    print("         JACOBI BENCHMARK RELIABILITY")
    print("================================================")

    if len(all_cv_values) > 0:

        all_cv_values = np.array(all_cv_values)

        print(f"Benchmark configurations: {len(all_cv_values)}")

        print(
            f"Mean CV:                  "
            f"{np.mean(all_cv_values):.4f}%"
        )

        print(
            f"Median CV:                "
            f"{np.median(all_cv_values):.4f}%"
        )

        print(
            f"Maximum CV:               "
            f"{max_cv:.4f}%"
        )

        print(f"Maximum CV resolution:    {max_N}")
        print(f"Maximum CV MPI ranks:     {max_P}")

        print(
            f"Configurations above 5%:  "
            f"{np.sum(all_cv_values > 5.0)}"
        )

        print(
            f"Configurations above 10%: "
            f"{np.sum(all_cv_values > 10.0)}"
        )

    else:

        print("Insufficient repeated benchmark measurements.")

    print("================================================")

# ============================================================
# Plot 29: JPCG - Benchmark Timing Variability
# Coefficient of Variation vs Grid Resolution
# ============================================================

if PLOT_29:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    mask_solver = (
        (performance_solver == "par_jpcg") &
        np.isfinite(performance_time) &
        (performance_time > 0)
    )

    P_unique = np.sort(
        np.unique(performance_ranks[mask_solver])
    )

    colors = plt.cm.viridis(
        np.linspace(0, 1, len(P_unique))
    )

    fig, ax = plt.subplots(figsize=(10, 6))

    max_cv = -np.inf
    max_N = None
    max_P = None

    all_cv_values = []

    # --------------------------------------------------------
    # Loop over MPI rank counts
    # --------------------------------------------------------

    for i, P in enumerate(P_unique):

        mask_P = (
            mask_solver &
            (performance_ranks == P)
        )

        N_unique = np.sort(
            np.unique(performance_N[mask_P])
        )

        x_values = []
        cv_values = []

        # ----------------------------------------------------
        # Loop over grid resolutions
        # ----------------------------------------------------

        for N in N_unique:

            mask = (
                mask_P &
                (performance_N == N)
            )

            # Extract benchmark execution times
            times = performance_time[mask]

            # At least two repetitions are required
            if len(times) < 2:
                continue

            # Calculate mean execution time
            mean_time = np.mean(times)

            # Calculate sample standard deviation
            std_time = np.std(times, ddof=1)

            # Calculate coefficient of variation
            cv = 100.0 * std_time / mean_time

            x_values.append(N)
            cv_values.append(cv)

            all_cv_values.append(cv)

            # Track maximum timing variability
            if cv > max_cv:

                max_cv = cv
                max_N = N
                max_P = P

        if len(x_values) == 0:
            continue

        # ----------------------------------------------------
        # Plot curve for this MPI rank count
        # ----------------------------------------------------

        ax.plot(
            x_values,
            cv_values,
            marker="o",
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i],
            label=rf"$P={P}$"
        )

    # --------------------------------------------------------
    # Timing variability reference lines
    # --------------------------------------------------------

    ax.axhline(
        5.0,
        color="black",
        linestyle="--",
        linewidth=2,
        label="5% Variability"
    )

    ax.axhline(
        10.0,
        color="black",
        linestyle=":",
        linewidth=2,
        label="10% Variability"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Grid Resolution, $N$")

    ax.set_ylabel(
        "Coefficient of Variation (%)"
    )

    ax.set_title(
        "JPCG: Benchmark Timing Variability"
    )

    ax.set_xscale("log", base=2)

    N_all = np.sort(
        np.unique(performance_N[mask_solver])
    )

    ax.set_xticks(N_all)
    ax.set_xticklabels(N_all)

    ax.set_ylim(bottom=0)

    ax.grid(
        True,
        which="both",
        alpha=0.3
    )

    ax.legend(
        title="MPI Ranks",
        bbox_to_anchor=(1.02, 1),
        loc="upper left"
    )

    plt.tight_layout()

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = figureDirectory / "Plot_29_JPCG_Timing_Variability"

    plt.savefig(
        str(filename) + ".pdf",
        bbox_inches="tight"
    )

    plt.savefig(
        str(filename) + ".png",
        dpi=300,
        bbox_inches="tight"
    )

    if SHOW_PLOTS:
        plt.show()

    plt.close(fig)

    # --------------------------------------------------------
    # Print benchmark reliability statistics
    # --------------------------------------------------------

    print("================================================")
    print("          JPCG BENCHMARK RELIABILITY")
    print("================================================")

    if len(all_cv_values) > 0:

        all_cv_values = np.array(all_cv_values)

        print(f"Benchmark configurations: {len(all_cv_values)}")

        print(
            f"Mean CV:                  "
            f"{np.mean(all_cv_values):.4f}%"
        )

        print(
            f"Median CV:                "
            f"{np.median(all_cv_values):.4f}%"
        )

        print(
            f"Maximum CV:               "
            f"{max_cv:.4f}%"
        )

        print(f"Maximum CV resolution:    {max_N}")
        print(f"Maximum CV MPI ranks:     {max_P}")

        print(
            f"Configurations above 5%:  "
            f"{np.sum(all_cv_values > 5.0)}"
        )

        print(
            f"Configurations above 10%: "
            f"{np.sum(all_cv_values > 10.0)}"
        )

    else:

        print("Insufficient repeated benchmark measurements.")

    print("================================================")

# ============================================================
# Visualization completion
# ============================================================

print("================================================")
print("          VISUALIZATION COMPLETE")
print("================================================")

print(f"Data directory:   {dataDirectory}")
print(f"Figure directory: {figureDirectory}")
print(f"Display figures:  {SHOW_PLOTS}")

print("================================================")