import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import ScalarFormatter
from pathlib import Path

# ============================================================
# Configuration
# ============================================================

USE_CLUSTER = True
SHOW_PLOTS = True

# ============================================================
# Numerical convergence
# ============================================================

PLOT_1 = False
PLOT_2 = False

# ============================================================
# Computational performance
# ============================================================

PLOT_3 = False
PLOT_4 = False
PLOT_5 = False
PLOT_6 = False
PLOT_7 = False
PLOT_8 = False

PERFORMANCE_OVERLAP = 0
PERFORMANCE_COARSE_N = 15


# ============================================================
# Weak scaling: configuration
# ============================================================

PLOT_9 = False
PLOT_10 = False

WEAK_SCALING_OVERLAP = 0
WEAK_SCALING_S_VALUES = [8, 16, 32]

# ============================================================
# Communication-computation overlap
# ============================================================

PLOT_11 = False
PLOT_12 = False
PLOT_13 = False

OVERLAP_COARSE_N = 15

# ============================================================
# Coarse-grid preconditioner analysis
# ============================================================

PLOT_14 = False
PLOT_15 = False
PLOT_16 = False
PLOT_17 = False

COARSE_ANALYSIS_OVERLAP = 0
COARSE_ANALYSIS_RANKS = [8, 64]

# ============================================================
# Detailed timing analysis
# ============================================================

PLOT_18 = False
PLOT_19 = False
PLOT_20 = False

TIMING_OVERLAP = 0

TIMING_N_VALUES = [127, 511]

TIMING_P_VALUES = [8, 16, 32, 64, 128]

TIMING_COARSE_N = 15

TIMING_CONSTRUCTION_RANKS = [8, 64]

TIMING_PRECONDITIONER_RANKS = [8, 64]

# ============================================================
# Overall algorithmic performance
# ============================================================

PLOT_21 = True
PLOT_22 = True

AMORTIZATION_OVERLAP = 0

AMORTIZATION_RANKS = [8, 64]

AMORTIZATION_CASES = [
    (127, 8),
    (511, 64)
]

AMORTIZATION_MAX_SOLVES = 10000

# Place this script in the Project_2 root directory.
baseDirectory = Path(__file__).resolve().parent

if USE_CLUSTER:
    dataDirectory = baseDirectory / "results_cluster"
    figureDirectory = baseDirectory / "figures/cluster"
else:
    dataDirectory = baseDirectory / "results_local"
    figureDirectory = baseDirectory / "figures/local"

figureDirectory.mkdir(parents=True, exist_ok=True)


# ============================================================
# Load campaign data
# ============================================================

def load_data(filename):

    path = dataDirectory / filename

    if not path.is_file():
        raise FileNotFoundError(f"Missing campaign CSV: {path}")

    data = np.genfromtxt(
        path,
        delimiter=",",
        names=True,
        dtype=None,
        encoding="utf-8",
        ndmin=1
    )

    # Retain successful simulations satisfying the requested tolerance
    mask = (
        (data["converged"] == 1) &
        (data["exit_code"] == 0) &
        np.isfinite(data["relative_residual"]) &
        (data["relative_residual"] <= data["target_tol"])
    )

    if np.count_nonzero(~mask):
        print(f"[WARNING] {filename}: excluded {np.count_nonzero(~mask)} invalid rows")

    return data[mask]


# ============================================================
# Load Parallel Validation Data
# ============================================================

validation_data = load_data("validation.csv")

# Extract problem information
validation_campaign = validation_data["campaign"]
validation_raw_file = validation_data["raw_file"]
validation_nx = validation_data["nx"]
validation_ny = validation_data["ny"]
validation_nz = validation_data["nz"]
validation_fine_unknowns = validation_data["fine_unknowns"]

# Extract processor information
validation_ranks = validation_data["ranks"]
validation_px = validation_data["px"]
validation_py = validation_data["py"]
validation_pz = validation_data["pz"]
validation_unknowns_per_rank = validation_data["unknowns_per_rank"]

# Extract solver configuration
validation_overlap = validation_data["overlap"]
validation_coarse = validation_data["coarse"]
validation_s = validation_data["s"]
validation_rhs = validation_data["rhs"]
validation_target_tol = validation_data["target_tol"]
validation_maxit = validation_data["maxit"]
validation_repetition = validation_data["repetition"]

# Extract coarse-grid information
validation_ncx = validation_data["ncx"]
validation_ncy = validation_data["ncy"]
validation_ncz = validation_data["ncz"]
validation_coarse_unknowns = validation_data["coarse_unknowns"]

# Extract numerical results
validation_iterations = validation_data["iterations"]
validation_relative_residual = validation_data["relative_residual"]
validation_rms_error = validation_data["rms_error"]
validation_converged = validation_data["converged"]
validation_exit_code = validation_data["exit_code"]

# Extract main execution times
validation_solve_time = validation_data["solve_time"]
validation_coarse_setup_time = validation_data["coarse_setup_time"]
validation_total_time = validation_data["total_time"]
validation_time_per_iteration = validation_data["time_per_iteration"]

# Extract function call counts
validation_calls_halo = validation_data["calls_halo"]
validation_calls_allreduce_sum = validation_data["calls_allreduce_sum"]
validation_calls_allreduce_max = validation_data["calls_allreduce_max"]
validation_calls_preconditioner = validation_data["calls_preconditioner"]
validation_calls_matvec = validation_data["calls_matvec"]
validation_calls_dot = validation_data["calls_dot"]
validation_calls_vector = validation_data["calls_vector"]

# Extract communication timing information
validation_communication_halo_avg = validation_data["communication_halo_avg"]
validation_communication_halo_max = validation_data["communication_halo_max"]
validation_communication_halo_pct = validation_data["communication_halo_pct"]
validation_communication_halo_wait_avg = validation_data["communication_halo_wait_avg"]
validation_communication_halo_wait_max = validation_data["communication_halo_wait_max"]
validation_communication_halo_wait_pct = validation_data["communication_halo_wait_pct"]
validation_communication_allreduce_sum_avg = validation_data["communication_allreduce_sum_avg"]
validation_communication_allreduce_sum_max = validation_data["communication_allreduce_sum_max"]
validation_communication_allreduce_sum_pct = validation_data["communication_allreduce_sum_pct"]
validation_communication_allreduce_max_avg = validation_data["communication_allreduce_max_avg"]
validation_communication_allreduce_max_max = validation_data["communication_allreduce_max_max"]
validation_communication_allreduce_max_pct = validation_data["communication_allreduce_max_pct"]
validation_communication_preconditioner_avg = validation_data["communication_preconditioner_avg"]
validation_communication_preconditioner_max = validation_data["communication_preconditioner_max"]
validation_communication_preconditioner_pct = validation_data["communication_preconditioner_pct"]

# Extract computation timing information
validation_computation_preconditioner_avg = validation_data["computation_preconditioner_avg"]
validation_computation_preconditioner_max = validation_data["computation_preconditioner_max"]
validation_computation_preconditioner_pct = validation_data["computation_preconditioner_pct"]
validation_computation_matvec_avg = validation_data["computation_matvec_avg"]
validation_computation_matvec_max = validation_data["computation_matvec_max"]
validation_computation_matvec_pct = validation_data["computation_matvec_pct"]
validation_computation_interior_avg = validation_data["computation_interior_avg"]
validation_computation_interior_max = validation_data["computation_interior_max"]
validation_computation_interior_pct = validation_data["computation_interior_pct"]
validation_computation_boundary_avg = validation_data["computation_boundary_avg"]
validation_computation_boundary_max = validation_data["computation_boundary_max"]
validation_computation_boundary_pct = validation_data["computation_boundary_pct"]
validation_computation_dot_avg = validation_data["computation_dot_avg"]
validation_computation_dot_max = validation_data["computation_dot_max"]
validation_computation_dot_pct = validation_data["computation_dot_pct"]
validation_computation_vector_avg = validation_data["computation_vector_avg"]
validation_computation_vector_max = validation_data["computation_vector_max"]
validation_computation_vector_pct = validation_data["computation_vector_pct"]

# Extract solve timing information
validation_solve_other_avg = validation_data["solve_other_avg"]
validation_solve_other_max = validation_data["solve_other_max"]
validation_solve_other_pct = validation_data["solve_other_pct"]
validation_solve_total_avg = validation_data["solve_total_avg"]
validation_solve_total_max = validation_data["solve_total_max"]
validation_solve_total_pct = validation_data["solve_total_pct"]

# Extract additional timing information
validation_additional_initialization_avg = validation_data["additional_initialization_avg"]
validation_additional_initialization_max = validation_data["additional_initialization_max"]
validation_additional_initialization_pct = validation_data["additional_initialization_pct"]
validation_additional_cleanup_avg = validation_data["additional_cleanup_avg"]
validation_additional_cleanup_max = validation_data["additional_cleanup_max"]
validation_additional_cleanup_pct = validation_data["additional_cleanup_pct"]

# Extract construction timing information
validation_construction_allocation_avg = validation_data["construction_allocation_avg"]
validation_construction_allocation_max = validation_data["construction_allocation_max"]
validation_construction_allocation_pct = validation_data["construction_allocation_pct"]
validation_construction_assembly_avg = validation_data["construction_assembly_avg"]
validation_construction_assembly_max = validation_data["construction_assembly_max"]
validation_construction_assembly_pct = validation_data["construction_assembly_pct"]
validation_construction_J_avg = validation_data["construction_J_avg"]
validation_construction_J_max = validation_data["construction_J_max"]
validation_construction_J_pct = validation_data["construction_J_pct"]
validation_construction_J_comp_avg = validation_data["construction_J_comp_avg"]
validation_construction_J_comp_max = validation_data["construction_J_comp_max"]
validation_construction_J_comp_pct = validation_data["construction_J_comp_pct"]
validation_construction_J_comm_avg = validation_data["construction_J_comm_avg"]
validation_construction_J_comm_max = validation_data["construction_J_comm_max"]
validation_construction_J_comm_pct = validation_data["construction_J_comm_pct"]
validation_construction_matvec_avg = validation_data["construction_matvec_avg"]
validation_construction_matvec_max = validation_data["construction_matvec_max"]
validation_construction_matvec_pct = validation_data["construction_matvec_pct"]
validation_construction_matvec_comp_avg = validation_data["construction_matvec_comp_avg"]
validation_construction_matvec_comp_max = validation_data["construction_matvec_comp_max"]
validation_construction_matvec_comp_pct = validation_data["construction_matvec_comp_pct"]
validation_construction_matvec_comm_avg = validation_data["construction_matvec_comm_avg"]
validation_construction_matvec_comm_max = validation_data["construction_matvec_comm_max"]
validation_construction_matvec_comm_pct = validation_data["construction_matvec_comm_pct"]
validation_construction_JT_avg = validation_data["construction_JT_avg"]
validation_construction_JT_max = validation_data["construction_JT_max"]
validation_construction_JT_pct = validation_data["construction_JT_pct"]
validation_construction_JT_comp_avg = validation_data["construction_JT_comp_avg"]
validation_construction_JT_comp_max = validation_data["construction_JT_comp_max"]
validation_construction_JT_comp_pct = validation_data["construction_JT_comp_pct"]
validation_construction_JT_comm_avg = validation_data["construction_JT_comm_avg"]
validation_construction_JT_comm_max = validation_data["construction_JT_comm_max"]
validation_construction_JT_comm_pct = validation_data["construction_JT_comm_pct"]
validation_construction_column_reduction_avg = validation_data["construction_column_reduction_avg"]
validation_construction_column_reduction_max = validation_data["construction_column_reduction_max"]
validation_construction_column_reduction_pct = validation_data["construction_column_reduction_pct"]
validation_construction_assembly_other_avg = validation_data["construction_assembly_other_avg"]
validation_construction_assembly_other_max = validation_data["construction_assembly_other_max"]
validation_construction_assembly_other_pct = validation_data["construction_assembly_other_pct"]
validation_construction_factorization_avg = validation_data["construction_factorization_avg"]
validation_construction_factorization_max = validation_data["construction_factorization_max"]
validation_construction_factorization_pct = validation_data["construction_factorization_pct"]
validation_construction_inversion_avg = validation_data["construction_inversion_avg"]
validation_construction_inversion_max = validation_data["construction_inversion_max"]
validation_construction_inversion_pct = validation_data["construction_inversion_pct"]
validation_construction_symmetry_avg = validation_data["construction_symmetry_avg"]
validation_construction_symmetry_max = validation_data["construction_symmetry_max"]
validation_construction_symmetry_pct = validation_data["construction_symmetry_pct"]
validation_construction_distribution_avg = validation_data["construction_distribution_avg"]
validation_construction_distribution_max = validation_data["construction_distribution_max"]
validation_construction_distribution_pct = validation_data["construction_distribution_pct"]
validation_construction_distribution_comm_avg = validation_data["construction_distribution_comm_avg"]
validation_construction_distribution_comm_max = validation_data["construction_distribution_comm_max"]
validation_construction_distribution_comm_pct = validation_data["construction_distribution_comm_pct"]
validation_construction_distribution_comp_avg = validation_data["construction_distribution_comp_avg"]
validation_construction_distribution_comp_max = validation_data["construction_distribution_comp_max"]
validation_construction_distribution_comp_pct = validation_data["construction_distribution_comp_pct"]
validation_construction_cleanup_avg = validation_data["construction_cleanup_avg"]
validation_construction_cleanup_max = validation_data["construction_cleanup_max"]
validation_construction_cleanup_pct = validation_data["construction_cleanup_pct"]
validation_construction_other_avg = validation_data["construction_other_avg"]
validation_construction_other_max = validation_data["construction_other_max"]
validation_construction_other_pct = validation_data["construction_other_pct"]
validation_construction_total_avg = validation_data["construction_total_avg"]
validation_construction_total_max = validation_data["construction_total_max"]
validation_construction_total_pct = validation_data["construction_total_pct"]

# Extract coarse timing information
validation_coarse_jacobi_avg = validation_data["coarse_jacobi_avg"]
validation_coarse_jacobi_max = validation_data["coarse_jacobi_max"]
validation_coarse_jacobi_pct = validation_data["coarse_jacobi_pct"]
validation_coarse_JT_avg = validation_data["coarse_JT_avg"]
validation_coarse_JT_max = validation_data["coarse_JT_max"]
validation_coarse_JT_pct = validation_data["coarse_JT_pct"]
validation_coarse_JT_comp_avg = validation_data["coarse_JT_comp_avg"]
validation_coarse_JT_comp_max = validation_data["coarse_JT_comp_max"]
validation_coarse_JT_comp_pct = validation_data["coarse_JT_comp_pct"]
validation_coarse_JT_comm_avg = validation_data["coarse_JT_comm_avg"]
validation_coarse_JT_comm_max = validation_data["coarse_JT_comm_max"]
validation_coarse_JT_comm_pct = validation_data["coarse_JT_comm_pct"]
validation_coarse_inverse_avg = validation_data["coarse_inverse_avg"]
validation_coarse_inverse_max = validation_data["coarse_inverse_max"]
validation_coarse_inverse_pct = validation_data["coarse_inverse_pct"]
validation_coarse_inverse_comp_avg = validation_data["coarse_inverse_comp_avg"]
validation_coarse_inverse_comp_max = validation_data["coarse_inverse_comp_max"]
validation_coarse_inverse_comp_pct = validation_data["coarse_inverse_comp_pct"]
validation_coarse_inverse_comm_avg = validation_data["coarse_inverse_comm_avg"]
validation_coarse_inverse_comm_max = validation_data["coarse_inverse_comm_max"]
validation_coarse_inverse_comm_pct = validation_data["coarse_inverse_comm_pct"]
validation_coarse_J_avg = validation_data["coarse_J_avg"]
validation_coarse_J_max = validation_data["coarse_J_max"]
validation_coarse_J_pct = validation_data["coarse_J_pct"]
validation_coarse_J_comp_avg = validation_data["coarse_J_comp_avg"]
validation_coarse_J_comp_max = validation_data["coarse_J_comp_max"]
validation_coarse_J_comp_pct = validation_data["coarse_J_comp_pct"]
validation_coarse_J_comm_avg = validation_data["coarse_J_comm_avg"]
validation_coarse_J_comm_max = validation_data["coarse_J_comm_max"]
validation_coarse_J_comm_pct = validation_data["coarse_J_comm_pct"]
validation_coarse_addition_avg = validation_data["coarse_addition_avg"]
validation_coarse_addition_max = validation_data["coarse_addition_max"]
validation_coarse_addition_pct = validation_data["coarse_addition_pct"]
validation_coarse_total_avg = validation_data["coarse_total_avg"]
validation_coarse_total_max = validation_data["coarse_total_max"]
validation_coarse_total_pct = validation_data["coarse_total_pct"]

# Extract derived timing information
validation_communication_total_avg = validation_data["communication_total_avg"]
validation_computation_total_avg = validation_data["computation_total_avg"]
validation_timing_accounted_avg = validation_data["timing_accounted_avg"]
validation_timing_accounting_error = validation_data["timing_accounting_error"]

# Grid spacing on the unit cube
validation_hx = 1.0 / (validation_nx + 1)
validation_hy = 1.0 / (validation_ny + 1)
validation_hz = 1.0 / (validation_nz + 1)


# ============================================================
# Load Spatial Convergence Data
# ============================================================

spatial_data = load_data("spatial_convergence.csv")

# Extract problem information
spatial_campaign = spatial_data["campaign"]
spatial_raw_file = spatial_data["raw_file"]
spatial_nx = spatial_data["nx"]
spatial_ny = spatial_data["ny"]
spatial_nz = spatial_data["nz"]
spatial_fine_unknowns = spatial_data["fine_unknowns"]

# Extract processor information
spatial_ranks = spatial_data["ranks"]
spatial_px = spatial_data["px"]
spatial_py = spatial_data["py"]
spatial_pz = spatial_data["pz"]
spatial_unknowns_per_rank = spatial_data["unknowns_per_rank"]

# Extract solver configuration
spatial_overlap = spatial_data["overlap"]
spatial_coarse = spatial_data["coarse"]
spatial_s = spatial_data["s"]
spatial_rhs = spatial_data["rhs"]
spatial_target_tol = spatial_data["target_tol"]
spatial_maxit = spatial_data["maxit"]
spatial_repetition = spatial_data["repetition"]

# Extract coarse-grid information
spatial_ncx = spatial_data["ncx"]
spatial_ncy = spatial_data["ncy"]
spatial_ncz = spatial_data["ncz"]
spatial_coarse_unknowns = spatial_data["coarse_unknowns"]

# Extract numerical results
spatial_iterations = spatial_data["iterations"]
spatial_relative_residual = spatial_data["relative_residual"]
spatial_rms_error = spatial_data["rms_error"]
spatial_converged = spatial_data["converged"]
spatial_exit_code = spatial_data["exit_code"]

# Extract main execution times
spatial_solve_time = spatial_data["solve_time"]
spatial_coarse_setup_time = spatial_data["coarse_setup_time"]
spatial_total_time = spatial_data["total_time"]
spatial_time_per_iteration = spatial_data["time_per_iteration"]

# Extract function call counts
spatial_calls_halo = spatial_data["calls_halo"]
spatial_calls_allreduce_sum = spatial_data["calls_allreduce_sum"]
spatial_calls_allreduce_max = spatial_data["calls_allreduce_max"]
spatial_calls_preconditioner = spatial_data["calls_preconditioner"]
spatial_calls_matvec = spatial_data["calls_matvec"]
spatial_calls_dot = spatial_data["calls_dot"]
spatial_calls_vector = spatial_data["calls_vector"]

# Extract communication timing information
spatial_communication_halo_avg = spatial_data["communication_halo_avg"]
spatial_communication_halo_max = spatial_data["communication_halo_max"]
spatial_communication_halo_pct = spatial_data["communication_halo_pct"]
spatial_communication_halo_wait_avg = spatial_data["communication_halo_wait_avg"]
spatial_communication_halo_wait_max = spatial_data["communication_halo_wait_max"]
spatial_communication_halo_wait_pct = spatial_data["communication_halo_wait_pct"]
spatial_communication_allreduce_sum_avg = spatial_data["communication_allreduce_sum_avg"]
spatial_communication_allreduce_sum_max = spatial_data["communication_allreduce_sum_max"]
spatial_communication_allreduce_sum_pct = spatial_data["communication_allreduce_sum_pct"]
spatial_communication_allreduce_max_avg = spatial_data["communication_allreduce_max_avg"]
spatial_communication_allreduce_max_max = spatial_data["communication_allreduce_max_max"]
spatial_communication_allreduce_max_pct = spatial_data["communication_allreduce_max_pct"]
spatial_communication_preconditioner_avg = spatial_data["communication_preconditioner_avg"]
spatial_communication_preconditioner_max = spatial_data["communication_preconditioner_max"]
spatial_communication_preconditioner_pct = spatial_data["communication_preconditioner_pct"]

# Extract computation timing information
spatial_computation_preconditioner_avg = spatial_data["computation_preconditioner_avg"]
spatial_computation_preconditioner_max = spatial_data["computation_preconditioner_max"]
spatial_computation_preconditioner_pct = spatial_data["computation_preconditioner_pct"]
spatial_computation_matvec_avg = spatial_data["computation_matvec_avg"]
spatial_computation_matvec_max = spatial_data["computation_matvec_max"]
spatial_computation_matvec_pct = spatial_data["computation_matvec_pct"]
spatial_computation_interior_avg = spatial_data["computation_interior_avg"]
spatial_computation_interior_max = spatial_data["computation_interior_max"]
spatial_computation_interior_pct = spatial_data["computation_interior_pct"]
spatial_computation_boundary_avg = spatial_data["computation_boundary_avg"]
spatial_computation_boundary_max = spatial_data["computation_boundary_max"]
spatial_computation_boundary_pct = spatial_data["computation_boundary_pct"]
spatial_computation_dot_avg = spatial_data["computation_dot_avg"]
spatial_computation_dot_max = spatial_data["computation_dot_max"]
spatial_computation_dot_pct = spatial_data["computation_dot_pct"]
spatial_computation_vector_avg = spatial_data["computation_vector_avg"]
spatial_computation_vector_max = spatial_data["computation_vector_max"]
spatial_computation_vector_pct = spatial_data["computation_vector_pct"]

# Extract solve timing information
spatial_solve_other_avg = spatial_data["solve_other_avg"]
spatial_solve_other_max = spatial_data["solve_other_max"]
spatial_solve_other_pct = spatial_data["solve_other_pct"]
spatial_solve_total_avg = spatial_data["solve_total_avg"]
spatial_solve_total_max = spatial_data["solve_total_max"]
spatial_solve_total_pct = spatial_data["solve_total_pct"]

# Extract additional timing information
spatial_additional_initialization_avg = spatial_data["additional_initialization_avg"]
spatial_additional_initialization_max = spatial_data["additional_initialization_max"]
spatial_additional_initialization_pct = spatial_data["additional_initialization_pct"]
spatial_additional_cleanup_avg = spatial_data["additional_cleanup_avg"]
spatial_additional_cleanup_max = spatial_data["additional_cleanup_max"]
spatial_additional_cleanup_pct = spatial_data["additional_cleanup_pct"]

# Extract construction timing information
spatial_construction_allocation_avg = spatial_data["construction_allocation_avg"]
spatial_construction_allocation_max = spatial_data["construction_allocation_max"]
spatial_construction_allocation_pct = spatial_data["construction_allocation_pct"]
spatial_construction_assembly_avg = spatial_data["construction_assembly_avg"]
spatial_construction_assembly_max = spatial_data["construction_assembly_max"]
spatial_construction_assembly_pct = spatial_data["construction_assembly_pct"]
spatial_construction_J_avg = spatial_data["construction_J_avg"]
spatial_construction_J_max = spatial_data["construction_J_max"]
spatial_construction_J_pct = spatial_data["construction_J_pct"]
spatial_construction_J_comp_avg = spatial_data["construction_J_comp_avg"]
spatial_construction_J_comp_max = spatial_data["construction_J_comp_max"]
spatial_construction_J_comp_pct = spatial_data["construction_J_comp_pct"]
spatial_construction_J_comm_avg = spatial_data["construction_J_comm_avg"]
spatial_construction_J_comm_max = spatial_data["construction_J_comm_max"]
spatial_construction_J_comm_pct = spatial_data["construction_J_comm_pct"]
spatial_construction_matvec_avg = spatial_data["construction_matvec_avg"]
spatial_construction_matvec_max = spatial_data["construction_matvec_max"]
spatial_construction_matvec_pct = spatial_data["construction_matvec_pct"]
spatial_construction_matvec_comp_avg = spatial_data["construction_matvec_comp_avg"]
spatial_construction_matvec_comp_max = spatial_data["construction_matvec_comp_max"]
spatial_construction_matvec_comp_pct = spatial_data["construction_matvec_comp_pct"]
spatial_construction_matvec_comm_avg = spatial_data["construction_matvec_comm_avg"]
spatial_construction_matvec_comm_max = spatial_data["construction_matvec_comm_max"]
spatial_construction_matvec_comm_pct = spatial_data["construction_matvec_comm_pct"]
spatial_construction_JT_avg = spatial_data["construction_JT_avg"]
spatial_construction_JT_max = spatial_data["construction_JT_max"]
spatial_construction_JT_pct = spatial_data["construction_JT_pct"]
spatial_construction_JT_comp_avg = spatial_data["construction_JT_comp_avg"]
spatial_construction_JT_comp_max = spatial_data["construction_JT_comp_max"]
spatial_construction_JT_comp_pct = spatial_data["construction_JT_comp_pct"]
spatial_construction_JT_comm_avg = spatial_data["construction_JT_comm_avg"]
spatial_construction_JT_comm_max = spatial_data["construction_JT_comm_max"]
spatial_construction_JT_comm_pct = spatial_data["construction_JT_comm_pct"]
spatial_construction_column_reduction_avg = spatial_data["construction_column_reduction_avg"]
spatial_construction_column_reduction_max = spatial_data["construction_column_reduction_max"]
spatial_construction_column_reduction_pct = spatial_data["construction_column_reduction_pct"]
spatial_construction_assembly_other_avg = spatial_data["construction_assembly_other_avg"]
spatial_construction_assembly_other_max = spatial_data["construction_assembly_other_max"]
spatial_construction_assembly_other_pct = spatial_data["construction_assembly_other_pct"]
spatial_construction_factorization_avg = spatial_data["construction_factorization_avg"]
spatial_construction_factorization_max = spatial_data["construction_factorization_max"]
spatial_construction_factorization_pct = spatial_data["construction_factorization_pct"]
spatial_construction_inversion_avg = spatial_data["construction_inversion_avg"]
spatial_construction_inversion_max = spatial_data["construction_inversion_max"]
spatial_construction_inversion_pct = spatial_data["construction_inversion_pct"]
spatial_construction_symmetry_avg = spatial_data["construction_symmetry_avg"]
spatial_construction_symmetry_max = spatial_data["construction_symmetry_max"]
spatial_construction_symmetry_pct = spatial_data["construction_symmetry_pct"]
spatial_construction_distribution_avg = spatial_data["construction_distribution_avg"]
spatial_construction_distribution_max = spatial_data["construction_distribution_max"]
spatial_construction_distribution_pct = spatial_data["construction_distribution_pct"]
spatial_construction_distribution_comm_avg = spatial_data["construction_distribution_comm_avg"]
spatial_construction_distribution_comm_max = spatial_data["construction_distribution_comm_max"]
spatial_construction_distribution_comm_pct = spatial_data["construction_distribution_comm_pct"]
spatial_construction_distribution_comp_avg = spatial_data["construction_distribution_comp_avg"]
spatial_construction_distribution_comp_max = spatial_data["construction_distribution_comp_max"]
spatial_construction_distribution_comp_pct = spatial_data["construction_distribution_comp_pct"]
spatial_construction_cleanup_avg = spatial_data["construction_cleanup_avg"]
spatial_construction_cleanup_max = spatial_data["construction_cleanup_max"]
spatial_construction_cleanup_pct = spatial_data["construction_cleanup_pct"]
spatial_construction_other_avg = spatial_data["construction_other_avg"]
spatial_construction_other_max = spatial_data["construction_other_max"]
spatial_construction_other_pct = spatial_data["construction_other_pct"]
spatial_construction_total_avg = spatial_data["construction_total_avg"]
spatial_construction_total_max = spatial_data["construction_total_max"]
spatial_construction_total_pct = spatial_data["construction_total_pct"]

# Extract coarse timing information
spatial_coarse_jacobi_avg = spatial_data["coarse_jacobi_avg"]
spatial_coarse_jacobi_max = spatial_data["coarse_jacobi_max"]
spatial_coarse_jacobi_pct = spatial_data["coarse_jacobi_pct"]
spatial_coarse_JT_avg = spatial_data["coarse_JT_avg"]
spatial_coarse_JT_max = spatial_data["coarse_JT_max"]
spatial_coarse_JT_pct = spatial_data["coarse_JT_pct"]
spatial_coarse_JT_comp_avg = spatial_data["coarse_JT_comp_avg"]
spatial_coarse_JT_comp_max = spatial_data["coarse_JT_comp_max"]
spatial_coarse_JT_comp_pct = spatial_data["coarse_JT_comp_pct"]
spatial_coarse_JT_comm_avg = spatial_data["coarse_JT_comm_avg"]
spatial_coarse_JT_comm_max = spatial_data["coarse_JT_comm_max"]
spatial_coarse_JT_comm_pct = spatial_data["coarse_JT_comm_pct"]
spatial_coarse_inverse_avg = spatial_data["coarse_inverse_avg"]
spatial_coarse_inverse_max = spatial_data["coarse_inverse_max"]
spatial_coarse_inverse_pct = spatial_data["coarse_inverse_pct"]
spatial_coarse_inverse_comp_avg = spatial_data["coarse_inverse_comp_avg"]
spatial_coarse_inverse_comp_max = spatial_data["coarse_inverse_comp_max"]
spatial_coarse_inverse_comp_pct = spatial_data["coarse_inverse_comp_pct"]
spatial_coarse_inverse_comm_avg = spatial_data["coarse_inverse_comm_avg"]
spatial_coarse_inverse_comm_max = spatial_data["coarse_inverse_comm_max"]
spatial_coarse_inverse_comm_pct = spatial_data["coarse_inverse_comm_pct"]
spatial_coarse_J_avg = spatial_data["coarse_J_avg"]
spatial_coarse_J_max = spatial_data["coarse_J_max"]
spatial_coarse_J_pct = spatial_data["coarse_J_pct"]
spatial_coarse_J_comp_avg = spatial_data["coarse_J_comp_avg"]
spatial_coarse_J_comp_max = spatial_data["coarse_J_comp_max"]
spatial_coarse_J_comp_pct = spatial_data["coarse_J_comp_pct"]
spatial_coarse_J_comm_avg = spatial_data["coarse_J_comm_avg"]
spatial_coarse_J_comm_max = spatial_data["coarse_J_comm_max"]
spatial_coarse_J_comm_pct = spatial_data["coarse_J_comm_pct"]
spatial_coarse_addition_avg = spatial_data["coarse_addition_avg"]
spatial_coarse_addition_max = spatial_data["coarse_addition_max"]
spatial_coarse_addition_pct = spatial_data["coarse_addition_pct"]
spatial_coarse_total_avg = spatial_data["coarse_total_avg"]
spatial_coarse_total_max = spatial_data["coarse_total_max"]
spatial_coarse_total_pct = spatial_data["coarse_total_pct"]

# Extract derived timing information
spatial_communication_total_avg = spatial_data["communication_total_avg"]
spatial_computation_total_avg = spatial_data["computation_total_avg"]
spatial_timing_accounted_avg = spatial_data["timing_accounted_avg"]
spatial_timing_accounting_error = spatial_data["timing_accounting_error"]

# Grid spacing on the unit cube
spatial_hx = 1.0 / (spatial_nx + 1)
spatial_hy = 1.0 / (spatial_ny + 1)
spatial_hz = 1.0 / (spatial_nz + 1)


# ============================================================
# Load Weak Scaling Data
# ============================================================

weak_data = load_data("weak_scaling.csv")

# Extract problem information
weak_campaign = weak_data["campaign"]
weak_raw_file = weak_data["raw_file"]
weak_nx = weak_data["nx"]
weak_ny = weak_data["ny"]
weak_nz = weak_data["nz"]
weak_fine_unknowns = weak_data["fine_unknowns"]

# Extract processor information
weak_ranks = weak_data["ranks"]
weak_px = weak_data["px"]
weak_py = weak_data["py"]
weak_pz = weak_data["pz"]
weak_unknowns_per_rank = weak_data["unknowns_per_rank"]

# Extract solver configuration
weak_overlap = weak_data["overlap"]
weak_coarse = weak_data["coarse"]
weak_s = weak_data["s"]
weak_rhs = weak_data["rhs"]
weak_target_tol = weak_data["target_tol"]
weak_maxit = weak_data["maxit"]
weak_repetition = weak_data["repetition"]

# Extract coarse-grid information
weak_ncx = weak_data["ncx"]
weak_ncy = weak_data["ncy"]
weak_ncz = weak_data["ncz"]
weak_coarse_unknowns = weak_data["coarse_unknowns"]

# Extract numerical results
weak_iterations = weak_data["iterations"]
weak_relative_residual = weak_data["relative_residual"]
weak_rms_error = weak_data["rms_error"]
weak_converged = weak_data["converged"]
weak_exit_code = weak_data["exit_code"]

# Extract main execution times
weak_solve_time = weak_data["solve_time"]
weak_coarse_setup_time = weak_data["coarse_setup_time"]
weak_total_time = weak_data["total_time"]
weak_time_per_iteration = weak_data["time_per_iteration"]

# Extract function call counts
weak_calls_halo = weak_data["calls_halo"]
weak_calls_allreduce_sum = weak_data["calls_allreduce_sum"]
weak_calls_allreduce_max = weak_data["calls_allreduce_max"]
weak_calls_preconditioner = weak_data["calls_preconditioner"]
weak_calls_matvec = weak_data["calls_matvec"]
weak_calls_dot = weak_data["calls_dot"]
weak_calls_vector = weak_data["calls_vector"]

# Extract communication timing information
weak_communication_halo_avg = weak_data["communication_halo_avg"]
weak_communication_halo_max = weak_data["communication_halo_max"]
weak_communication_halo_pct = weak_data["communication_halo_pct"]
weak_communication_halo_wait_avg = weak_data["communication_halo_wait_avg"]
weak_communication_halo_wait_max = weak_data["communication_halo_wait_max"]
weak_communication_halo_wait_pct = weak_data["communication_halo_wait_pct"]
weak_communication_allreduce_sum_avg = weak_data["communication_allreduce_sum_avg"]
weak_communication_allreduce_sum_max = weak_data["communication_allreduce_sum_max"]
weak_communication_allreduce_sum_pct = weak_data["communication_allreduce_sum_pct"]
weak_communication_allreduce_max_avg = weak_data["communication_allreduce_max_avg"]
weak_communication_allreduce_max_max = weak_data["communication_allreduce_max_max"]
weak_communication_allreduce_max_pct = weak_data["communication_allreduce_max_pct"]
weak_communication_preconditioner_avg = weak_data["communication_preconditioner_avg"]
weak_communication_preconditioner_max = weak_data["communication_preconditioner_max"]
weak_communication_preconditioner_pct = weak_data["communication_preconditioner_pct"]

# Extract computation timing information
weak_computation_preconditioner_avg = weak_data["computation_preconditioner_avg"]
weak_computation_preconditioner_max = weak_data["computation_preconditioner_max"]
weak_computation_preconditioner_pct = weak_data["computation_preconditioner_pct"]
weak_computation_matvec_avg = weak_data["computation_matvec_avg"]
weak_computation_matvec_max = weak_data["computation_matvec_max"]
weak_computation_matvec_pct = weak_data["computation_matvec_pct"]
weak_computation_interior_avg = weak_data["computation_interior_avg"]
weak_computation_interior_max = weak_data["computation_interior_max"]
weak_computation_interior_pct = weak_data["computation_interior_pct"]
weak_computation_boundary_avg = weak_data["computation_boundary_avg"]
weak_computation_boundary_max = weak_data["computation_boundary_max"]
weak_computation_boundary_pct = weak_data["computation_boundary_pct"]
weak_computation_dot_avg = weak_data["computation_dot_avg"]
weak_computation_dot_max = weak_data["computation_dot_max"]
weak_computation_dot_pct = weak_data["computation_dot_pct"]
weak_computation_vector_avg = weak_data["computation_vector_avg"]
weak_computation_vector_max = weak_data["computation_vector_max"]
weak_computation_vector_pct = weak_data["computation_vector_pct"]

# Extract solve timing information
weak_solve_other_avg = weak_data["solve_other_avg"]
weak_solve_other_max = weak_data["solve_other_max"]
weak_solve_other_pct = weak_data["solve_other_pct"]
weak_solve_total_avg = weak_data["solve_total_avg"]
weak_solve_total_max = weak_data["solve_total_max"]
weak_solve_total_pct = weak_data["solve_total_pct"]

# Extract additional timing information
weak_additional_initialization_avg = weak_data["additional_initialization_avg"]
weak_additional_initialization_max = weak_data["additional_initialization_max"]
weak_additional_initialization_pct = weak_data["additional_initialization_pct"]
weak_additional_cleanup_avg = weak_data["additional_cleanup_avg"]
weak_additional_cleanup_max = weak_data["additional_cleanup_max"]
weak_additional_cleanup_pct = weak_data["additional_cleanup_pct"]

# Extract construction timing information
weak_construction_allocation_avg = weak_data["construction_allocation_avg"]
weak_construction_allocation_max = weak_data["construction_allocation_max"]
weak_construction_allocation_pct = weak_data["construction_allocation_pct"]
weak_construction_assembly_avg = weak_data["construction_assembly_avg"]
weak_construction_assembly_max = weak_data["construction_assembly_max"]
weak_construction_assembly_pct = weak_data["construction_assembly_pct"]
weak_construction_J_avg = weak_data["construction_J_avg"]
weak_construction_J_max = weak_data["construction_J_max"]
weak_construction_J_pct = weak_data["construction_J_pct"]
weak_construction_J_comp_avg = weak_data["construction_J_comp_avg"]
weak_construction_J_comp_max = weak_data["construction_J_comp_max"]
weak_construction_J_comp_pct = weak_data["construction_J_comp_pct"]
weak_construction_J_comm_avg = weak_data["construction_J_comm_avg"]
weak_construction_J_comm_max = weak_data["construction_J_comm_max"]
weak_construction_J_comm_pct = weak_data["construction_J_comm_pct"]
weak_construction_matvec_avg = weak_data["construction_matvec_avg"]
weak_construction_matvec_max = weak_data["construction_matvec_max"]
weak_construction_matvec_pct = weak_data["construction_matvec_pct"]
weak_construction_matvec_comp_avg = weak_data["construction_matvec_comp_avg"]
weak_construction_matvec_comp_max = weak_data["construction_matvec_comp_max"]
weak_construction_matvec_comp_pct = weak_data["construction_matvec_comp_pct"]
weak_construction_matvec_comm_avg = weak_data["construction_matvec_comm_avg"]
weak_construction_matvec_comm_max = weak_data["construction_matvec_comm_max"]
weak_construction_matvec_comm_pct = weak_data["construction_matvec_comm_pct"]
weak_construction_JT_avg = weak_data["construction_JT_avg"]
weak_construction_JT_max = weak_data["construction_JT_max"]
weak_construction_JT_pct = weak_data["construction_JT_pct"]
weak_construction_JT_comp_avg = weak_data["construction_JT_comp_avg"]
weak_construction_JT_comp_max = weak_data["construction_JT_comp_max"]
weak_construction_JT_comp_pct = weak_data["construction_JT_comp_pct"]
weak_construction_JT_comm_avg = weak_data["construction_JT_comm_avg"]
weak_construction_JT_comm_max = weak_data["construction_JT_comm_max"]
weak_construction_JT_comm_pct = weak_data["construction_JT_comm_pct"]
weak_construction_column_reduction_avg = weak_data["construction_column_reduction_avg"]
weak_construction_column_reduction_max = weak_data["construction_column_reduction_max"]
weak_construction_column_reduction_pct = weak_data["construction_column_reduction_pct"]
weak_construction_assembly_other_avg = weak_data["construction_assembly_other_avg"]
weak_construction_assembly_other_max = weak_data["construction_assembly_other_max"]
weak_construction_assembly_other_pct = weak_data["construction_assembly_other_pct"]
weak_construction_factorization_avg = weak_data["construction_factorization_avg"]
weak_construction_factorization_max = weak_data["construction_factorization_max"]
weak_construction_factorization_pct = weak_data["construction_factorization_pct"]
weak_construction_inversion_avg = weak_data["construction_inversion_avg"]
weak_construction_inversion_max = weak_data["construction_inversion_max"]
weak_construction_inversion_pct = weak_data["construction_inversion_pct"]
weak_construction_symmetry_avg = weak_data["construction_symmetry_avg"]
weak_construction_symmetry_max = weak_data["construction_symmetry_max"]
weak_construction_symmetry_pct = weak_data["construction_symmetry_pct"]
weak_construction_distribution_avg = weak_data["construction_distribution_avg"]
weak_construction_distribution_max = weak_data["construction_distribution_max"]
weak_construction_distribution_pct = weak_data["construction_distribution_pct"]
weak_construction_distribution_comm_avg = weak_data["construction_distribution_comm_avg"]
weak_construction_distribution_comm_max = weak_data["construction_distribution_comm_max"]
weak_construction_distribution_comm_pct = weak_data["construction_distribution_comm_pct"]
weak_construction_distribution_comp_avg = weak_data["construction_distribution_comp_avg"]
weak_construction_distribution_comp_max = weak_data["construction_distribution_comp_max"]
weak_construction_distribution_comp_pct = weak_data["construction_distribution_comp_pct"]
weak_construction_cleanup_avg = weak_data["construction_cleanup_avg"]
weak_construction_cleanup_max = weak_data["construction_cleanup_max"]
weak_construction_cleanup_pct = weak_data["construction_cleanup_pct"]
weak_construction_other_avg = weak_data["construction_other_avg"]
weak_construction_other_max = weak_data["construction_other_max"]
weak_construction_other_pct = weak_data["construction_other_pct"]
weak_construction_total_avg = weak_data["construction_total_avg"]
weak_construction_total_max = weak_data["construction_total_max"]
weak_construction_total_pct = weak_data["construction_total_pct"]

# Extract coarse timing information
weak_coarse_jacobi_avg = weak_data["coarse_jacobi_avg"]
weak_coarse_jacobi_max = weak_data["coarse_jacobi_max"]
weak_coarse_jacobi_pct = weak_data["coarse_jacobi_pct"]
weak_coarse_JT_avg = weak_data["coarse_JT_avg"]
weak_coarse_JT_max = weak_data["coarse_JT_max"]
weak_coarse_JT_pct = weak_data["coarse_JT_pct"]
weak_coarse_JT_comp_avg = weak_data["coarse_JT_comp_avg"]
weak_coarse_JT_comp_max = weak_data["coarse_JT_comp_max"]
weak_coarse_JT_comp_pct = weak_data["coarse_JT_comp_pct"]
weak_coarse_JT_comm_avg = weak_data["coarse_JT_comm_avg"]
weak_coarse_JT_comm_max = weak_data["coarse_JT_comm_max"]
weak_coarse_JT_comm_pct = weak_data["coarse_JT_comm_pct"]
weak_coarse_inverse_avg = weak_data["coarse_inverse_avg"]
weak_coarse_inverse_max = weak_data["coarse_inverse_max"]
weak_coarse_inverse_pct = weak_data["coarse_inverse_pct"]
weak_coarse_inverse_comp_avg = weak_data["coarse_inverse_comp_avg"]
weak_coarse_inverse_comp_max = weak_data["coarse_inverse_comp_max"]
weak_coarse_inverse_comp_pct = weak_data["coarse_inverse_comp_pct"]
weak_coarse_inverse_comm_avg = weak_data["coarse_inverse_comm_avg"]
weak_coarse_inverse_comm_max = weak_data["coarse_inverse_comm_max"]
weak_coarse_inverse_comm_pct = weak_data["coarse_inverse_comm_pct"]
weak_coarse_J_avg = weak_data["coarse_J_avg"]
weak_coarse_J_max = weak_data["coarse_J_max"]
weak_coarse_J_pct = weak_data["coarse_J_pct"]
weak_coarse_J_comp_avg = weak_data["coarse_J_comp_avg"]
weak_coarse_J_comp_max = weak_data["coarse_J_comp_max"]
weak_coarse_J_comp_pct = weak_data["coarse_J_comp_pct"]
weak_coarse_J_comm_avg = weak_data["coarse_J_comm_avg"]
weak_coarse_J_comm_max = weak_data["coarse_J_comm_max"]
weak_coarse_J_comm_pct = weak_data["coarse_J_comm_pct"]
weak_coarse_addition_avg = weak_data["coarse_addition_avg"]
weak_coarse_addition_max = weak_data["coarse_addition_max"]
weak_coarse_addition_pct = weak_data["coarse_addition_pct"]
weak_coarse_total_avg = weak_data["coarse_total_avg"]
weak_coarse_total_max = weak_data["coarse_total_max"]
weak_coarse_total_pct = weak_data["coarse_total_pct"]

# Extract derived timing information
weak_communication_total_avg = weak_data["communication_total_avg"]
weak_computation_total_avg = weak_data["computation_total_avg"]
weak_timing_accounted_avg = weak_data["timing_accounted_avg"]
weak_timing_accounting_error = weak_data["timing_accounting_error"]

# Grid spacing on the unit cube
weak_hx = 1.0 / (weak_nx + 1)
weak_hy = 1.0 / (weak_ny + 1)
weak_hz = 1.0 / (weak_nz + 1)


# ============================================================
# Load Parallel Performance Data
# ============================================================

performance_data = load_data("performance.csv")

# Extract problem information
performance_campaign = performance_data["campaign"]
performance_raw_file = performance_data["raw_file"]
performance_nx = performance_data["nx"]
performance_ny = performance_data["ny"]
performance_nz = performance_data["nz"]
performance_fine_unknowns = performance_data["fine_unknowns"]

# Extract processor information
performance_ranks = performance_data["ranks"]
performance_px = performance_data["px"]
performance_py = performance_data["py"]
performance_pz = performance_data["pz"]
performance_unknowns_per_rank = performance_data["unknowns_per_rank"]

# Extract solver configuration
performance_overlap = performance_data["overlap"]
performance_coarse = performance_data["coarse"]
performance_s = performance_data["s"]
performance_rhs = performance_data["rhs"]
performance_target_tol = performance_data["target_tol"]
performance_maxit = performance_data["maxit"]
performance_repetition = performance_data["repetition"]

# Extract coarse-grid information
performance_ncx = performance_data["ncx"]
performance_ncy = performance_data["ncy"]
performance_ncz = performance_data["ncz"]
performance_coarse_unknowns = performance_data["coarse_unknowns"]

# Extract numerical results
performance_iterations = performance_data["iterations"]
performance_relative_residual = performance_data["relative_residual"]
performance_rms_error = performance_data["rms_error"]
performance_converged = performance_data["converged"]
performance_exit_code = performance_data["exit_code"]

# Extract main execution times
performance_solve_time = performance_data["solve_time"]
performance_coarse_setup_time = performance_data["coarse_setup_time"]
performance_total_time = performance_data["total_time"]
performance_time_per_iteration = performance_data["time_per_iteration"]

# Extract function call counts
performance_calls_halo = performance_data["calls_halo"]
performance_calls_allreduce_sum = performance_data["calls_allreduce_sum"]
performance_calls_allreduce_max = performance_data["calls_allreduce_max"]
performance_calls_preconditioner = performance_data["calls_preconditioner"]
performance_calls_matvec = performance_data["calls_matvec"]
performance_calls_dot = performance_data["calls_dot"]
performance_calls_vector = performance_data["calls_vector"]

# Extract communication timing information
performance_communication_halo_avg = performance_data["communication_halo_avg"]
performance_communication_halo_max = performance_data["communication_halo_max"]
performance_communication_halo_pct = performance_data["communication_halo_pct"]
performance_communication_halo_wait_avg = performance_data["communication_halo_wait_avg"]
performance_communication_halo_wait_max = performance_data["communication_halo_wait_max"]
performance_communication_halo_wait_pct = performance_data["communication_halo_wait_pct"]
performance_communication_allreduce_sum_avg = performance_data["communication_allreduce_sum_avg"]
performance_communication_allreduce_sum_max = performance_data["communication_allreduce_sum_max"]
performance_communication_allreduce_sum_pct = performance_data["communication_allreduce_sum_pct"]
performance_communication_allreduce_max_avg = performance_data["communication_allreduce_max_avg"]
performance_communication_allreduce_max_max = performance_data["communication_allreduce_max_max"]
performance_communication_allreduce_max_pct = performance_data["communication_allreduce_max_pct"]
performance_communication_preconditioner_avg = performance_data["communication_preconditioner_avg"]
performance_communication_preconditioner_max = performance_data["communication_preconditioner_max"]
performance_communication_preconditioner_pct = performance_data["communication_preconditioner_pct"]

# Extract computation timing information
performance_computation_preconditioner_avg = performance_data["computation_preconditioner_avg"]
performance_computation_preconditioner_max = performance_data["computation_preconditioner_max"]
performance_computation_preconditioner_pct = performance_data["computation_preconditioner_pct"]
performance_computation_matvec_avg = performance_data["computation_matvec_avg"]
performance_computation_matvec_max = performance_data["computation_matvec_max"]
performance_computation_matvec_pct = performance_data["computation_matvec_pct"]
performance_computation_interior_avg = performance_data["computation_interior_avg"]
performance_computation_interior_max = performance_data["computation_interior_max"]
performance_computation_interior_pct = performance_data["computation_interior_pct"]
performance_computation_boundary_avg = performance_data["computation_boundary_avg"]
performance_computation_boundary_max = performance_data["computation_boundary_max"]
performance_computation_boundary_pct = performance_data["computation_boundary_pct"]
performance_computation_dot_avg = performance_data["computation_dot_avg"]
performance_computation_dot_max = performance_data["computation_dot_max"]
performance_computation_dot_pct = performance_data["computation_dot_pct"]
performance_computation_vector_avg = performance_data["computation_vector_avg"]
performance_computation_vector_max = performance_data["computation_vector_max"]
performance_computation_vector_pct = performance_data["computation_vector_pct"]

# Extract solve timing information
performance_solve_other_avg = performance_data["solve_other_avg"]
performance_solve_other_max = performance_data["solve_other_max"]
performance_solve_other_pct = performance_data["solve_other_pct"]
performance_solve_total_avg = performance_data["solve_total_avg"]
performance_solve_total_max = performance_data["solve_total_max"]
performance_solve_total_pct = performance_data["solve_total_pct"]

# Extract additional timing information
performance_additional_initialization_avg = performance_data["additional_initialization_avg"]
performance_additional_initialization_max = performance_data["additional_initialization_max"]
performance_additional_initialization_pct = performance_data["additional_initialization_pct"]
performance_additional_cleanup_avg = performance_data["additional_cleanup_avg"]
performance_additional_cleanup_max = performance_data["additional_cleanup_max"]
performance_additional_cleanup_pct = performance_data["additional_cleanup_pct"]

# Extract construction timing information
performance_construction_allocation_avg = performance_data["construction_allocation_avg"]
performance_construction_allocation_max = performance_data["construction_allocation_max"]
performance_construction_allocation_pct = performance_data["construction_allocation_pct"]
performance_construction_assembly_avg = performance_data["construction_assembly_avg"]
performance_construction_assembly_max = performance_data["construction_assembly_max"]
performance_construction_assembly_pct = performance_data["construction_assembly_pct"]
performance_construction_J_avg = performance_data["construction_J_avg"]
performance_construction_J_max = performance_data["construction_J_max"]
performance_construction_J_pct = performance_data["construction_J_pct"]
performance_construction_J_comp_avg = performance_data["construction_J_comp_avg"]
performance_construction_J_comp_max = performance_data["construction_J_comp_max"]
performance_construction_J_comp_pct = performance_data["construction_J_comp_pct"]
performance_construction_J_comm_avg = performance_data["construction_J_comm_avg"]
performance_construction_J_comm_max = performance_data["construction_J_comm_max"]
performance_construction_J_comm_pct = performance_data["construction_J_comm_pct"]
performance_construction_matvec_avg = performance_data["construction_matvec_avg"]
performance_construction_matvec_max = performance_data["construction_matvec_max"]
performance_construction_matvec_pct = performance_data["construction_matvec_pct"]
performance_construction_matvec_comp_avg = performance_data["construction_matvec_comp_avg"]
performance_construction_matvec_comp_max = performance_data["construction_matvec_comp_max"]
performance_construction_matvec_comp_pct = performance_data["construction_matvec_comp_pct"]
performance_construction_matvec_comm_avg = performance_data["construction_matvec_comm_avg"]
performance_construction_matvec_comm_max = performance_data["construction_matvec_comm_max"]
performance_construction_matvec_comm_pct = performance_data["construction_matvec_comm_pct"]
performance_construction_JT_avg = performance_data["construction_JT_avg"]
performance_construction_JT_max = performance_data["construction_JT_max"]
performance_construction_JT_pct = performance_data["construction_JT_pct"]
performance_construction_JT_comp_avg = performance_data["construction_JT_comp_avg"]
performance_construction_JT_comp_max = performance_data["construction_JT_comp_max"]
performance_construction_JT_comp_pct = performance_data["construction_JT_comp_pct"]
performance_construction_JT_comm_avg = performance_data["construction_JT_comm_avg"]
performance_construction_JT_comm_max = performance_data["construction_JT_comm_max"]
performance_construction_JT_comm_pct = performance_data["construction_JT_comm_pct"]
performance_construction_column_reduction_avg = performance_data["construction_column_reduction_avg"]
performance_construction_column_reduction_max = performance_data["construction_column_reduction_max"]
performance_construction_column_reduction_pct = performance_data["construction_column_reduction_pct"]
performance_construction_assembly_other_avg = performance_data["construction_assembly_other_avg"]
performance_construction_assembly_other_max = performance_data["construction_assembly_other_max"]
performance_construction_assembly_other_pct = performance_data["construction_assembly_other_pct"]
performance_construction_factorization_avg = performance_data["construction_factorization_avg"]
performance_construction_factorization_max = performance_data["construction_factorization_max"]
performance_construction_factorization_pct = performance_data["construction_factorization_pct"]
performance_construction_inversion_avg = performance_data["construction_inversion_avg"]
performance_construction_inversion_max = performance_data["construction_inversion_max"]
performance_construction_inversion_pct = performance_data["construction_inversion_pct"]
performance_construction_symmetry_avg = performance_data["construction_symmetry_avg"]
performance_construction_symmetry_max = performance_data["construction_symmetry_max"]
performance_construction_symmetry_pct = performance_data["construction_symmetry_pct"]
performance_construction_distribution_avg = performance_data["construction_distribution_avg"]
performance_construction_distribution_max = performance_data["construction_distribution_max"]
performance_construction_distribution_pct = performance_data["construction_distribution_pct"]
performance_construction_distribution_comm_avg = performance_data["construction_distribution_comm_avg"]
performance_construction_distribution_comm_max = performance_data["construction_distribution_comm_max"]
performance_construction_distribution_comm_pct = performance_data["construction_distribution_comm_pct"]
performance_construction_distribution_comp_avg = performance_data["construction_distribution_comp_avg"]
performance_construction_distribution_comp_max = performance_data["construction_distribution_comp_max"]
performance_construction_distribution_comp_pct = performance_data["construction_distribution_comp_pct"]
performance_construction_cleanup_avg = performance_data["construction_cleanup_avg"]
performance_construction_cleanup_max = performance_data["construction_cleanup_max"]
performance_construction_cleanup_pct = performance_data["construction_cleanup_pct"]
performance_construction_other_avg = performance_data["construction_other_avg"]
performance_construction_other_max = performance_data["construction_other_max"]
performance_construction_other_pct = performance_data["construction_other_pct"]
performance_construction_total_avg = performance_data["construction_total_avg"]
performance_construction_total_max = performance_data["construction_total_max"]
performance_construction_total_pct = performance_data["construction_total_pct"]

# Extract coarse timing information
performance_coarse_jacobi_avg = performance_data["coarse_jacobi_avg"]
performance_coarse_jacobi_max = performance_data["coarse_jacobi_max"]
performance_coarse_jacobi_pct = performance_data["coarse_jacobi_pct"]
performance_coarse_JT_avg = performance_data["coarse_JT_avg"]
performance_coarse_JT_max = performance_data["coarse_JT_max"]
performance_coarse_JT_pct = performance_data["coarse_JT_pct"]
performance_coarse_JT_comp_avg = performance_data["coarse_JT_comp_avg"]
performance_coarse_JT_comp_max = performance_data["coarse_JT_comp_max"]
performance_coarse_JT_comp_pct = performance_data["coarse_JT_comp_pct"]
performance_coarse_JT_comm_avg = performance_data["coarse_JT_comm_avg"]
performance_coarse_JT_comm_max = performance_data["coarse_JT_comm_max"]
performance_coarse_JT_comm_pct = performance_data["coarse_JT_comm_pct"]
performance_coarse_inverse_avg = performance_data["coarse_inverse_avg"]
performance_coarse_inverse_max = performance_data["coarse_inverse_max"]
performance_coarse_inverse_pct = performance_data["coarse_inverse_pct"]
performance_coarse_inverse_comp_avg = performance_data["coarse_inverse_comp_avg"]
performance_coarse_inverse_comp_max = performance_data["coarse_inverse_comp_max"]
performance_coarse_inverse_comp_pct = performance_data["coarse_inverse_comp_pct"]
performance_coarse_inverse_comm_avg = performance_data["coarse_inverse_comm_avg"]
performance_coarse_inverse_comm_max = performance_data["coarse_inverse_comm_max"]
performance_coarse_inverse_comm_pct = performance_data["coarse_inverse_comm_pct"]
performance_coarse_J_avg = performance_data["coarse_J_avg"]
performance_coarse_J_max = performance_data["coarse_J_max"]
performance_coarse_J_pct = performance_data["coarse_J_pct"]
performance_coarse_J_comp_avg = performance_data["coarse_J_comp_avg"]
performance_coarse_J_comp_max = performance_data["coarse_J_comp_max"]
performance_coarse_J_comp_pct = performance_data["coarse_J_comp_pct"]
performance_coarse_J_comm_avg = performance_data["coarse_J_comm_avg"]
performance_coarse_J_comm_max = performance_data["coarse_J_comm_max"]
performance_coarse_J_comm_pct = performance_data["coarse_J_comm_pct"]
performance_coarse_addition_avg = performance_data["coarse_addition_avg"]
performance_coarse_addition_max = performance_data["coarse_addition_max"]
performance_coarse_addition_pct = performance_data["coarse_addition_pct"]
performance_coarse_total_avg = performance_data["coarse_total_avg"]
performance_coarse_total_max = performance_data["coarse_total_max"]
performance_coarse_total_pct = performance_data["coarse_total_pct"]

# Extract derived timing information
performance_communication_total_avg = performance_data["communication_total_avg"]
performance_computation_total_avg = performance_data["computation_total_avg"]
performance_timing_accounted_avg = performance_data["timing_accounted_avg"]
performance_timing_accounting_error = performance_data["timing_accounting_error"]

# Grid spacing on the unit cube
performance_hx = 1.0 / (performance_nx + 1)
performance_hy = 1.0 / (performance_ny + 1)
performance_hz = 1.0 / (performance_nz + 1)


# ============================================================
# Data loading summary
# ============================================================

print("============================================")
print("          SIMULATION DATA LOADED")
print("============================================")
print(f"Results directory: {dataDirectory}")
print()
print(f"Parallel Validation cases:    {len(validation_data):>5}")
print(f"Spatial Convergence cases:    {len(spatial_data):>5}")
print(f"Weak Scaling cases:           {len(weak_data):>5}")
print(f"Parallel Performance cases:   {len(performance_data):>5}")
print("--------------------------------------------")
print(f"Total cases: {len(validation_data) + len(spatial_data) + len(weak_data) + len(performance_data)}")
print("============================================")


# ============================================================
# Plot sections will be added here
# ============================================================


# ============================================================
# Plot 1: Iteration Scaling
# Number of PCG Iterations vs Grid Resolution
# ============================================================

if PLOT_1:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    overlap_plot = 0

    s_values = [8, 16, 32]

    nc_fixed = 15

    colors = plt.cm.viridis(
        np.linspace(0, 0.85, len(s_values) + 2)
    )

    markers = ["s", "^", "D"]

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Select numerical configurations
    # --------------------------------------------------------

    mask_common = (
        (performance_overlap == overlap_plot) &
        (performance_rhs == 0) &
        (performance_target_tol == 1e-8) &
        (performance_nx == performance_ny) &
        (performance_ny == performance_nz)
    )

    N_unique = np.sort(
        np.unique(performance_nx[mask_common])
    )

    # --------------------------------------------------------
    # Extract baseline JPCG results
    # --------------------------------------------------------

    N_baseline = []
    k_baseline = []

    reference_ranks = {}

    for N in N_unique:

        mask = (
            mask_common &
            (performance_nx == N) &
            (performance_coarse == 0)
        )

        if not np.any(mask):
            continue

        # Select smallest available MPI rank count
        P = np.min(performance_ranks[mask])

        reference_ranks[N] = P

        mask = (
            mask &
            (performance_ranks == P)
        )

        k = np.median(
            performance_iterations[mask]
        )

        N_baseline.append(N)
        k_baseline.append(k)

    N_baseline = np.array(N_baseline)
    k_baseline = np.array(k_baseline)

    # --------------------------------------------------------
    # Plot baseline JPCG
    # --------------------------------------------------------

    ax.plot(
        N_baseline,
        k_baseline,
        marker="o",
        linestyle="-",
        linewidth=2,
        markersize=6,
        color=colors[0],
        label="Jacobi-PCG"
    )

    # --------------------------------------------------------
    # Coarse-grid PCG: fixed coarsening factors
    # --------------------------------------------------------

    for i, S in enumerate(s_values):

        N_coarse = []
        k_coarse = []

        for N in N_unique:

            if N not in reference_ranks:
                continue

            P = reference_ranks[N]

            mask = (
                mask_common &
                (performance_nx == N) &
                (performance_ranks == P) &
                (performance_coarse == 1) &
                (performance_s == S)
            )

            if not np.any(mask):
                continue

            k = np.median(
                performance_iterations[mask]
            )

            N_coarse.append(N)
            k_coarse.append(k)

        if len(N_coarse) == 0:
            continue

        ax.plot(
            N_coarse,
            k_coarse,
            marker=markers[i],
            linestyle="-",
            linewidth=2,
            markersize=6,
            color=colors[i + 1],
            label=rf"Coarse PCG, $S={S}$"
        )

    # --------------------------------------------------------
    # Coarse-grid PCG: fixed coarse-grid resolution
    # --------------------------------------------------------

    N_fixed = []
    k_fixed = []

    for N in N_unique:

        if N not in reference_ranks:
            continue

        P = reference_ranks[N]

        mask = (
            mask_common &
            (performance_nx == N) &
            (performance_ranks == P) &
            (performance_coarse == 1) &
            (performance_coarse_unknowns == nc_fixed**3)
        )

        if not np.any(mask):
            continue

        k = np.median(
            performance_iterations[mask]
        )

        N_fixed.append(N)
        k_fixed.append(k)

    if len(N_fixed) > 0:

        ax.plot(
            N_fixed,
            k_fixed,
            marker="v",
            linestyle="--",
            linewidth=2,
            markersize=7,
            markerfacecolor="none",
            color=colors[-1],
            label=rf"Coarse PCG, $N_c={nc_fixed}^3$"
        )

    # --------------------------------------------------------
    # Theoretical iteration scaling: O(N)
    # --------------------------------------------------------

    N_reference = np.geomspace(
        N_baseline[0],
        N_baseline[-1],
        100
    )

    k_reference = (
        k_baseline[0] *
        N_reference / N_baseline[0]
    )

    ax.plot(
        N_reference,
        k_reference,
        color="black",
        linestyle="--",
        linewidth=2,
        label=r"$O(N)$"
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Fine-Grid Resolution, $N$")

    ax.set_ylabel(r"Number of PCG Iterations, $k$")

    ax.set_title("PCG: Iteration Scaling")

    ax.set_xscale("log", base=2)
    ax.set_yscale("log")

    ax.set_xticks(N_unique)
    ax.set_xticklabels(N_unique)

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

    filename = figureDirectory / "Plot_1_Iteration_Scaling"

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
    # Calculate observed iteration scaling
    # --------------------------------------------------------

    print("====================================================")
    print("               PCG ITERATION SCALING")
    print("====================================================")

    if len(N_baseline) >= 2:

        slope, intercept = np.polyfit(
            np.log(N_baseline),
            np.log(k_baseline),
            1
        )

        print(
            f"Baseline iteration scaling: O(N^{slope:.4f})"
        )

    if len(N_fixed) >= 2:

        slope, intercept = np.polyfit(
            np.log(N_fixed),
            np.log(k_fixed),
            1
        )

        print(
            f"Fixed coarse-grid scaling:  O(N^{slope:.4f})"
        )

    print("----------------------------------------------------")

    print(
        f"{'N':>8} "
        f"{'MPI Ranks':>12} "
        f"{'Iterations':>12}"
    )

    for N, k in zip(N_baseline, k_baseline):

        print(
            f"{N:>8d} "
            f"{reference_ranks[N]:>12d} "
            f"{k:>12.0f}"
        )

    print("====================================================")

    # ============================================================
# Plot 2: Spatial Convergence
# RMS Error vs Grid Spacing
# ============================================================

if PLOT_2:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    overlap_plot = 0

    nc_values = [3, 7]

    colors = plt.cm.viridis(
        np.linspace(0, 0.85, len(nc_values) + 1)
    )

    markers = ["s", "^"]

    linestyles = ["--", ":"]

    fig, ax = plt.subplots(figsize=(10, 6))

    # --------------------------------------------------------
    # Select numerical configurations
    # --------------------------------------------------------

    mask_common = (
        (spatial_overlap == overlap_plot) &
        (spatial_rhs == 1) &
        (spatial_target_tol == 1e-12) &
        (spatial_nx == spatial_ny) &
        (spatial_ny == spatial_nz) &
        np.isfinite(spatial_rms_error) &
        (spatial_rms_error > 0)
    )

    N_unique = np.sort(
        np.unique(spatial_nx[mask_common])
    )

    # --------------------------------------------------------
    # Extract baseline JPCG results
    # --------------------------------------------------------

    N_baseline = []
    h_baseline = []
    error_baseline = []

    reference_ranks = {}

    for N in N_unique:

        mask = (
            mask_common &
            (spatial_nx == N) &
            (spatial_coarse == 0)
        )

        if not np.any(mask):
            continue

        P = np.min(spatial_ranks[mask])

        reference_ranks[N] = P

        mask = (
            mask &
            (spatial_ranks == P)
        )

        error = np.median(
            spatial_rms_error[mask]
        )

        N_baseline.append(N)
        h_baseline.append(1.0 / (N + 1))
        error_baseline.append(error)

    N_baseline = np.array(N_baseline)
    h_baseline = np.array(h_baseline)
    error_baseline = np.array(error_baseline)

    # --------------------------------------------------------
    # Plot baseline JPCG results
    # --------------------------------------------------------

    ax.plot(
        h_baseline,
        error_baseline,
        marker="o",
        linestyle="-",
        linewidth=2,
        markersize=5,
        color=colors[0],
        label="Jacobi-PCG"
    )

    # --------------------------------------------------------
    # Calculate baseline convergence order
    # --------------------------------------------------------

    print("====================================================")
    print("              SPATIAL CONVERGENCE")
    print("====================================================")

    if len(h_baseline) >= 2:

        slope, intercept = np.polyfit(
            np.log(h_baseline),
            np.log(error_baseline),
            1
        )

        print(
            f"Jacobi-PCG convergence order: {slope:.6f}"
        )

    # --------------------------------------------------------
    # Extract coarse-grid PCG results
    # --------------------------------------------------------

    for i, nc in enumerate(nc_values):

        h_coarse = []
        error_coarse = []

        for N in N_unique:

            if N not in reference_ranks:
                continue

            P = reference_ranks[N]

            mask = (
                mask_common &
                (spatial_nx == N) &
                (spatial_ranks == P) &
                (spatial_coarse == 1) &
                (spatial_coarse_unknowns == nc**3)
            )

            if not np.any(mask):
                continue

            error = np.median(
                spatial_rms_error[mask]
            )

            h_coarse.append(1.0 / (N + 1))
            error_coarse.append(error)

        if len(h_coarse) == 0:
            continue

        h_coarse = np.array(h_coarse)
        error_coarse = np.array(error_coarse)

        # ----------------------------------------------------
        # Plot coarse-grid numerical results
        # ----------------------------------------------------

        ax.plot(
            h_coarse,
            error_coarse,
            marker=markers[i],
            linestyle=linestyles[i],
            linewidth=2,
            markersize=9 + 3*i,
            markerfacecolor="none",
            markeredgewidth=1.5,
            color=colors[i + 1],
            label=rf"Coarse PCG, $N_c={nc}^3$"
        )

        # ----------------------------------------------------
        # Calculate observed convergence order
        # ----------------------------------------------------

        if len(h_coarse) >= 2:

            slope, intercept = np.polyfit(
                np.log(h_coarse),
                np.log(error_coarse),
                1
            )

            print(
                f"Coarse PCG ({nc}^3) convergence order: "
                f"{slope:.6f}"
            )

    # --------------------------------------------------------
    # Theoretical second-order convergence reference
    # --------------------------------------------------------

    h_reference = np.geomspace(
        np.min(h_baseline),
        np.max(h_baseline),
        100
    )

    second_order = (
        error_baseline[0] *
        (h_reference / h_baseline[0])**2
    )

    ax.plot(
        h_reference,
        second_order,
        color="black",
        linestyle="--",
        linewidth=2,
        label=r"$O(h^2)$",
        zorder=0
    )

    # --------------------------------------------------------
    # Formatting
    # --------------------------------------------------------

    ax.set_xlabel(r"Grid Spacing, $h$")

    ax.set_ylabel(r"RMS Error")

    ax.set_title("PCG: Spatial Convergence")

    ax.set_xscale("log", base=2)
    ax.set_yscale("log")

    ax.set_xticks(h_baseline)

    ax.set_xticklabels([
        rf"$1/{N+1}$"
        for N in N_baseline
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

    filename = figureDirectory / "Plot_2_Spatial_Convergence"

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
    # Calculate observed local convergence orders
    # --------------------------------------------------------

    convergence_order = (
        np.log(
            error_baseline[:-1] /
            error_baseline[1:]
        ) /
        np.log(
            h_baseline[:-1] /
            h_baseline[1:]
        )
    )

    print("----------------------------------------------------")

    print(
        f"{'Coarse N':>10} "
        f"{'Fine N':>10} "
        f"{'Order':>15}"
    )

    print("----------------------------------------------------")

    for i in range(len(convergence_order)):

        print(
            f"{N_baseline[i]:>10d} "
            f"{N_baseline[i+1]:>10d} "
            f"{convergence_order[i]:>15.6f}"
        )

    # --------------------------------------------------------
    # Verify numerical independence of solver configuration
    # Include all available overlap and coarse-grid settings
    # --------------------------------------------------------

    print("----------------------------------------------------")
    print("Numerical independence of solver configuration")
    print("----------------------------------------------------")

    print(
        f"{'N':>8} "
        f"{'Cases':>8} "
        f"{'Maximum Relative Error Difference':>35}"
    )

    for N, error_ref in zip(N_baseline, error_baseline):

        mask = (
            (spatial_nx == N) &
            (spatial_ny == N) &
            (spatial_nz == N) &
            (spatial_rhs == 1) &
            (spatial_target_tol == 1e-12) &
            (spatial_ranks == reference_ranks[N]) &
            np.isfinite(spatial_rms_error) &
            (spatial_rms_error > 0)
        )

        error_values = spatial_rms_error[mask]

        relative_difference = np.max(
            np.abs(error_values - error_ref) / error_ref
        )

        print(
            f"{N:>8d} "
            f"{len(error_values):>8d} "
            f"{relative_difference:>35.6e}"
        )

    print("====================================================")


# ============================================================
# Computational performance: prepare benchmark curves
# ============================================================

performance_mask = (
    (performance_overlap == PERFORMANCE_OVERLAP) &
    (performance_rhs == 0) &
    (performance_target_tol == 1e-8) &
    (performance_nx == performance_ny) &
    (performance_ny == performance_nz) &
    (performance_iterations > 0) &
    np.isfinite(performance_solve_time) &
    (performance_solve_time > 0)
)

performance_N_unique = np.sort(np.unique(performance_nx[performance_mask]))
performance_colors = dict(zip(
    performance_N_unique,
    plt.cm.viridis(np.linspace(0, 0.85, len(performance_N_unique)))
))

performance_methods = [
    ("Jacobi-PCG", performance_mask & (performance_coarse == 0)),
    (rf"Coarse PCG, $N_c={PERFORMANCE_COARSE_N}^3$",
     performance_mask & (performance_coarse == 1) &
     (performance_ncx == PERFORMANCE_COARSE_N) &
     (performance_ncy == PERFORMANCE_COARSE_N) &
     (performance_ncz == PERFORMANCE_COARSE_N))
]

# One curve per solver and fine-grid size. Keep the decomposition
# fixed within each rank count; reject ambiguous benchmark groups.
performance_curves = {}

for method, mask_method in performance_methods:
    performance_curves[method] = []

    for N in performance_N_unique:
        mask_N = mask_method & (performance_nx == N)
        P_unique = np.sort(np.unique(performance_ranks[mask_N]))

        P_values = []
        T_values = []
        iteration_time_values = []
        throughput_values = []

        for P in P_unique:
            mask = mask_N & (performance_ranks == P)
            shapes = np.unique(np.column_stack((
                performance_px[mask], performance_py[mask], performance_pz[mask]
            )), axis=0)

            if len(shapes) != 1:
                print(f"[WARNING] {method}, N={N}, P={P}: ambiguous decomposition; skipped")
                continue

            times = performance_solve_time[mask]
            iterations = performance_iterations[mask]
            unknowns = performance_fine_unknowns[mask]

            if USE_CLUSTER and len(times) != 3:
                print(f"[WARNING] {method}, N={N}, P={P}: {len(times)} repetitions")

            P_values.append(P)
            T_values.append(np.median(times))
            iteration_time_values.append(np.median(times / iterations))
            throughput_values.append(np.median(unknowns * iterations / times) / 1e6)

        if not P_values:
            continue

        P_values = np.asarray(P_values)
        T_values = np.asarray(T_values)
        P_ref = P_values[0]
        T_ref = T_values[0]
        speedup = T_ref / T_values

        performance_curves[method].append({
            "N": N,
            "P": P_values,
            "P_ref": P_ref,
            "time": T_values,
            "throughput": np.asarray(throughput_values),
            "iteration_time": np.asarray(iteration_time_values),
            "speedup": speedup,
            "efficiency": 100.0 * speedup * P_ref / P_values,
            "workload": float(N)**3 / P_values
        })

# ============================================================
# Computational performance: shared plotting utilities
# ============================================================

def performance_figure(title):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.5), sharey=True)
    overlap_label = "Enabled" if PERFORMANCE_OVERLAP else "Disabled"
    fig.suptitle(f"{title} (Overlap {overlap_label})", fontsize=14)
    return fig, axes


def performance_format(ax, method, xlabel, ylabel, rank_axis=True,
                       log_y=True, show_reference=False):
    ax.set_title(method)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_xscale("log", base=2 if rank_axis else 10)
    if log_y:
        ax.set_yscale("log")
    if rank_axis:
        ranks = sorted({int(p) for c in performance_curves[method] for p in c["P"]})
        if ranks:
            ax.set_xticks(ranks)
            ax.set_xticklabels(ranks)
    ax.grid(True, which="both", alpha=0.3)
    if ax.get_legend_handles_labels()[0]:
        ax.legend(fontsize=9, title="Reference ranks shown" if show_reference else None)


def performance_save(fig, filename):
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    suffix = f"_O{PERFORMANCE_OVERLAP}" if PERFORMANCE_OVERLAP else ""
    filename = figureDirectory / (filename + suffix)
    fig.savefig(str(filename) + ".pdf", bbox_inches="tight")
    fig.savefig(str(filename) + ".png", dpi=300, bbox_inches="tight")
    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)


def performance_line(ax, curve, x_key, y_key, reference=False):
    x = curve[x_key]
    y = curve[y_key]
    order = np.argsort(x)
    label = rf"$N={curve['N']}$"
    if reference:
        label += rf", $P_{{ref}}={curve['P_ref']}$"
    ax.plot(x[order], y[order], marker="o", linestyle="-", linewidth=2,
            markersize=6, color=performance_colors[curve["N"]], label=label)

# ============================================================
# Plot 3: Time to Solution
# ============================================================

if PLOT_3:
    fig, axes = performance_figure("PCG: Time to Solution")

    print("\n================ TIME TO SOLUTION ================")
    for ax, (method, _) in zip(axes, performance_methods):
        print(method)
        for curve in performance_curves[method]:
            performance_line(ax, curve, "P", "time")
            i = np.argmin(curve["time"])
            print(f"  N={curve['N']:3d}: minimum solve time "
                  f"{curve['time'][i]:.6e} s at P={curve['P'][i]}")
        performance_format(ax, method, r"Number of MPI Ranks, $P$", "Solve Time (s)")

    performance_save(fig, "Plot_3_Time_to_Solution")

# ============================================================
# Plot 4: Computational Throughput
# Effective fine-grid unknown-iterations per second, not FLOPS
# ============================================================

if PLOT_4:
    fig, axes = performance_figure("PCG: Computational Throughput")

    print("\n============ COMPUTATIONAL THROUGHPUT ============")
    for ax, (method, _) in zip(axes, performance_methods):
        print(method)
        for curve in performance_curves[method]:
            performance_line(ax, curve, "P", "throughput")
            i = np.argmax(curve["throughput"])
            print(f"  N={curve['N']:3d}: peak throughput "
                  f"{curve['throughput'][i]:.4f} million unknown-iterations/s "
                  f"at P={curve['P'][i]}")
        performance_format(ax, method, r"Number of MPI Ranks, $P$",
                           "Million Fine-Grid Unknown-Iterations/s")

    performance_save(fig, "Plot_4_Computational_Throughput")

# ============================================================
# Plot 5: Strong Scaling
# Relative speedup T(P_ref)/T(P)
# ============================================================

if PLOT_5:
    fig, axes = performance_figure("PCG: Strong Scaling")

    print("\n================ STRONG SCALING =================")
    for ax, (method, _) in zip(axes, performance_methods):
        print(method)
        for curve in performance_curves[method]:
            performance_line(ax, curve, "P", "speedup", reference=True)
            # Each grid has its own ideal line P/P_ref. Use matching
            # color and dotted style to avoid a misleading common ideal.
            if len(curve["P"]) > 1:
                ax.plot(curve["P"], curve["P"] / curve["P_ref"],
                        color=performance_colors[curve["N"]], linestyle=":",
                        linewidth=1.4, alpha=0.65)
            i = np.argmax(curve["speedup"])
            print(f"  N={curve['N']:3d}, P_ref={curve['P_ref']:3d}: "
                  f"maximum speedup {curve['speedup'][i]:.4f}x at P={curve['P'][i]}")
        performance_format(ax, method, r"Number of MPI Ranks, $P$",
                           r"Relative Speedup, $T(P_{ref})/T(P)$", show_reference=True)
        ax.text(0.98, 0.04, "Dotted: ideal scaling", transform=ax.transAxes,
                ha="right", va="bottom", fontsize=9)

    performance_save(fig, "Plot_5_Strong_Scaling")

# ============================================================
# Plot 6: Parallel Efficiency
# ============================================================

if PLOT_6:
    fig, axes = performance_figure("PCG: Parallel Efficiency")

    for ax, (method, _) in zip(axes, performance_methods):
        for curve in performance_curves[method]:
            performance_line(ax, curve, "P", "efficiency", reference=True)
        ax.axhline(100.0, color="black", linestyle="--", linewidth=1.5,
                   label="Ideal scaling")
        performance_format(ax, method, r"Number of MPI Ranks, $P$",
                           "Relative Parallel Efficiency (%)", log_y=False,
                           show_reference=True)
        ax.set_ylim(bottom=0)

    performance_save(fig, "Plot_6_Parallel_Efficiency")

# ============================================================
# Plot 7: Workload vs. Parallel Efficiency
# Exclude reference points: their 100% efficiency is by definition.
# ============================================================

if PLOT_7:
    fig, axes = performance_figure("PCG: Workload vs. Parallel Efficiency")

    for ax, (method, _) in zip(axes, performance_methods):
        for curve in performance_curves[method]:
            if len(curve["P"]) < 2:
                continue
            mask = curve["P"] != curve["P_ref"]
            order = np.argsort(curve["workload"][mask])
            ax.plot(curve["workload"][mask][order], curve["efficiency"][mask][order],
                    marker="o", linestyle="-", linewidth=2, markersize=6,
                    color=performance_colors[curve["N"]],
                    label=rf"$N={curve['N']}$, $P_{{ref}}={curve['P_ref']}$")
        ax.axhline(100.0, color="black", linestyle="--", linewidth=1.5,
                   label="Ideal scaling")
        performance_format(ax, method, r"Average Unknowns per Rank, $N^3/P$",
                           "Relative Parallel Efficiency (%)", rank_axis=False,
                           log_y=False, show_reference=True)
        ax.set_ylim(bottom=0)

    performance_save(fig, "Plot_7_Workload_vs_Parallel_Efficiency")

# ============================================================
# Plot 8: Time per Iteration
# ============================================================

if PLOT_8:
    fig, axes = performance_figure("PCG: Time per Iteration")

    print("\n================ TIME PER ITERATION ==============")
    for ax, (method, _) in zip(axes, performance_methods):
        print(method)
        for curve in performance_curves[method]:
            performance_line(ax, curve, "P", "iteration_time")
            i = np.argmin(curve["iteration_time"])
            print(f"  N={curve['N']:3d}: minimum time per iteration "
                  f"{curve['iteration_time'][i]:.6e} s at P={curve['P'][i]}")
        performance_format(ax, method, r"Number of MPI Ranks, $P$",
                           "Time per Iteration (s)")

    performance_save(fig, "Plot_8_Time_per_Iteration")

# ============================================================
# Weak scaling: prepare benchmark curves
# ============================================================

if PLOT_9 or PLOT_10:

    weak_intervals = 64 if USE_CLUSTER else 32

    weak_mask = (
        (weak_overlap == WEAK_SCALING_OVERLAP) &
        (weak_rhs == 0) &
        (weak_target_tol == 1e-8) &
        (weak_nx + 1 == weak_intervals * weak_px) &
        (weak_ny + 1 == weak_intervals * weak_py) &
        (weak_nz + 1 == weak_intervals * weak_pz) &
        (weak_iterations > 0) &
        np.isfinite(weak_solve_time) &
        (weak_solve_time > 0)
    )

    weak_methods = [
        ('Jacobi-PCG', weak_mask & (weak_coarse == 0))
    ]

    for S in WEAK_SCALING_S_VALUES:
        weak_methods.append((
            rf'Coarse PCG, $S={S}$',
            weak_mask & (weak_coarse == 1) & (weak_s == S)
        ))

    weak_colors = plt.cm.viridis(
        np.linspace(0, 0.85, len(weak_methods))
    )

    weak_markers = ['o', 's', '^', 'D', 'v']
    weak_curves = []

    print('\n================ WEAK SCALING DATA ================')
    print(f'Nominal local intervals: {weak_intervals}^3')
    print(f'Overlap: {WEAK_SCALING_OVERLAP}')

    for i, (method, mask_method) in enumerate(weak_methods):

        P_values = []
        T_values = []
        iteration_time_values = []
        k_values = []
        workload_values = []

        for P in np.sort(np.unique(weak_ranks[mask_method])):

            mask = mask_method & (weak_ranks == P)

            shapes = np.unique(np.column_stack((
                weak_nx[mask], weak_ny[mask], weak_nz[mask],
                weak_px[mask], weak_py[mask], weak_pz[mask]
            )), axis=0)

            if len(shapes) != 1:
                print(f'[WARNING] {method}, P={P}: ambiguous grid/decomposition; skipped')
                continue

            times = weak_solve_time[mask]
            iterations = weak_iterations[mask]

            if USE_CLUSTER and len(times) != 3:
                print(f'[WARNING] {method}, P={P}: {len(times)} repetitions')

            P_values.append(P)
            T_values.append(np.median(times))
            iteration_time_values.append(np.median(times / iterations))
            k_values.append(np.median(iterations))
            workload_values.append(np.median(weak_fine_unknowns[mask] / P))

        if not P_values:
            continue

        weak_curves.append({
            'label': method,
            'color': weak_colors[i],
            'marker': weak_markers[i % len(weak_markers)],
            'P': np.asarray(P_values),
            'time': np.asarray(T_values),
            'iteration_time': np.asarray(iteration_time_values),
            'iterations': np.asarray(k_values),
            'workload': np.asarray(workload_values)
        })

        print(method)
        print(f"{'P':>6} {'Unknowns/rank':>16} {'Iterations':>12} {'Solve (s)':>14} {'Iter (s)':>14}")
        for P, W, k, T, ti in zip(P_values, workload_values, k_values,
                                  T_values, iteration_time_values):
            print(f'{P:6d} {W:16.1f} {k:12.0f} {T:14.6e} {ti:14.6e}')

    if not weak_curves:
        print('[WARNING] No matching weak-scaling data; plots 9 and 10 skipped.')

# ============================================================
# Weak scaling: shared formatting and export
# ============================================================

def weak_scaling_format(ax, ylabel, title):
    ax.set_xlabel(r'Number of MPI Ranks, $P$')
    ax.set_ylabel(ylabel)
    ax.set_title(title + (' (Overlap Enabled)' if WEAK_SCALING_OVERLAP
                         else ' (Overlap Disabled)'))
    ax.set_xscale('log', base=2)
    ax.set_yscale('log')
    ranks = sorted({int(P) for curve in weak_curves for P in curve['P']})
    ax.set_xticks(ranks)
    ax.set_xticklabels(ranks)
    ax.grid(True, which='both', alpha=0.3)
    ax.legend()


def weak_scaling_save(fig, filename):
    fig.tight_layout()
    suffix = '_O1' if WEAK_SCALING_OVERLAP else ''
    filename = figureDirectory / (filename + suffix)
    fig.savefig(str(filename) + '.pdf', bbox_inches='tight')
    fig.savefig(str(filename) + '.png', dpi=300, bbox_inches='tight')
    if SHOW_PLOTS:
        plt.show()
    plt.close(fig)



# ============================================================
# Plot 9: Weak Scaling - Solve Time
# ============================================================

if PLOT_9 and weak_curves:

    fig, ax = plt.subplots(figsize=(10, 6))

    for curve in weak_curves:
        ax.plot(
            curve['P'], curve['time'],
            marker=curve['marker'], linestyle='-', linewidth=2,
            markersize=6, color=curve['color'], label=curve['label']
        )

    # Constant runtime reference anchored to the first baseline point.
    baseline = next((c for c in weak_curves if c['label'] == 'Jacobi-PCG'), None)
    if baseline is not None:
        ax.axhline(baseline['time'][0], color='black', linestyle='--',
                   linewidth=2, label='Constant baseline solve time')

    weak_scaling_format(ax, 'Solve Time (s)', 'PCG: Weak Scaling - Solve Time')
    weak_scaling_save(fig, 'Plot_9_Weak_Scaling_Solve_Time')

# ============================================================
# Plot 10: Weak Scaling - Time per Iteration
# ============================================================

if PLOT_10 and weak_curves:

    fig, ax = plt.subplots(figsize=(10, 6))

    for curve in weak_curves:
        ax.plot(
            curve['P'], curve['iteration_time'],
            marker=curve['marker'], linestyle='-', linewidth=2,
            markersize=6, color=curve['color'], label=curve['label']
        )

    baseline = next((c for c in weak_curves if c['label'] == 'Jacobi-PCG'), None)
    if baseline is not None:
        ax.axhline(baseline['iteration_time'][0], color='black', linestyle='--',
                   linewidth=2, label='Constant baseline iteration time')

    weak_scaling_format(ax, 'Time per Iteration (s)',
                        'PCG: Weak Scaling - Time per Iteration')
    weak_scaling_save(fig, 'Plot_10_Weak_Scaling_Time_per_Iteration')

    print('\n============= WEAK SCALING EFFICIENCY =============')
    for curve in weak_curves:
        P_ref = curve['P'][0]
        print(f"{curve['label']} (reference P={P_ref})")
        print(f"{'P':>6} {'Solve efficiency (%)':>23} {'Iter efficiency (%)':>23}")
        for P, T, ti in zip(curve['P'], curve['time'], curve['iteration_time']):
            print(f"{P:6d} {100 * curve['time'][0] / T:23.2f} "
                  f"{100 * curve['iteration_time'][0] / ti:23.2f}")
    print('===================================================')

# ============================================================
# Communication Overlap: Benchmark Preparation
# ============================================================



if PLOT_11 or PLOT_12 or PLOT_13:

    # --------------------------------------------------------
    # Select valid performance results
    # --------------------------------------------------------

    overlap_common_mask = (
        (performance_rhs == 0) &
        (performance_target_tol == 1e-8) &
        (performance_nx == performance_ny) &
        (performance_ny == performance_nz) &
        np.isfinite(performance_solve_time) &
        (performance_solve_time > 0) &
        (performance_iterations > 0)
    )

    overlap_N_unique = np.sort(
        np.unique(
            performance_nx[overlap_common_mask]
        )
    )

    overlap_P_unique = np.sort(
        np.unique(
            performance_ranks[overlap_common_mask]
        )
    )

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    overlap_colors = plt.cm.viridis(
        np.linspace(0, 0.85, len(overlap_N_unique))
    )

    overlap_solver_titles = [
        "Jacobi-PCG",
        rf"Coarse PCG, $N_c={OVERLAP_COARSE_N}^3$"
    ]

    overlap_results = {}

    # --------------------------------------------------------
    # Loop over solver configurations and grid resolutions
    # --------------------------------------------------------

    for coarse in [0, 1]:

        for N in overlap_N_unique:

            mask_N = (
                overlap_common_mask &
                (performance_nx == N) &
                (performance_coarse == coarse)
            )

            if coarse == 1:

                mask_N = (
                    mask_N &
                    (
                        performance_coarse_unknowns ==
                        OVERLAP_COARSE_N**3
                    )
                )

            P_values = np.sort(
                np.unique(performance_ranks[mask_N])
            )

            results = {
                "ranks": [],
                "time_nonoverlap": [],
                "time_overlap": [],
                "speedup": [],
                "wait_nonoverlap": [],
                "wait_overlap": [],
                "wait_reduction": [],
                "communication_nonoverlap": [],
                "communication_overlap": []
            }

            # ------------------------------------------------
            # Loop over MPI rank counts
            # ------------------------------------------------

            for P in P_values:

                mask_P = (
                    mask_N &
                    (performance_ranks == P)
                )

                mask_nonoverlap = (
                    mask_P &
                    (performance_overlap == 0)
                )

                mask_overlap = (
                    mask_P &
                    (performance_overlap == 1)
                )

                if not np.any(mask_nonoverlap):
                    continue

                if not np.any(mask_overlap):
                    continue

                # --------------------------------------------
                # Match processor decomposition and settings
                # --------------------------------------------

                idx = np.flatnonzero(mask_nonoverlap)[0]

                mask_matched = (
                    (performance_px == performance_px[idx]) &
                    (performance_py == performance_py[idx]) &
                    (performance_pz == performance_pz[idx]) &
                    (performance_maxit == performance_maxit[idx])
                )

                if coarse == 1:

                    mask_matched = (
                        mask_matched &
                        (
                            performance_s ==
                            performance_s[idx]
                        )
                    )

                mask_nonoverlap &= mask_matched
                mask_overlap &= mask_matched

                if not np.any(mask_nonoverlap):
                    continue

                if not np.any(mask_overlap):
                    continue

                # --------------------------------------------
                # Median solve times
                # --------------------------------------------

                T_nonoverlap = np.median(
                    performance_solve_time[mask_nonoverlap]
                )

                T_overlap = np.median(
                    performance_solve_time[mask_overlap]
                )

                speedup = T_nonoverlap / T_overlap

                # --------------------------------------------
                # MPI waiting time per iteration
                # --------------------------------------------

                wait_nonoverlap = np.median(
                    performance_communication_halo_wait_avg[
                        mask_nonoverlap
                    ] /
                    performance_iterations[mask_nonoverlap]
                )

                wait_overlap = np.median(
                    performance_communication_halo_wait_avg[
                        mask_overlap
                    ] /
                    performance_iterations[mask_overlap]
                )

                if wait_nonoverlap > 0:

                    wait_reduction = 100.0 * (
                        1.0 -
                        wait_overlap / wait_nonoverlap
                    )

                else:

                    wait_reduction = np.nan

                # --------------------------------------------
                # Communication overhead
                # --------------------------------------------

                mask_comm_nonoverlap = (
                    mask_nonoverlap &
                    np.isfinite(
                        performance_communication_total_avg
                    ) &
                    np.isfinite(performance_solve_total_avg) &
                    (performance_solve_total_avg > 0)
                )

                mask_comm_overlap = (
                    mask_overlap &
                    np.isfinite(
                        performance_communication_total_avg
                    ) &
                    np.isfinite(performance_solve_total_avg) &
                    (performance_solve_total_avg > 0)
                )

                comm_nonoverlap = np.nan
                comm_overlap = np.nan

                if np.any(mask_comm_nonoverlap):

                    comm_nonoverlap = 100.0 * np.median(
                        performance_communication_total_avg[
                            mask_comm_nonoverlap
                        ] /
                        performance_solve_total_avg[
                            mask_comm_nonoverlap
                        ]
                    )

                if np.any(mask_comm_overlap):

                    comm_overlap = 100.0 * np.median(
                        performance_communication_total_avg[
                            mask_comm_overlap
                        ] /
                        performance_solve_total_avg[
                            mask_comm_overlap
                        ]
                    )

                # --------------------------------------------
                # Store matched benchmark results
                # --------------------------------------------

                results["ranks"].append(P)

                results["time_nonoverlap"].append(
                    T_nonoverlap
                )

                results["time_overlap"].append(
                    T_overlap
                )

                results["speedup"].append(speedup)

                results["wait_nonoverlap"].append(
                    wait_nonoverlap
                )

                results["wait_overlap"].append(
                    wait_overlap
                )

                results["wait_reduction"].append(
                    wait_reduction
                )

                results["communication_nonoverlap"].append(
                    comm_nonoverlap
                )

                results["communication_overlap"].append(
                    comm_overlap
                )

            # ------------------------------------------------
            # Convert benchmark results to NumPy arrays
            # ------------------------------------------------

            if len(results["ranks"]) == 0:
                continue

            for key in results:

                results[key] = np.array(results[key])

            overlap_results[(coarse, N)] = results

# ============================================================
# Plot 11: Communication Overlap Speedup
# Non-overlapping vs Overlapping PCG
# ============================================================

if PLOT_11:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    fig, axes = plt.subplots(
        1, 2,
        figsize=(14, 6),
        sharey=True
    )

    print("========================================================")
    print("           COMMUNICATION OVERLAP SPEEDUP")
    print("========================================================")

    # --------------------------------------------------------
    # Loop over solver configurations
    # --------------------------------------------------------

    for coarse, ax in enumerate(axes):

        print()
        print(overlap_solver_titles[coarse])
        print("--------------------------------------------------------")

        print(
            f"{'N':>6} "
            f"{'Best P':>8} "
            f"{'Max Speedup':>14} "
            f"{'Min Speedup':>14}"
        )

        # ----------------------------------------------------
        # Loop over grid resolutions
        # ----------------------------------------------------

        for i, N in enumerate(overlap_N_unique):

            key = (coarse, N)

            if key not in overlap_results:
                continue

            data = overlap_results[key]

            P_values = data["ranks"]
            speedup = data["speedup"]

            # Exclude serial runs from overlap analysis
            mask = (
                (P_values > 1) &
                np.isfinite(speedup) &
                (speedup > 0)
            )

            P_values = P_values[mask]
            speedup = speedup[mask]

            if len(P_values) == 0:
                continue

            # ------------------------------------------------
            # Plot overlap speedup
            # ------------------------------------------------

            ax.plot(
                P_values,
                speedup,
                marker="o",
                linestyle="-",
                linewidth=2,
                markersize=6,
                color=overlap_colors[i],
                label=rf"$N={N}$"
            )

            # ------------------------------------------------
            # Print numerical summary
            # ------------------------------------------------

            idx_max = np.argmax(speedup)

            print(
                f"{N:>6d} "
                f"{P_values[idx_max]:>8d} "
                f"{speedup[idx_max]:>14.6f} "
                f"{np.min(speedup):>14.6f}"
            )

        # ----------------------------------------------------
        # Equal performance reference
        # ----------------------------------------------------

        ax.axhline(
            1.0,
            color="black",
            linestyle="--",
            linewidth=2,
            label="Equal Performance"
        )

        # ----------------------------------------------------
        # Formatting
        # ----------------------------------------------------

        ax.set_title(overlap_solver_titles[coarse])

        ax.set_xlabel(r"Number of MPI Ranks, $P$")

        ax.set_xscale("log", base=2)

        P_ticks = overlap_P_unique[
            overlap_P_unique > 1
        ]

        ax.set_xticks(P_ticks)
        ax.set_xticklabels(P_ticks)

        ax.grid(
            True,
            which="both",
            alpha=0.3
        )

        ax.legend(title="Grid Resolution")

    axes[0].set_ylabel(
        r"Overlap Speedup, "
        r"$T_{\mathrm{nonoverlap}}/T_{\mathrm{overlap}}$"
    )

    fig.suptitle(
        "Communication-Computation Overlap Speedup",
        fontsize=14
    )

    plt.tight_layout()

    print("========================================================")

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = (
        figureDirectory /
        "Plot_11_Communication_Overlap_Speedup"
    )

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
# Plot 12: MPI Waiting Time Reduction
# Reduction in Halo Waiting Time per Iteration
# ============================================================

if PLOT_12:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    fig, axes = plt.subplots(
        1, 2,
        figsize=(14, 6),
        sharey=True
    )

    print("========================================================")
    print("            MPI WAITING TIME REDUCTION")
    print("========================================================")

    # --------------------------------------------------------
    # Loop over solver configurations
    # --------------------------------------------------------

    for coarse, ax in enumerate(axes):

        print()
        print(overlap_solver_titles[coarse])
        print("--------------------------------------------------------")

        print(
            f"{'N':>6} "
            f"{'P':>6} "
            f"{'Wait O0 (s)':>15} "
            f"{'Wait O1 (s)':>15} "
            f"{'Reduction (%)':>15}"
        )

        # ----------------------------------------------------
        # Loop over grid resolutions
        # ----------------------------------------------------

        for i, N in enumerate(overlap_N_unique):

            key = (coarse, N)

            if key not in overlap_results:
                continue

            data = overlap_results[key]

            P_values = data["ranks"]

            reduction = data["wait_reduction"]

            mask = (
                (P_values > 1) &
                np.isfinite(reduction)
            )

            if not np.any(mask):
                continue

            # ------------------------------------------------
            # Plot MPI waiting time reduction
            # ------------------------------------------------

            ax.plot(
                P_values[mask],
                np.where(mask, reduction, np.nan)[mask],
                marker="o",
                linestyle="-",
                linewidth=2,
                markersize=6,
                color=overlap_colors[i],
                label=rf"$N={N}$"
            )

            # ------------------------------------------------
            # Print absolute waiting times
            # ------------------------------------------------

            for j in np.flatnonzero(mask):

                print(
                    f"{N:>6d} "
                    f"{P_values[j]:>6d} "
                    f"{data['wait_nonoverlap'][j]:>15.6e} "
                    f"{data['wait_overlap'][j]:>15.6e} "
                    f"{reduction[j]:>15.4f}"
                )

        # ----------------------------------------------------
        # Reference lines
        # ----------------------------------------------------

        ax.axhline(
            0.0,
            color="black",
            linestyle="--",
            linewidth=2,
            label="No Improvement"
        )

        ax.axhline(
            100.0,
            color="gray",
            linestyle=":",
            linewidth=1.5,
            label="Complete Reduction"
        )

        # ----------------------------------------------------
        # Formatting
        # ----------------------------------------------------

        ax.set_title(overlap_solver_titles[coarse])

        ax.set_xlabel(r"Number of MPI Ranks, $P$")

        ax.set_xscale("log", base=2)

        P_ticks = overlap_P_unique[
            overlap_P_unique > 1
        ]

        ax.set_xticks(P_ticks)
        ax.set_xticklabels(P_ticks)

        ax.grid(
            True,
            which="both",
            alpha=0.3
        )

        ax.legend(title="Grid Resolution")

    axes[0].set_ylabel(
        r"MPI Waiting Time Reduction (\%)"
    )

    fig.suptitle(
        "MPI Waiting Time Reduction per PCG Iteration",
        fontsize=14
    )

    plt.tight_layout()

    print("========================================================")

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = (
        figureDirectory /
        "Plot_12_MPI_Waiting_Time_Reduction"
    )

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
# Plot 13: Communication Overhead
# Communication Fraction vs MPI Ranks
# ============================================================

if PLOT_13:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    N_plot_values = [63, 127, 511]

    fig, axes = plt.subplots(
        1, 2,
        figsize=(14, 6),
        sharey=True
    )

    print("========================================================")
    print("              COMMUNICATION OVERHEAD")
    print("========================================================")

    # --------------------------------------------------------
    # Loop over solver configurations
    # --------------------------------------------------------

    for coarse, ax in enumerate(axes):

        print()
        print(overlap_solver_titles[coarse])
        print("--------------------------------------------------------")

        print(
            f"{'N':>6} "
            f"{'P':>6} "
            f"{'O0 (%)':>12} "
            f"{'O1 (%)':>12} "
            f"{'Reduction (pp)':>16}"
        )

        # ----------------------------------------------------
        # Loop over selected grid resolutions
        # ----------------------------------------------------

        for i, N in enumerate(overlap_N_unique):

            if N not in N_plot_values:
                continue

            key = (coarse, N)

            if key not in overlap_results:
                continue

            data = overlap_results[key]

            P_values = data["ranks"]

            comm_nonoverlap = (
                data["communication_nonoverlap"]
            )

            comm_overlap = (
                data["communication_overlap"]
            )

            mask = (
                (P_values > 1) &
                np.isfinite(comm_nonoverlap) &
                np.isfinite(comm_overlap)
            )

            if not np.any(mask):
                continue

            # ------------------------------------------------
            # Non-overlapping communication overhead
            # ------------------------------------------------

            ax.plot(
                P_values[mask],
                comm_nonoverlap[mask],
                marker="o",
                linestyle="-",
                linewidth=2,
                markersize=6,
                color=overlap_colors[i],
                label=rf"$N={N}$, Non-overlap"
            )

            # ------------------------------------------------
            # Overlapping communication overhead
            # ------------------------------------------------

            ax.plot(
                P_values[mask],
                comm_overlap[mask],
                marker="s",
                linestyle="--",
                linewidth=2,
                markersize=6,
                markerfacecolor="none",
                color=overlap_colors[i],
                label=rf"$N={N}$, Overlap"
            )

            # ------------------------------------------------
            # Print numerical summary
            # ------------------------------------------------

            for j in np.flatnonzero(mask):

                reduction = (
                    comm_nonoverlap[j] -
                    comm_overlap[j]
                )

                print(
                    f"{N:>6d} "
                    f"{P_values[j]:>6d} "
                    f"{comm_nonoverlap[j]:>12.4f} "
                    f"{comm_overlap[j]:>12.4f} "
                    f"{reduction:>16.4f}"
                )

        # ----------------------------------------------------
        # Formatting
        # ----------------------------------------------------

        ax.set_title(overlap_solver_titles[coarse])

        ax.set_xlabel(r"Number of MPI Ranks, $P$")

        ax.set_xscale("log", base=2)

        P_ticks = overlap_P_unique[
            overlap_P_unique > 1
        ]

        ax.set_xticks(P_ticks)
        ax.set_xticklabels(P_ticks)

        ax.set_ylim(bottom=0)

        ax.grid(
            True,
            which="both",
            alpha=0.3
        )

        ax.legend()

    axes[0].set_ylabel(
        r"Communication Overhead (\%)"
    )

    fig.suptitle(
        "Communication Overhead with and without Overlap",
        fontsize=14
    )

    plt.tight_layout()

    print("========================================================")

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = (
        figureDirectory /
        "Plot_13_Communication_Overhead"
    )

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
# Coarse-Grid Analysis: Benchmark Preparation
# ============================================================

if PLOT_14 or PLOT_15 or PLOT_16 or PLOT_17:

    # --------------------------------------------------------
    # Select valid performance configurations
    # --------------------------------------------------------

    coarse_common_mask = (
        (performance_overlap == COARSE_ANALYSIS_OVERLAP) &
        (performance_rhs == 0) &
        (performance_target_tol == 1e-8) &
        (performance_nx == performance_ny) &
        (performance_ny == performance_nz) &
        np.isfinite(performance_solve_time) &
        (performance_solve_time > 0) &
        (performance_iterations > 0)
    )

    coarse_N_unique = np.sort(
        np.unique(
            performance_nx[coarse_common_mask]
        )
    )

    coarse_colors = plt.cm.viridis(
        np.linspace(0, 0.85, len(coarse_N_unique))
    )

    coarse_results = {}

    # --------------------------------------------------------
    # Loop over fine-grid resolutions and MPI ranks
    # --------------------------------------------------------

    for N in coarse_N_unique:

        for P in COARSE_ANALYSIS_RANKS:

            mask_common = (
                coarse_common_mask &
                (performance_nx == N) &
                (performance_ranks == P)
            )

            # ------------------------------------------------
            # Extract matching baseline configuration
            # ------------------------------------------------

            mask_baseline = (
                mask_common &
                (performance_coarse == 0)
            )

            if not np.any(mask_baseline):
                continue

            # Match processor decomposition and solver settings
            idx = np.flatnonzero(mask_baseline)[0]

            mask_common &= (
                (performance_px == performance_px[idx]) &
                (performance_py == performance_py[idx]) &
                (performance_pz == performance_pz[idx]) &
                (performance_maxit == performance_maxit[idx])
            )

            mask_baseline &= mask_common

            k_baseline = np.median(
                performance_iterations[mask_baseline]
            )

            T_baseline = np.median(
                performance_solve_time[mask_baseline]
            )

            # ------------------------------------------------
            # Identify available coarsening factors
            # ------------------------------------------------

            mask_coarse = (
                mask_common &
                (performance_coarse == 1) &
                np.isfinite(performance_coarse_setup_time) &
                (performance_coarse_setup_time > 0)
            )

            S_unique = np.sort(
                np.unique(
                    performance_s[mask_coarse]
                )
            )

            if len(S_unique) == 0:
                continue

            results = {
                "s": [],
                "coarse_unknowns": [],
                "iterations": [],
                "solve_time": [],
                "setup_time": [],
                "total_time": [],
                "time_per_iteration": [],
                "iteration_reduction": [],
                "solve_speedup": [],
                "total_speedup": []
            }

            # ------------------------------------------------
            # Loop over coarsening factors
            # ------------------------------------------------

            for S in S_unique:

                mask = (
                    mask_coarse &
                    (performance_s == S)
                )

                iterations = performance_iterations[mask]

                solve_times = performance_solve_time[mask]

                setup_times = (
                    performance_coarse_setup_time[mask]
                )

                total_times = solve_times + setup_times

                Nc = np.median(
                    performance_coarse_unknowns[mask]
                )

                k = np.median(iterations)

                T_solve = np.median(solve_times)

                T_setup = np.median(setup_times)

                T_total = np.median(total_times)

                t_iter = np.median(
                    solve_times / iterations
                )

                # --------------------------------------------
                # Store coarse-grid performance
                # --------------------------------------------

                results["s"].append(S)

                results["coarse_unknowns"].append(Nc)

                results["iterations"].append(k)

                results["solve_time"].append(T_solve)

                results["setup_time"].append(T_setup)

                results["total_time"].append(T_total)

                results["time_per_iteration"].append(t_iter)

                results["iteration_reduction"].append(
                    k_baseline / k
                )

                results["solve_speedup"].append(
                    T_baseline / T_solve
                )

                results["total_speedup"].append(
                    T_baseline / T_total
                )

            # ------------------------------------------------
            # Convert results to NumPy arrays
            # ------------------------------------------------

            for key in results:

                results[key] = np.array(results[key])

            # Store reference baseline measurements
            results["baseline_iterations"] = k_baseline

            results["baseline_time"] = T_baseline

            coarse_results[(N, P)] = results

    # --------------------------------------------------------
    # Identify available coarsening factors
    # --------------------------------------------------------

    coarse_S_all = np.array(
        sorted({
            int(S)
            for data in coarse_results.values()
            for S in data["s"]
        })
    )

# ============================================================
# Plot 14: Coarsening Factor vs Iteration Count
# ============================================================

if PLOT_14:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    fig, axes = plt.subplots(
        1, len(COARSE_ANALYSIS_RANKS),
        figsize=(7*len(COARSE_ANALYSIS_RANKS), 6),
        sharey=True,
        squeeze=False
    )

    axes = axes.ravel()

    # Artificial plotting coordinate for the baseline
    S_baseline = 2 * np.max(coarse_S_all)

    print("========================================================")
    print("         COARSENING FACTOR VS ITERATION COUNT")
    print("========================================================")

    # --------------------------------------------------------
    # Loop over MPI rank counts
    # --------------------------------------------------------

    for ax, P in zip(axes, COARSE_ANALYSIS_RANKS):

        print()
        print(f"MPI Ranks: {P}")

        print(
            f"{'N':>8} "
            f"{'Baseline k':>12} "
            f"{'Minimum k':>12} "
            f"{'Best S':>8} "
            f"{'Reduction':>12}"
        )

        print("--------------------------------------------------------")

        # ----------------------------------------------------
        # Loop over fine-grid resolutions
        # ----------------------------------------------------

        for i, N in enumerate(coarse_N_unique):

            key = (N, P)

            if key not in coarse_results:
                continue

            data = coarse_results[key]

            S_values = data["s"]

            k_values = data["iterations"]

            k_baseline = data["baseline_iterations"]

            # ------------------------------------------------
            # Plot coarse-grid configurations
            # ------------------------------------------------

            ax.plot(
                S_values,
                k_values,
                marker="o",
                linestyle="-",
                linewidth=2,
                markersize=6,
                color=coarse_colors[i],
                label=rf"$N={N}$"
            )

            # ------------------------------------------------
            # Plot baseline separately
            # ------------------------------------------------

            ax.plot(
                S_baseline,
                k_baseline,
                marker="s",
                linestyle="none",
                markersize=8,
                markerfacecolor="none",
                markeredgewidth=2,
                color=coarse_colors[i]
            )

            # ------------------------------------------------
            # Numerical summary
            # ------------------------------------------------

            idx_best = np.argmin(k_values)

            reduction = (
                k_baseline /
                k_values[idx_best]
            )

            print(
                f"{N:>8d} "
                f"{k_baseline:>12.0f} "
                f"{k_values[idx_best]:>12.0f} "
                f"{S_values[idx_best]:>8.0f} "
                f"{reduction:>11.4f}x"
            )

        # ----------------------------------------------------
        # Formatting
        # ----------------------------------------------------

        ax.set_title(rf"$P={P}$ MPI Ranks")

        ax.set_xlabel(r"Coarsening Factor, $S$")

        ax.set_xscale("log", base=2)

        ax.set_yscale("log")

        ticks = np.append(
            coarse_S_all,
            S_baseline
        )

        labels = [
            str(int(S))
            for S in coarse_S_all
        ] + ["Jacobi"]

        ax.set_xticks(ticks)

        ax.set_xticklabels(labels)

        ax.axvline(
            np.sqrt(np.max(coarse_S_all)*S_baseline),
            color="gray",
            linestyle=":",
            linewidth=1
        )

        ax.grid(
            True,
            which="both",
            alpha=0.3
        )

        ax.legend(title="Grid Resolution")

    axes[0].set_ylabel(
        r"Number of PCG Iterations, $k$"
    )

    fig.suptitle(
        "Coarse-Grid Preconditioner: Iteration Count",
        fontsize=14
    )

    plt.tight_layout()

    print("========================================================")

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = (
        figureDirectory /
        "Plot_14_Coarsening_Factor_Iterations"
    )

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
# Plot 15: Coarsening Factor vs Solve Time
# ============================================================

if PLOT_15:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    fig, axes = plt.subplots(
        1, len(COARSE_ANALYSIS_RANKS),
        figsize=(7*len(COARSE_ANALYSIS_RANKS), 6),
        sharey=True,
        squeeze=False
    )

    axes = axes.ravel()

    S_baseline = 2 * np.max(coarse_S_all)

    print("========================================================")
    print("           COARSENING FACTOR VS SOLVE TIME")
    print("========================================================")

    # --------------------------------------------------------
    # Loop over MPI rank counts
    # --------------------------------------------------------

    for ax, P in zip(axes, COARSE_ANALYSIS_RANKS):

        print()
        print(f"MPI Ranks: {P}")

        print(
            f"{'N':>8} "
            f"{'Baseline (s)':>15} "
            f"{'Best (s)':>15} "
            f"{'Optimal S':>12} "
            f"{'Speedup':>12}"
        )

        print("---------------------------------------------------------------")

        # ----------------------------------------------------
        # Loop over fine-grid resolutions
        # ----------------------------------------------------

        for i, N in enumerate(coarse_N_unique):

            key = (N, P)

            if key not in coarse_results:
                continue

            data = coarse_results[key]

            S_values = data["s"]

            T_values = data["solve_time"]

            T_baseline = data["baseline_time"]

            # ------------------------------------------------
            # Plot coarse-grid solve times
            # ------------------------------------------------

            ax.plot(
                S_values,
                T_values,
                marker="o",
                linestyle="-",
                linewidth=2,
                markersize=6,
                color=coarse_colors[i],
                label=rf"$N={N}$"
            )

            # ------------------------------------------------
            # Plot baseline solve time
            # ------------------------------------------------

            ax.plot(
                S_baseline,
                T_baseline,
                marker="s",
                linestyle="none",
                markersize=8,
                markerfacecolor="none",
                markeredgewidth=2,
                color=coarse_colors[i]
            )

            # ------------------------------------------------
            # Identify optimal tested configuration
            # ------------------------------------------------

            idx_best = np.argmin(T_values)

            if T_values[idx_best] < T_baseline:

                S_best = S_values[idx_best]

                T_best = T_values[idx_best]

                optimal_label = str(int(S_best))

            else:

                S_best = S_baseline

                T_best = T_baseline

                optimal_label = "Jacobi"

            # ------------------------------------------------
            # Highlight optimal configuration
            # ------------------------------------------------

            ax.scatter(
                S_best,
                T_best,
                marker="*",
                s=180,
                color=coarse_colors[i],
                edgecolors="black",
                linewidths=0.8,
                zorder=5
            )

            speedup = T_baseline / T_best

            print(
                f"{N:>8d} "
                f"{T_baseline:>15.6e} "
                f"{T_best:>15.6e} "
                f"{optimal_label:>12} "
                f"{speedup:>11.4f}x"
            )

        # ----------------------------------------------------
        # Formatting
        # ----------------------------------------------------

        ax.set_title(rf"$P={P}$ MPI Ranks")

        ax.set_xlabel(r"Coarsening Factor, $S$")

        ax.set_xscale("log", base=2)

        ax.set_yscale("log")

        ticks = np.append(
            coarse_S_all,
            S_baseline
        )

        labels = [
            str(int(S))
            for S in coarse_S_all
        ] + ["Jacobi"]

        ax.set_xticks(ticks)

        ax.set_xticklabels(labels)

        ax.axvline(
            np.sqrt(np.max(coarse_S_all)*S_baseline),
            color="gray",
            linestyle=":",
            linewidth=1
        )

        ax.grid(
            True,
            which="both",
            alpha=0.3
        )

        ax.scatter(
            [],
            [],
            marker="*",
            s=180,
            color="gray",
            edgecolors="black",
            label="Minimum Solve Time"
        )

        ax.legend()

    axes[0].set_ylabel(
        r"Solve Time, $T_{\mathrm{solve}}$ (s)"
    )

    fig.suptitle(
        "Coarse-Grid Preconditioner: Solve Time",
        fontsize=14
    )

    plt.tight_layout()

    print("========================================================")

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = (
        figureDirectory /
        "Plot_15_Coarsening_Factor_Solve_Time"
    )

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
# Plot 16: Coarse-Grid Construction Cost
# Setup Time vs Number of Coarse-Grid Unknowns
# ============================================================

if PLOT_16:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    fig, axes = plt.subplots(
        1, len(COARSE_ANALYSIS_RANKS),
        figsize=(7*len(COARSE_ANALYSIS_RANKS), 6),
        sharey=True,
        squeeze=False
    )

    axes = axes.ravel()

    print("========================================================")
    print("            COARSE-GRID CONSTRUCTION COST")
    print("========================================================")

    # --------------------------------------------------------
    # Loop over MPI rank counts
    # --------------------------------------------------------

    for ax, P in zip(axes, COARSE_ANALYSIS_RANKS):

        print()
        print(f"MPI Ranks: {P}")

        print(
            f"{'N':>8} "
            f"{'Nc Min':>10} "
            f"{'Nc Max':>10} "
            f"{'Setup Min (s)':>15} "
            f"{'Setup Max (s)':>15} "
            f"{'Exponent':>12}"
        )

        print("--------------------------------------------------------------------------")

        # ----------------------------------------------------
        # Loop over fine-grid resolutions
        # ----------------------------------------------------

        for i, N in enumerate(coarse_N_unique):

            key = (N, P)

            if key not in coarse_results:
                continue

            data = coarse_results[key]

            Nc_values = data["coarse_unknowns"]

            T_values = data["setup_time"]

            # ------------------------------------------------
            # Sort by coarse-grid unknowns
            # ------------------------------------------------

            order = np.argsort(Nc_values)

            Nc_values = Nc_values[order]

            T_values = T_values[order]

            mask = (
                np.isfinite(T_values) &
                (T_values > 0) &
                (Nc_values > 0)
            )

            Nc_values = Nc_values[mask]

            T_values = T_values[mask]

            if len(Nc_values) == 0:
                continue

            # ------------------------------------------------
            # Plot construction cost
            # ------------------------------------------------

            ax.plot(
                Nc_values,
                T_values,
                marker="o",
                linestyle="-",
                linewidth=2,
                markersize=6,
                color=coarse_colors[i],
                label=rf"$N={N}$"
            )

            # ------------------------------------------------
            # Fit observed construction scaling
            # ------------------------------------------------

            if len(Nc_values) >= 3:

                slope, intercept = np.polyfit(
                    np.log(Nc_values),
                    np.log(T_values),
                    1
                )

                slope_label = f"{slope:.4f}"

            else:

                slope_label = "N/A"

            print(
                f"{N:>8d} "
                f"{np.min(Nc_values):>10.0f} "
                f"{np.max(Nc_values):>10.0f} "
                f"{np.min(T_values):>15.6e} "
                f"{np.max(T_values):>15.6e} "
                f"{slope_label:>12}"
            )

        # ----------------------------------------------------
        # Formatting
        # ----------------------------------------------------

        ax.set_title(rf"$P={P}$ MPI Ranks")

        ax.set_xlabel(
            r"Number of Coarse-Grid Unknowns, $N_c$"
        )

        ax.set_xscale("log")

        ax.set_yscale("log")

        ax.grid(
            True,
            which="both",
            alpha=0.3
        )

        ax.legend(title="Grid Resolution")

    axes[0].set_ylabel(
        r"Coarse Setup Time, $T_{\mathrm{setup}}$ (s)"
    )

    fig.suptitle(
        "Coarse-Grid Inverse Construction Cost",
        fontsize=14
    )

    plt.tight_layout()

    print("========================================================")

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = (
        figureDirectory /
        "Plot_16_Coarse_Grid_Construction_Cost"
    )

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
# Plot 17: Total Time to Solution
# Coarse Setup + PCG Solve
# ============================================================

if PLOT_17:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    fig, axes = plt.subplots(
        1, len(COARSE_ANALYSIS_RANKS),
        figsize=(7*len(COARSE_ANALYSIS_RANKS), 6),
        sharey=True,
        squeeze=False
    )

    axes = axes.ravel()

    S_baseline = 2 * np.max(coarse_S_all)

    print("========================================================")
    print("               TOTAL TIME TO SOLUTION")
    print("========================================================")

    # --------------------------------------------------------
    # Loop over MPI rank counts
    # --------------------------------------------------------

    for ax, P in zip(axes, COARSE_ANALYSIS_RANKS):

        print()
        print(f"MPI Ranks: {P}")

        print(
            f"{'N':>8} "
            f"{'Baseline (s)':>15} "
            f"{'Best Coarse (s)':>17} "
            f"{'Best Coarse S':>15} "
            f"{'Winner':>12} "
            f"{'Coarse Speedup':>16}"
        )

        print("-------------------------------------------------------------------------------------")

        # ----------------------------------------------------
        # Loop over fine-grid resolutions
        # ----------------------------------------------------

        for i, N in enumerate(coarse_N_unique):

            key = (N, P)

            if key not in coarse_results:
                continue

            data = coarse_results[key]

            S_values = data["s"]

            T_values = data["total_time"]

            T_baseline = data["baseline_time"]

            # ------------------------------------------------
            # Plot total coarse-grid execution time
            # ------------------------------------------------

            ax.plot(
                S_values,
                T_values,
                marker="o",
                linestyle="-",
                linewidth=2,
                markersize=6,
                color=coarse_colors[i],
                label=rf"$N={N}$"
            )

            # ------------------------------------------------
            # Plot baseline execution time
            # ------------------------------------------------

            ax.plot(
                S_baseline,
                T_baseline,
                marker="s",
                linestyle="none",
                markersize=8,
                markerfacecolor="none",
                markeredgewidth=2,
                color=coarse_colors[i]
            )

            # ------------------------------------------------
            # Identify fastest coarse-grid configuration
            # ------------------------------------------------

            idx_best = np.argmin(T_values)

            S_coarse_best = S_values[idx_best]

            T_coarse_best = T_values[idx_best]

            coarse_speedup = (
                T_baseline / T_coarse_best
            )

            # ------------------------------------------------
            # Compare against baseline solver
            # ------------------------------------------------

            if T_coarse_best < T_baseline:

                S_best = S_coarse_best

                T_best = T_coarse_best

                winner = str(int(S_best))

            else:

                S_best = S_baseline

                T_best = T_baseline

                winner = "Jacobi"

            # ------------------------------------------------
            # Highlight fastest tested configuration
            # ------------------------------------------------

            ax.scatter(
                S_best,
                T_best,
                marker="*",
                s=180,
                color=coarse_colors[i],
                edgecolors="black",
                linewidths=0.8,
                zorder=5
            )

            # ------------------------------------------------
            # Print numerical summary
            # ------------------------------------------------

            print(
                f"{N:>8d} "
                f"{T_baseline:>15.6e} "
                f"{T_coarse_best:>17.6e} "
                f"{S_coarse_best:>15.0f} "
                f"{winner:>12} "
                f"{coarse_speedup:>15.4f}x"
            )

        # ----------------------------------------------------
        # Formatting
        # ----------------------------------------------------

        ax.set_title(rf"$P={P}$ MPI Ranks")

        ax.set_xlabel(r"Coarsening Factor, $S$")

        ax.set_xscale("log", base=2)

        ax.set_yscale("log")

        ticks = np.append(
            coarse_S_all,
            S_baseline
        )

        labels = [
            str(int(S))
            for S in coarse_S_all
        ] + ["Jacobi"]

        ax.set_xticks(ticks)

        ax.set_xticklabels(labels)

        ax.axvline(
            np.sqrt(np.max(coarse_S_all)*S_baseline),
            color="gray",
            linestyle=":",
            linewidth=1
        )

        ax.grid(
            True,
            which="both",
            alpha=0.3
        )

        ax.scatter(
            [],
            [],
            marker="*",
            s=180,
            color="gray",
            edgecolors="black",
            label="Minimum Total Time"
        )

        ax.legend()

    axes[0].set_ylabel(
        r"Total Time, $T_{\mathrm{setup}}"
        r"+T_{\mathrm{solve}}$ (s)"
    )

    fig.suptitle(
        "Coarse-Grid Preconditioner: Total Time to Solution",
        fontsize=14
    )

    plt.tight_layout()

    print("========================================================")

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = (
        figureDirectory /
        "Plot_17_Total_Time_to_Solution"
    )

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
# Detailed Timing Analysis: Shared Functions
# ============================================================

if PLOT_18 or PLOT_19 or PLOT_20:

    # --------------------------------------------------------
    # Common benchmark mask
    # --------------------------------------------------------

    timing_common_mask = (
        (performance_overlap == TIMING_OVERLAP) &
        (performance_rhs == 0) &
        (performance_target_tol == 1e-8) &
        (performance_nx == performance_ny) &
        (performance_ny == performance_nz) &
        np.isfinite(performance_solve_time) &
        (performance_solve_time > 0) &
        (performance_iterations > 0)
    )

    # --------------------------------------------------------
    # Consistent timing colors
    # --------------------------------------------------------

    timing_color_matvec = "#31688E"
    timing_color_preconditioner = "#35B779"
    timing_color_dot = "#440154"
    timing_color_vector = "#90D743"

    timing_color_halo = "#E69F00"
    timing_color_reduction = "#D55E00"
    timing_color_prec_comm = "#CC79A7"

    timing_color_J = "#31688E"
    timing_color_JT = "#35B779"
    timing_color_inverse = "#440154"
    timing_color_jacobi = "#90D743"
    timing_color_addition = "#56B4E9"

    timing_color_other = "#B0B0B0"

    # --------------------------------------------------------
    # Select representative repetition
    # --------------------------------------------------------

    def timing_select_repetition(mask, times):

        valid_mask = (
            mask &
            np.isfinite(times) &
            (times > 0)
        )

        indices = np.flatnonzero(valid_mask)

        if len(indices) == 0:
            return None

        median_time = np.median(times[indices])

        idx = np.argmin(
            np.abs(times[indices] - median_time)
        )

        return indices[idx]

    # --------------------------------------------------------
    # Validate timing components
    # --------------------------------------------------------

    def timing_validate_components(values, total, label):

        values = np.asarray(values, dtype=float)

        if not np.all(np.isfinite(values)):
            raise ValueError(
                f"Invalid timing components: {label}"
            )

        if not np.isfinite(total) or total <= 0:
            raise ValueError(
                f"Invalid total timing: {label}"
            )

        accounted = np.sum(values)

        tolerance = 1e-5 * total

        if np.any(values < -tolerance):

            print(
                f"WARNING: Negative timing component: {label}"
            )

        if abs(accounted - total) > tolerance:

            print(
                f"WARNING: Timing accounting mismatch: "
                f"{label}"
            )

            print(
                f"  Accounted: {accounted:.6e} s"
            )

            print(
                f"  Reported:  {total:.6e} s"
            )

        return values

    # --------------------------------------------------------
    # Draw stacked bars
    # --------------------------------------------------------

    def timing_stacked_bars(
        ax,
        x_values,
        components,
        labels,
        colors,
        width=0.7
    ):

        components = np.asarray(components)

        positive_bottom = np.zeros(len(x_values))
        negative_bottom = np.zeros(len(x_values))

        for j, label in enumerate(labels):

            values = components[:, j]

            bottom = np.where(
                values >= 0,
                positive_bottom,
                negative_bottom
            )

            ax.bar(
                x_values,
                values,
                bottom=bottom,
                width=width,
                color=colors[j],
                edgecolor="white",
                linewidth=0.5,
                label=label
            )

            positive_bottom += np.maximum(values, 0)
            negative_bottom += np.minimum(values, 0)

    # --------------------------------------------------------
    # Save and display timing figures
    # --------------------------------------------------------

    def timing_save_figure(fig, name):

        filename = figureDirectory / name

        fig.savefig(
            str(filename) + ".pdf",
            bbox_inches="tight"
        )

        fig.savefig(
            str(filename) + ".png",
            dpi=300,
            bbox_inches="tight"
        )

        if SHOW_PLOTS:
            plt.show()

        plt.close(fig)

# ============================================================
# Plot 18: PCG Solver Time Breakdown
# ============================================================

if PLOT_18:

    # --------------------------------------------------------
    # Timing component settings
    # --------------------------------------------------------

    component_labels = [
        "Matrix-vector",
        "Preconditioning",
        "Dot products",
        "Vector updates",
        "Halo exchange",
        "Global reductions",
        "Preconditioner communication",
        "Other"
    ]

    component_colors = [
        timing_color_matvec,
        timing_color_preconditioner,
        timing_color_dot,
        timing_color_vector,
        timing_color_halo,
        timing_color_reduction,
        timing_color_prec_comm,
        timing_color_other
    ]

    solver_titles = [
        "Jacobi-PCG",
        rf"Coarse PCG, $N_c={TIMING_COARSE_N}^3$"
    ]

    print("========================================================")
    print("              PCG SOLVER TIME BREAKDOWN")
    print("========================================================")

    # --------------------------------------------------------
    # Loop over selected fine-grid resolutions
    # --------------------------------------------------------

    for N in TIMING_N_VALUES:

        solver_breakdowns = {}

        for coarse in [0, 1]:

            P_values = []

            time_components = []

            percentage_components = []

            print()
            print(
                f"N = {N}, "
                f"Coarse correction = {coarse}"
            )

            print(
                f"{'P':>6} "
                f"{'Time/iter (s)':>18} "
                f"{'Computation (%)':>18} "
                f"{'Communication (%)':>20}"
            )

            print("-" * 66)

            # ------------------------------------------------
            # Loop over MPI rank counts
            # ------------------------------------------------

            for P in TIMING_P_VALUES:

                mask = (
                    timing_common_mask &
                    (performance_nx == N) &
                    (performance_ranks == P) &
                    (performance_coarse == coarse)
                )

                if coarse == 1:

                    mask &= (
                        performance_coarse_unknowns ==
                        TIMING_COARSE_N**3
                    )

                idx = timing_select_repetition(
                    mask,
                    performance_solve_time
                )

                if idx is None:
                    continue

                k = performance_iterations[idx]

                # --------------------------------------------
                # Exclusive solver timing components
                # --------------------------------------------

                components = np.array([

                    performance_computation_matvec_avg[idx],

                    performance_computation_preconditioner_avg[idx],

                    performance_computation_dot_avg[idx],

                    performance_computation_vector_avg[idx],

                    performance_communication_halo_avg[idx],

                    (
                        performance_communication_allreduce_sum_avg[idx] +
                        performance_communication_allreduce_max_avg[idx]
                    ),

                    performance_communication_preconditioner_avg[idx],

                    performance_solve_other_avg[idx]

                ])

                total = performance_solve_total_avg[idx]

                components = timing_validate_components(
                    components,
                    total,
                    f"N={N}, P={P}, coarse={coarse}"
                )

                # --------------------------------------------
                # Normalize by iteration count
                # --------------------------------------------

                components_per_iteration = (
                    components / k
                )

                percentages = (
                    100.0 * components / total
                )

                P_values.append(P)

                time_components.append(
                    components_per_iteration
                )

                percentage_components.append(
                    percentages
                )

                # --------------------------------------------
                # Print numerical summary
                # --------------------------------------------

                computation_pct = np.sum(
                    percentages[:4]
                )

                communication_pct = np.sum(
                    percentages[4:7]
                )

                print(
                    f"{P:>6d} "
                    f"{total/k:>18.6e} "
                    f"{computation_pct:>18.4f} "
                    f"{communication_pct:>20.4f}"
                )

            if len(P_values) == 0:
                continue

            solver_breakdowns[coarse] = {

                "ranks": np.array(P_values),

                "time": np.array(time_components),

                "percentage": np.array(
                    percentage_components
                )
            }

        if len(solver_breakdowns) == 0:
            continue

        # ----------------------------------------------------
        # Create absolute and percentage breakdown figures
        # ----------------------------------------------------

        for mode in ["time", "percentage"]:

            fig, axes = plt.subplots(
                1, 2,
                figsize=(14, 6),
                sharey=True
            )

            for coarse, ax in enumerate(axes):

                ax.set_title(solver_titles[coarse])

                if coarse not in solver_breakdowns:

                    ax.text(
                        0.5, 0.5,
                        "No available configurations",
                        transform=ax.transAxes,
                        ha="center",
                        va="center"
                    )

                    continue

                data = solver_breakdowns[coarse]

                P_values = data["ranks"]

                x_values = np.arange(
                    len(P_values)
                )

                timing_stacked_bars(
                    ax,
                    x_values,
                    data[mode],
                    component_labels,
                    component_colors
                )

                ax.set_xticks(x_values)

                ax.set_xticklabels(P_values)

                ax.set_xlabel(
                    r"Number of MPI Ranks, $P$"
                )

                ax.grid(
                    True,
                    axis="y",
                    alpha=0.3
                )

                ax.set_axisbelow(True)

                if mode == "percentage":

                    ax.axhline(
                        100,
                        color="black",
                        linestyle="--",
                        linewidth=1
                    )

            # ------------------------------------------------
            # Common formatting
            # ------------------------------------------------

            if mode == "time":

                axes[0].set_ylabel(
                    "Rank-Average Time per Iteration (s)"
                )

                title = (
                    rf"PCG Solver Time Breakdown, "
                    rf"$N={N}^3$"
                )

                filename = (
                    f"Plot_18_Solver_Breakdown_N{N}"
                )

            else:

                axes[0].set_ylabel(
                    "Fraction of Solver Time (%)"
                )

                title = (
                    rf"PCG Solver Percentage Breakdown, "
                    rf"$N={N}^3$"
                )

                filename = (
                    f"Plot_18_Solver_Percentage_N{N}"
                )

            # ------------------------------------------------
            # Shared legend
            # ------------------------------------------------

            handles, labels = [], []

            for ax in axes:

                handles, labels = (
                    ax.get_legend_handles_labels()
                )

                if len(handles) > 0:
                    break

            fig.legend(
                handles,
                labels,
                loc="lower center",
                bbox_to_anchor=(0.5, 0.0),
                ncol=4,
                fontsize=9
            )

            fig.suptitle(
                title,
                fontsize=14
            )

            plt.tight_layout(
                rect=[0, 0.12, 1, 0.94]
            )

            timing_save_figure(
                fig,
                filename
            )

    print("========================================================")

# ============================================================
# Plot 19: Coarse Construction Time Breakdown
# ============================================================

if PLOT_19:

    # --------------------------------------------------------
    # Timing component settings
    # --------------------------------------------------------

    component_labels = [
        r"Prolongation ($J$)",
        r"Fine-grid matvec ($A$)",
        r"Restriction ($J^T$)",
        "Column reduction",
        "Other assembly",
        "Factorization",
        "Inversion",
        "Inverse distribution",
        "Other"
    ]

    component_colors = [
        "#31688E",
        "#56B4E9",
        "#35B779",
        "#E69F00",
        "#BDB76B",
        "#440154",
        "#CC79A7",
        "#D55E00",
        "#B0B0B0"
    ]

    print("========================================================")
    print("          COARSE CONSTRUCTION TIME BREAKDOWN")
    print("========================================================")

    # --------------------------------------------------------
    # Loop over representative fine-grid resolutions
    # --------------------------------------------------------

    for N in TIMING_N_VALUES:

        construction_breakdowns = {}

        # ----------------------------------------------------
        # Loop over selected MPI rank counts
        # ----------------------------------------------------

        for P in TIMING_CONSTRUCTION_RANKS:

            mask_common = (
                timing_common_mask &
                (performance_nx == N) &
                (performance_ranks == P) &
                (performance_coarse == 1) &
                (
                    performance_coarse_setup_time > 0
                )
            )

            Nc_unique = np.sort(
                np.unique(
                    performance_coarse_unknowns[
                        mask_common
                    ]
                )
            )

            Nc_values = []

            time_components = []

            percentage_components = []

            print()
            print(
                f"N = {N}, P = {P}"
            )

            print(
                f"{'Nc':>8} "
                f"{'Setup (s)':>15} "
                f"{'Assembly (%)':>15} "
                f"{'Dense LA (%)':>15}"
            )

            print("-" * 58)

            # ------------------------------------------------
            # Loop over coarse-grid resolutions
            # ------------------------------------------------

            for Nc in Nc_unique:

                mask = (
                    mask_common &
                    (
                        performance_coarse_unknowns ==
                        Nc
                    )
                )

                idx = timing_select_repetition(
                    mask,
                    performance_coarse_setup_time
                )

                if idx is None:
                    continue

                # --------------------------------------------
                # Exclusive construction components
                # --------------------------------------------

                components = np.array([

                    performance_construction_J_avg[idx],

                    performance_construction_matvec_avg[idx],

                    performance_construction_JT_avg[idx],

                    performance_construction_column_reduction_avg[idx],

                    performance_construction_assembly_other_avg[idx],

                    performance_construction_factorization_avg[idx],

                    performance_construction_inversion_avg[idx],

                    performance_construction_distribution_avg[idx],

                    (
                        performance_construction_allocation_avg[idx] +
                        performance_construction_symmetry_avg[idx] +
                        performance_construction_cleanup_avg[idx] +
                        performance_construction_other_avg[idx]
                    )

                ])

                total = (
                    performance_construction_total_avg[idx]
                )

                components = timing_validate_components(
                    components,
                    total,
                    f"N={N}, P={P}, Nc={Nc}"
                )

                percentages = (
                    100.0 * components / total
                )

                Nc_values.append(Nc)

                time_components.append(
                    components
                )

                percentage_components.append(
                    percentages
                )

                # --------------------------------------------
                # Numerical summary
                # --------------------------------------------

                assembly_pct = np.sum(
                    percentages[:5]
                )

                dense_la_pct = np.sum(
                    percentages[5:7]
                )

                print(
                    f"{Nc:>8d} "
                    f"{total:>15.6e} "
                    f"{assembly_pct:>15.4f} "
                    f"{dense_la_pct:>15.4f}"
                )

            if len(Nc_values) == 0:
                continue

            construction_breakdowns[P] = {

                "Nc": np.array(Nc_values),

                "time": np.array(time_components),

                "percentage": np.array(
                    percentage_components
                )
            }

        if len(construction_breakdowns) == 0:
            continue

        # ----------------------------------------------------
        # Generate timing and percentage breakdowns
        # ----------------------------------------------------

        for mode in ["time", "percentage"]:

            fig, axes = plt.subplots(
                1,
                len(TIMING_CONSTRUCTION_RANKS),
                figsize=(
                    7*len(TIMING_CONSTRUCTION_RANKS),
                    6
                ),
                sharey=True,
                squeeze=False
            )

            axes = axes.ravel()

            for ax, P in zip(
                axes,
                TIMING_CONSTRUCTION_RANKS
            ):

                ax.set_title(
                    rf"$P={P}$ MPI Ranks"
                )

                if P not in construction_breakdowns:

                    ax.text(
                        0.5, 0.5,
                        "No available configurations",
                        transform=ax.transAxes,
                        ha="center",
                        va="center"
                    )

                    continue

                data = construction_breakdowns[P]

                Nc_values = data["Nc"]

                x_values = np.arange(
                    len(Nc_values)
                )

                timing_stacked_bars(
                    ax,
                    x_values,
                    data[mode],
                    component_labels,
                    component_colors
                )

                ax.set_xticks(x_values)

                # --------------------------------------------
                # Coarse-grid resolution labels
                # --------------------------------------------

                tick_labels = [
                    rf"${int(round(Nc**(1/3)))}^3$"
                    for Nc in Nc_values
                ]

                ax.set_xticklabels(
                    tick_labels
                )

                ax.set_xlabel(
                    r"Coarse-Grid Unknowns, $N_c$"
                )

                ax.grid(
                    True,
                    axis="y",
                    alpha=0.3
                )

                ax.set_axisbelow(True)

                if mode == "percentage":

                    ax.axhline(
                        100,
                        color="black",
                        linestyle="--",
                        linewidth=1
                    )

            # ------------------------------------------------
            # Formatting
            # ------------------------------------------------

            if mode == "time":

                axes[0].set_ylabel(
                    "Rank-Average Construction Time (s)"
                )

                title = (
                    rf"Coarse Inverse Construction, "
                    rf"$N={N}^3$"
                )

                filename = (
                    f"Plot_19_Construction_Breakdown_N{N}"
                )

            else:

                axes[0].set_ylabel(
                    "Fraction of Construction Time (%)"
                )

                title = (
                    rf"Coarse Construction Percentage "
                    rf"Breakdown, $N={N}^3$"
                )

                filename = (
                    f"Plot_19_Construction_Percentage_N{N}"
                )

            # ------------------------------------------------
            # Shared legend
            # ------------------------------------------------

            handles, labels = [], []

            for ax in axes:

                handles, labels = (
                    ax.get_legend_handles_labels()
                )

                if len(handles) > 0:
                    break

            fig.legend(
                handles,
                labels,
                loc="lower center",
                bbox_to_anchor=(0.5, 0.0),
                ncol=4,
                fontsize=9
            )

            fig.suptitle(
                title,
                fontsize=14
            )

            plt.tight_layout(
                rect=[0, 0.15, 1, 0.94]
            )

            timing_save_figure(
                fig,
                filename
            )

    print("========================================================")

# ============================================================
# Plot 20: Coarse Preconditioner Time Breakdown
# ============================================================

if PLOT_20:

    # --------------------------------------------------------
    # Timing component settings
    # --------------------------------------------------------

    component_labels = [

        "Jacobi",

        r"$J^T$: Computation",
        r"$J^T$: Communication",

        r"$A_c^{-1}$: Computation",
        r"$A_c^{-1}$: Communication",

        r"$J$: Computation",
        r"$J$: Communication",

        "Correction addition"
    ]

    component_colors = [

        "#90D743",

        "#35B779",
        "#A8DBA8",

        "#440154",
        "#B084CC",

        "#31688E",
        "#9ECAE1",

        "#B0B0B0"
    ]

    print("========================================================")
    print("          COARSE PRECONDITIONER TIME BREAKDOWN")
    print("========================================================")

    # --------------------------------------------------------
    # Loop over selected fine-grid resolutions
    # --------------------------------------------------------

    for N in TIMING_N_VALUES:

        preconditioner_breakdowns = {}

        # ----------------------------------------------------
        # Loop over MPI rank counts
        # ----------------------------------------------------

        for P in TIMING_PRECONDITIONER_RANKS:

            mask_common = (
                timing_common_mask &
                (performance_nx == N) &
                (performance_ranks == P) &
                (performance_coarse == 1)
            )

            S_unique = np.sort(
                np.unique(
                    performance_s[mask_common]
                )
            )

            S_values = []

            time_components = []

            percentage_components = []

            print()
            print(
                f"N = {N}, P = {P}"
            )

            print(
                f"{'S':>6} "
                f"{'Nc':>8} "
                f"{'Time/iter (s)':>18} "
                f"{'Communication (%)':>20}"
            )

            print("-" * 56)

            # ------------------------------------------------
            # Loop over coarsening factors
            # ------------------------------------------------

            for S in S_unique:

                mask = (
                    mask_common &
                    (performance_s == S)
                )

                idx = timing_select_repetition(
                    mask,
                    performance_solve_time
                )

                if idx is None:
                    continue

                k = performance_iterations[idx]

                Nc = (
                    performance_coarse_unknowns[idx]
                )

                # --------------------------------------------
                # Exclusive preconditioning components
                # --------------------------------------------

                components = np.array([

                    performance_coarse_jacobi_avg[idx],

                    performance_coarse_JT_comp_avg[idx],

                    performance_coarse_JT_comm_avg[idx],

                    performance_coarse_inverse_comp_avg[idx],

                    performance_coarse_inverse_comm_avg[idx],

                    performance_coarse_J_comp_avg[idx],

                    performance_coarse_J_comm_avg[idx],

                    performance_coarse_addition_avg[idx]

                ])

                total = (
                    performance_coarse_total_avg[idx]
                )

                components = timing_validate_components(
                    components,
                    total,
                    f"N={N}, P={P}, S={S}"
                )

                # --------------------------------------------
                # Normalize by number of PCG iterations
                # --------------------------------------------

                components_per_iteration = (
                    components / k
                )

                percentages = (
                    100.0 * components / total
                )

                S_values.append(S)

                time_components.append(
                    components_per_iteration
                )

                percentage_components.append(
                    percentages
                )

                # --------------------------------------------
                # Numerical summary
                # --------------------------------------------

                communication_pct = (
                    percentages[2] +
                    percentages[4] +
                    percentages[6]
                )

                print(
                    f"{S:>6d} "
                    f"{Nc:>8d} "
                    f"{total/k:>18.6e} "
                    f"{communication_pct:>20.4f}"
                )

            if len(S_values) == 0:
                continue

            # ------------------------------------------------
            # Obtain matching baseline preconditioning time
            # ------------------------------------------------

            mask_baseline = (
                timing_common_mask &
                (performance_nx == N) &
                (performance_ranks == P) &
                (performance_coarse == 0)
            )

            baseline_idx = timing_select_repetition(
                mask_baseline,
                performance_solve_time
            )

            baseline_time = np.nan

            if baseline_idx is not None:

                baseline_time = (

                    (
                        performance_computation_preconditioner_avg[
                            baseline_idx
                        ] +
                        performance_communication_preconditioner_avg[
                            baseline_idx
                        ]
                    )

                    /

                    performance_iterations[
                        baseline_idx
                    ]
                )

            # ------------------------------------------------
            # Store results
            # ------------------------------------------------

            preconditioner_breakdowns[P] = {

                "s": np.array(S_values),

                "time": np.array(time_components),

                "percentage": np.array(
                    percentage_components
                ),

                "baseline_time": baseline_time
            }

        if len(preconditioner_breakdowns) == 0:
            continue

        # ----------------------------------------------------
        # Generate absolute and percentage breakdowns
        # ----------------------------------------------------

        for mode in ["time", "percentage"]:

            fig, axes = plt.subplots(
                1,
                len(TIMING_PRECONDITIONER_RANKS),
                figsize=(
                    7*len(TIMING_PRECONDITIONER_RANKS),
                    6
                ),
                sharey=True,
                squeeze=False
            )

            axes = axes.ravel()

            for ax, P in zip(
                axes,
                TIMING_PRECONDITIONER_RANKS
            ):

                ax.set_title(
                    rf"$P={P}$ MPI Ranks"
                )

                if P not in preconditioner_breakdowns:

                    ax.text(
                        0.5, 0.5,
                        "No available configurations",
                        transform=ax.transAxes,
                        ha="center",
                        va="center"
                    )

                    continue

                data = (
                    preconditioner_breakdowns[P]
                )

                S_values = data["s"]

                x_values = np.arange(
                    len(S_values)
                )

                timing_stacked_bars(
                    ax,
                    x_values,
                    data[mode],
                    component_labels,
                    component_colors
                )

                ax.set_xticks(x_values)

                ax.set_xticklabels(S_values)

                ax.set_xlabel(
                    r"Coarsening Factor, $S$"
                )

                # --------------------------------------------
                # Baseline preconditioning reference
                # --------------------------------------------

                if mode == "time":

                    if np.isfinite(
                        data["baseline_time"]
                    ):

                        ax.axhline(
                            data["baseline_time"],
                            color="black",
                            linestyle="--",
                            linewidth=1.8,
                            label="Baseline Jacobi"
                        )

                else:

                    ax.axhline(
                        100,
                        color="black",
                        linestyle="--",
                        linewidth=1
                    )

                ax.grid(
                    True,
                    axis="y",
                    alpha=0.3
                )

                ax.set_axisbelow(True)

            # ------------------------------------------------
            # Formatting
            # ------------------------------------------------

            if mode == "time":

                axes[0].set_ylabel(
                    "Preconditioning Time per Iteration (s)"
                )

                title = (
                    rf"Coarse Preconditioner Breakdown, "
                    rf"$N={N}^3$"
                )

                filename = (
                    f"Plot_20_Preconditioner_Breakdown_N{N}"
                )

            else:

                axes[0].set_ylabel(
                    "Fraction of Preconditioning Time (%)"
                )

                title = (
                    rf"Coarse Preconditioner Percentage "
                    rf"Breakdown, $N={N}^3$"
                )

                filename = (
                    f"Plot_20_Preconditioner_Percentage_N{N}"
                )

            # ------------------------------------------------
            # Shared legend
            # ------------------------------------------------

            legend_entries = {}

            for ax in axes:

                handles, labels = (
                    ax.get_legend_handles_labels()
                )

                for handle, label in zip(
                    handles,
                    labels
                ):

                    legend_entries[label] = handle

            fig.legend(
                legend_entries.values(),
                legend_entries.keys(),
                loc="lower center",
                bbox_to_anchor=(0.5, 0.0),
                ncol=4,
                fontsize=9
            )

            fig.suptitle(
                title,
                fontsize=14
            )

            plt.tight_layout(
                rect=[0, 0.15, 1, 0.94]
            )

            timing_save_figure(
                fig,
                filename
            )

    print("========================================================")

# ============================================================
# Overall Performance: Benchmark Preparation
# ============================================================

if PLOT_21 or PLOT_22:

    # --------------------------------------------------------
    # Select valid performance configurations
    # --------------------------------------------------------

    amortization_common_mask = (
        (performance_overlap == AMORTIZATION_OVERLAP) &
        (performance_rhs == 0) &
        (performance_target_tol == 1e-8) &
        (performance_nx == performance_ny) &
        (performance_ny == performance_nz) &
        np.isfinite(performance_solve_time) &
        (performance_solve_time > 0) &
        (performance_iterations > 0)
    )

    amortization_N_unique = np.sort(
        np.unique(
            performance_nx[amortization_common_mask]
        )
    )

    amortization_colors = plt.cm.viridis(
        np.linspace(0, 0.85, len(amortization_N_unique))
    )

    amortization_results = {}

    # --------------------------------------------------------
    # Determine required processor counts
    # --------------------------------------------------------

    P_required = sorted(
        set(AMORTIZATION_RANKS) |
        {P for N, P in AMORTIZATION_CASES}
    )

    # --------------------------------------------------------
    # Loop over fine-grid resolutions and MPI ranks
    # --------------------------------------------------------

    for N in amortization_N_unique:

        for P in P_required:

            mask_common = (
                amortization_common_mask &
                (performance_nx == N) &
                (performance_ranks == P)
            )

            # ------------------------------------------------
            # Extract baseline Jacobi-PCG configuration
            # ------------------------------------------------

            mask_baseline = (
                mask_common &
                (performance_coarse == 0)
            )

            if not np.any(mask_baseline):
                continue

            # ------------------------------------------------
            # Match processor decomposition and solver settings
            # ------------------------------------------------

            idx = np.flatnonzero(mask_baseline)[0]

            mask_common &= (
                (performance_px == performance_px[idx]) &
                (performance_py == performance_py[idx]) &
                (performance_pz == performance_pz[idx]) &
                (performance_maxit == performance_maxit[idx])
            )

            mask_baseline &= mask_common

            T_baseline = np.median(
                performance_solve_time[mask_baseline]
            )

            k_baseline = np.median(
                performance_iterations[mask_baseline]
            )

            # ------------------------------------------------
            # Extract coarse-grid configurations
            # ------------------------------------------------

            mask_coarse = (
                mask_common &
                (performance_coarse == 1) &
                np.isfinite(performance_coarse_setup_time) &
                (performance_coarse_setup_time > 0)
            )

            S_unique = np.sort(
                np.unique(
                    performance_s[mask_coarse]
                )
            )

            if len(S_unique) == 0:
                continue

            results = {
                "s": [],
                "coarse_unknowns": [],
                "iterations": [],
                "setup_time": [],
                "solve_time": [],
                "break_even": [],
                "asymptotic_speedup": [],
                "single_solve_speedup": [],
                "time_saved_per_solve": []
            }

            # ------------------------------------------------
            # Loop over available coarsening factors
            # ------------------------------------------------

            for S in S_unique:

                mask = (
                    mask_coarse &
                    (performance_s == S)
                )

                Nc = np.median(
                    performance_coarse_unknowns[mask]
                )

                k = np.median(
                    performance_iterations[mask]
                )

                T_setup = np.median(
                    performance_coarse_setup_time[mask]
                )

                T_solve = np.median(
                    performance_solve_time[mask]
                )

                # --------------------------------------------
                # Calculate time savings per additional solve
                # --------------------------------------------

                time_saved = T_baseline - T_solve

                # --------------------------------------------
                # Calculate break-even number of solves
                # --------------------------------------------

                if time_saved > 0:

                    # Smallest integer number of solves for
                    # which coarse PCG is strictly faster

                    break_even = (
                        np.floor(T_setup / time_saved) + 1
                    )

                else:

                    # Construction cost can never be recovered
                    break_even = np.inf

                # --------------------------------------------
                # Asymptotic speedup
                # --------------------------------------------

                asymptotic_speedup = (
                    T_baseline / T_solve
                )

                # --------------------------------------------
                # Single-solve speedup
                # --------------------------------------------

                single_solve_speedup = (
                    T_baseline /
                    (T_setup + T_solve)
                )

                # --------------------------------------------
                # Store results
                # --------------------------------------------

                results["s"].append(S)

                results["coarse_unknowns"].append(Nc)

                results["iterations"].append(k)

                results["setup_time"].append(T_setup)

                results["solve_time"].append(T_solve)

                results["break_even"].append(break_even)

                results["asymptotic_speedup"].append(
                    asymptotic_speedup
                )

                results["single_solve_speedup"].append(
                    single_solve_speedup
                )

                results["time_saved_per_solve"].append(
                    time_saved
                )

            # ------------------------------------------------
            # Convert results to NumPy arrays
            # ------------------------------------------------

            for key in results:

                results[key] = np.array(results[key])

            # ------------------------------------------------
            # Store baseline measurements
            # ------------------------------------------------

            results["baseline_time"] = T_baseline

            results["baseline_iterations"] = k_baseline

            amortization_results[(N, P)] = results

    # --------------------------------------------------------
    # Identify all available coarsening factors
    # --------------------------------------------------------

    amortization_S_all = np.array(
        sorted({
            int(S)
            for data in amortization_results.values()
            for S in data["s"]
        })
    )

# ============================================================
# Plot 21: Break-Even Number of Solves
# ============================================================

if PLOT_21 and len(amortization_results) > 0:

    # --------------------------------------------------------
    # Plot settings
    # --------------------------------------------------------

    fig, axes = plt.subplots(
        1,
        len(AMORTIZATION_RANKS),
        figsize=(7*len(AMORTIZATION_RANKS), 6),
        sharey=True,
        squeeze=False
    )

    axes = axes.ravel()

    print("========================================================")
    print("             BREAK-EVEN NUMBER OF SOLVES")
    print("========================================================")

    # --------------------------------------------------------
    # Determine common finite vertical-axis range
    # --------------------------------------------------------

    finite_break_even = []

    for N, P in amortization_results:

        if P not in AMORTIZATION_RANKS:
            continue

        values = amortization_results[(N, P)]["break_even"]

        finite_break_even.extend(
            values[np.isfinite(values)]
        )

    if len(finite_break_even) > 0:

        y_max = max(
            10.0,
            2.0*np.max(finite_break_even)
        )

    else:

        y_max = 10.0

    # --------------------------------------------------------
    # Loop over MPI rank counts
    # --------------------------------------------------------

    for ax, P in zip(axes, AMORTIZATION_RANKS):

        print()
        print(f"MPI Ranks: {P}")

        print(
            f"{'N':>6} "
            f"{'S':>6} "
            f"{'Nc':>8} "
            f"{'Setup (s)':>14} "
            f"{'Savings (s)':>14} "
            f"{'Break-Even':>14}"
        )

        print("-" * 70)

        # ----------------------------------------------------
        # Loop over fine-grid resolutions
        # ----------------------------------------------------

        for i, N in enumerate(amortization_N_unique):

            key = (N, P)

            if key not in amortization_results:
                continue

            data = amortization_results[key]

            S_values = data["s"]

            break_even = data["break_even"]

            finite_mask = np.isfinite(break_even)

            # ------------------------------------------------
            # Plot finite break-even points
            # ------------------------------------------------

            # NaN values prevent connecting curves through
            # configurations that never break even

            y_values = np.where(
                finite_mask,
                break_even,
                np.nan
            )

            ax.plot(
                S_values,
                y_values,
                marker="o",
                linestyle="-",
                linewidth=2,
                markersize=6,
                color=amortization_colors[i],
                label=rf"$N={N}$"
            )

            # ------------------------------------------------
            # Mark configurations that never break even
            # ------------------------------------------------

            if np.any(~finite_mask):

                ax.plot(
                    S_values[~finite_mask],
                    np.full(
                        np.count_nonzero(~finite_mask),
                        0.96
                    ),
                    transform=ax.get_xaxis_transform(),
                    marker="x",
                    linestyle="none",
                    markersize=9,
                    markeredgewidth=2,
                    color=amortization_colors[i],
                    clip_on=False
                )

            # ------------------------------------------------
            # Print numerical summary
            # ------------------------------------------------

            for j, S in enumerate(S_values):

                if np.isfinite(break_even[j]):

                    break_even_label = (
                        f"{break_even[j]:.0f}"
                    )

                else:

                    break_even_label = "Never"

                print(
                    f"{N:>6d} "
                    f"{S:>6.0f} "
                    f"{data['coarse_unknowns'][j]:>8.0f} "
                    f"{data['setup_time'][j]:>14.6e} "
                    f"{data['time_saved_per_solve'][j]:>14.6e} "
                    f"{break_even_label:>14}"
                )

            # ------------------------------------------------
            # Identify fastest amortization configuration
            # ------------------------------------------------

            if np.any(finite_mask):

                idx_best = np.argmin(
                    np.where(
                        finite_mask,
                        break_even,
                        np.inf
                    )
                )

                ax.scatter(
                    S_values[idx_best],
                    break_even[idx_best],
                    marker="*",
                    s=180,
                    color=amortization_colors[i],
                    edgecolors="black",
                    linewidths=0.8,
                    zorder=5
                )

        # ----------------------------------------------------
        # Single-solve reference
        # ----------------------------------------------------

        ax.axhline(
            1,
            color="black",
            linestyle="--",
            linewidth=1.5,
            label="Single Solve"
        )

        # ----------------------------------------------------
        # Additional legend entries
        # ----------------------------------------------------

        ax.plot(
            [],
            [],
            marker="x",
            linestyle="none",
            markersize=8,
            markeredgewidth=2,
            color="gray",
            label="Never Breaks Even"
        )

        ax.scatter(
            [],
            [],
            marker="*",
            s=180,
            color="gray",
            edgecolors="black",
            label="Minimum Break-Even"
        )

        # ----------------------------------------------------
        # Formatting
        # ----------------------------------------------------

        ax.set_title(
            rf"$P={P}$ MPI Ranks"
        )

        ax.set_xlabel(
            r"Coarsening Factor, $S$"
        )

        ax.set_xscale("log", base=2)

        ax.set_yscale("log")

        ax.set_xticks(amortization_S_all)

        ax.set_xticklabels([
            str(S)
            for S in amortization_S_all
        ])

        ax.set_ylim(0.8, y_max)

        ax.grid(
            True,
            which="both",
            alpha=0.3
        )

        ax.legend(fontsize=9)

    axes[0].set_ylabel(
        r"Minimum Number of Solves, $m_{\mathrm{BE}}$"
    )

    fig.suptitle(
        "Coarse-Grid Preconditioner: Break-Even Analysis",
        fontsize=14
    )

    plt.tight_layout()

    print("========================================================")

    # --------------------------------------------------------
    # Save and display
    # --------------------------------------------------------

    filename = (
        figureDirectory /
        "Plot_21_Break_Even_Number_of_Solves"
    )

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
# Plot 22: Amortized Algorithmic Speedup
# ============================================================

if PLOT_22 and len(amortization_results) > 0:

    # --------------------------------------------------------
    # Select available representative configurations
    # --------------------------------------------------------

    available_cases = [
        (N, P)
        for N, P in AMORTIZATION_CASES
        if (N, P) in amortization_results
    ]

    if len(available_cases) == 0:

        print(
            "WARNING: No available configurations "
            "for Plot 22"
        )

    else:

        # ----------------------------------------------------
        # Plot settings
        # ----------------------------------------------------

        fig, axes = plt.subplots(
            1,
            len(available_cases),
            figsize=(7*len(available_cases), 6),
            sharey=True,
            squeeze=False
        )

        axes = axes.ravel()

        # Use integer numbers of repeated solves

        m_values = np.unique(
            np.round(
                np.geomspace(
                    1,
                    AMORTIZATION_MAX_SOLVES,
                    400
                )
            ).astype(int)
        )

        # ----------------------------------------------------
        # Consistent colors for coarsening factors
        # ----------------------------------------------------

        S_plot_all = sorted({
            int(S)
            for key in available_cases
            for S in amortization_results[key]["s"]
        })

        colors = plt.cm.viridis(
            np.linspace(
                0,
                0.85,
                len(S_plot_all)
            )
        )

        S_colors = {
            S: colors[i]
            for i, S in enumerate(S_plot_all)
        }

        print("========================================================")
        print("            AMORTIZED ALGORITHMIC SPEEDUP")
        print("========================================================")

        # ----------------------------------------------------
        # Loop over representative configurations
        # ----------------------------------------------------

        for ax, (N, P) in zip(
            axes,
            available_cases
        ):

            data = amortization_results[(N, P)]

            S_values = data["s"]

            T_baseline = data["baseline_time"]

            print()
            print(f"N = {N}, P = {P}")

            print(
                f"{'S':>6} "
                f"{'Nc':>8} "
                f"{'Speedup(1)':>12} "
                f"{'Speedup(10)':>12} "
                f"{'Speedup(100)':>14} "
                f"{'Speedup(1000)':>15} "
                f"{'Limit':>10}"
            )

            print("-" * 85)

            # ------------------------------------------------
            # Loop over coarsening factors
            # ------------------------------------------------

            for j, S in enumerate(S_values):

                T_setup = data["setup_time"][j]

                T_solve = data["solve_time"][j]

                Nc = data["coarse_unknowns"][j]

                break_even = data["break_even"][j]

                asymptotic_speedup = (
                    data["asymptotic_speedup"][j]
                )

                # --------------------------------------------
                # Calculate amortized speedup
                # --------------------------------------------

                speedup_values = (

                    m_values * T_baseline

                    /

                    (
                        T_setup +
                        m_values*T_solve
                    )

                )

                # --------------------------------------------
                # Plot speedup curve
                # --------------------------------------------

                ax.plot(
                    m_values,
                    speedup_values,
                    linestyle="-",
                    linewidth=2,
                    color=S_colors[int(S)],
                    label=rf"$S={int(S)}$"
                )

                # --------------------------------------------
                # Plot asymptotic speedup
                # --------------------------------------------

                ax.axhline(
                    asymptotic_speedup,
                    color=S_colors[int(S)],
                    linestyle=":",
                    linewidth=1.3,
                    alpha=0.7
                )

                # --------------------------------------------
                # Highlight break-even point
                # --------------------------------------------

                if (
                    np.isfinite(break_even) and
                    break_even <= AMORTIZATION_MAX_SOLVES
                ):

                    speedup_break_even = (

                        break_even*T_baseline

                        /

                        (
                            T_setup +
                            break_even*T_solve
                        )

                    )

                    ax.scatter(
                        break_even,
                        speedup_break_even,
                        marker="o",
                        s=55,
                        facecolors="white",
                        edgecolors=S_colors[int(S)],
                        linewidths=1.8,
                        zorder=5
                    )

                # --------------------------------------------
                # Calculate representative speedups
                # --------------------------------------------

                m_report = np.array([
                    1,
                    10,
                    100,
                    1000
                ])

                speedup_report = (

                    m_report*T_baseline

                    /

                    (
                        T_setup +
                        m_report*T_solve
                    )

                )

                print(
                    f"{S:>6.0f} "
                    f"{Nc:>8.0f} "
                    f"{speedup_report[0]:>12.4f} "
                    f"{speedup_report[1]:>12.4f} "
                    f"{speedup_report[2]:>14.4f} "
                    f"{speedup_report[3]:>15.4f} "
                    f"{asymptotic_speedup:>10.4f}"
                )

            # ------------------------------------------------
            # Equal-performance reference
            # ------------------------------------------------

            ax.axhline(
                1,
                color="black",
                linestyle="--",
                linewidth=2,
                label="Jacobi-PCG"
            )

            # ------------------------------------------------
            # Additional legend entries
            # ------------------------------------------------

            ax.plot(
                [],
                [],
                color="gray",
                linestyle=":",
                linewidth=1.5,
                label="Asymptotic Speedup"
            )

            ax.scatter(
                [],
                [],
                marker="o",
                s=55,
                facecolors="white",
                edgecolors="gray",
                linewidths=1.8,
                label="Break-Even Point"
            )

            # ------------------------------------------------
            # Formatting
            # ------------------------------------------------

            ax.set_title(
                rf"$N_f={N}^3,\ P={P}$"
            )

            ax.set_xlabel(
                r"Number of Repeated Solves, $m$"
            )

            ax.set_xscale("log")

            ax.set_yscale("log")

            ax.set_xlim(
                1,
                AMORTIZATION_MAX_SOLVES
            )

            ax.grid(
                True,
                which="both",
                alpha=0.3
            )

            ax.legend(fontsize=9)

        axes[0].set_ylabel(
            r"Amortized Algorithmic Speedup, "
            r"$\mathcal{S}(m)$"
        )

        fig.suptitle(
            "Coarse-Grid Preconditioner: Amortized Speedup",
            fontsize=14
        )

        plt.tight_layout()

        print("========================================================")

        # ----------------------------------------------------
        # Save and display
        # ----------------------------------------------------

        filename = (
            figureDirectory /
            "Plot_22_Amortized_Algorithmic_Speedup"
        )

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