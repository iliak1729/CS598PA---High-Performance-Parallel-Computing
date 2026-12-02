#include <math.h>
#include <stdio.h>
#include <stdlib.h>

#include "grid.h"
#include "msg.h"

// Perform one Jacobi iteration
static void jacobi_update(const double *u, double *unew, int nx, int ny) {
  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      unew[grid_idx(i, j, nx)] =
          0.25 * (u[grid_idx(i - 1, j, nx)] + u[grid_idx(i + 1, j, nx)] +
                  u[grid_idx(i, j - 1, nx)] + u[grid_idx(i, j + 1, nx)]);
    }
  }
}

int main(int argc, char *argv[]) {

  // Initialize MPI
  msg_init(&argc, &argv);

  // Parameters
  if (argc != 3 && argc != 4) {
    fprintf(stderr, "Usage: %s nx d [maxiter]\n", argv[0]);
    MPI_Abort(MPI_COMM_WORLD, EXIT_FAILURE);
  }

  int nx_global = atoi(argv[1]);
  int ny_global = nx_global;
  int d = atoi(argv[2]);

  // Iteration parameters
  int maxiter = 1000000;
  int fixed_iterations = 0;

  if (argc == 4) {
    maxiter = atoi(argv[3]);
    fixed_iterations = 1;
  }

  // Check parameters
  if (nx_global < 1 || d < 1 || maxiter < 1) {
    fprintf(stderr, "Invalid simulation parameters.\n");
    MPI_Abort(MPI_COMM_WORLD, EXIT_FAILURE);
  }

  double h = 1.0 / (double)(nx_global + 1);
  double tol = pow(10.0, -d);

  // Domain decomposition
  Msg msg;
  msg_decompose(&msg, nx_global, ny_global);

  // Local grid dimensions
  int nx = msg.nx;
  int ny = msg.ny;

  // Allocate
  double *u = grid_allocate(nx, ny);
  double *unew = grid_allocate(nx, ny);
  double *Au = grid_allocate(nx, ny);

  // Check allocation
  if (u == NULL || unew == NULL || Au == NULL) {
    fprintf(stderr, "Rank %d: Memory allocation failed.\n", msg.rank);
    MPI_Abort(msg.comm, EXIT_FAILURE);
  }

  // Determine physical boundaries
  int left = (msg.left == MPI_PROC_NULL);
  int right = (msg.right == MPI_PROC_NULL);
  int bottom = (msg.bottom == MPI_PROC_NULL);
  int top = (msg.top == MPI_PROC_NULL);

  // Initial and boundary conditions
  grid_set_bc(u, nx, ny, h, msg.i_offset, msg.j_offset, left, right, bottom,
              top);

  grid_set_bc(unew, nx, ny, h, msg.i_offset, msg.j_offset, left, right, bottom,
              top);

  // Initial halo exchange
  msg_exchange(u, &msg);

  // Theoretical eigenvalues and condition number
  double pi = acos(-1.0);
  double theta = pi / (2.0 * (nx_global + 1));

  double lambda_min = 8.0 * pow(sin(theta), 2) / (h * h);
  double lambda_max = 8.0 * pow(cos(theta), 2) / (h * h);

  double kappa = lambda_max / lambda_min;

  double k_estimate = d * kappa;

  double spectral_radius = cos(pi / (nx_global + 1));

  double k_theory =
      nx_global == 1 ? 1.0 : ceil(log(tol) / log(spectral_radius));

  // Initial residual
  grid_apply_operator(u, Au, nx, ny, h);

  double local_rnorm_sq = grid_dot(Au, Au, nx, ny);
  double rnorm0 = sqrt(msg_global_sum(local_rnorm_sq, &msg));

  double rnorm = rnorm0;
  double relres = 1.0;
  double relerr = INFINITY;

  // Reset communication timers and counters
  msg_reset_timers(&msg);

  // Synchronize before starting timer
  msg_barrier(&msg);

  // Start timer
  double start = msg_wtime();

  // Jacobi iteration loop
  int iter = 0;

  while (iter < maxiter && (fixed_iterations || relerr > tol)) {

    // Perform local Jacobi iteration
    jacobi_update(u, unew, nx, ny);

    // Swap pointers
    double *tmp = u;
    u = unew;
    unew = tmp;

    // Exchange halo values
    msg_exchange(u, &msg);

    // Compute local residual
    grid_apply_operator(u, Au, nx, ny, h);

    // Compute global residual norm
    local_rnorm_sq = grid_dot(Au, Au, nx, ny);
    rnorm = sqrt(msg_global_sum(local_rnorm_sq, &msg));

    relres = rnorm / rnorm0;

    // Compute global solution norm
    double local_unorm_sq = grid_dot(u, u, nx, ny);
    double unorm = sqrt(msg_global_sum(local_unorm_sq, &msg));

    // Compute upper bound on relative algebraic error
    double delta = rnorm / lambda_min;

    if (unorm > delta) {
      relerr = delta / (unorm - delta);
    } else {
      relerr = INFINITY;
    }

    iter++;
  }

  // Stop timer
  double end = msg_wtime();

  double elapsed_local = end - start;

  // Save local communication timings
  double halo_local = msg.time_halo;
  double sum_local = msg.time_sum;
  double max_local = msg.time_max;

  // Save communication counters
  int halo_calls = msg.halo_calls;
  int sum_calls = msg.sum_calls;
  int max_calls = msg.max_calls;

  // Compute remaining local execution time
  double other_local = elapsed_local - halo_local - sum_local - max_local;

  // Maximum wall-clock time across all ranks
  double elapsed = msg_global_max(elapsed_local, &msg);

  // Average execution times across all ranks
  double elapsed_avg = msg_global_sum(elapsed_local, &msg) / msg.size;
  double halo_avg = msg_global_sum(halo_local, &msg) / msg.size;
  double sum_avg = msg_global_sum(sum_local, &msg) / msg.size;
  double max_avg = msg_global_sum(max_local, &msg) / msg.size;
  double other_avg = msg_global_sum(other_local, &msg) / msg.size;

  // Communication cost percentages
  double halo_pct = 100.0 * halo_avg / elapsed_avg;
  double sum_pct = 100.0 * sum_avg / elapsed_avg;
  double max_pct = 100.0 * max_avg / elapsed_avg;
  double other_pct = 100.0 * other_avg / elapsed_avg;

  // Error analysis
  double local_error_sq =
      grid_error_sq(u, nx, ny, h, msg.i_offset, msg.j_offset);

  double global_error_sq = msg_global_sum(local_error_sq, &msg);

  double rms_error = sqrt(global_error_sq / ((double)nx_global * ny_global));

  // Performance analysis
  double flops_per_point = 14.0;
  double flops_per_iter = flops_per_point * nx_global * ny_global;
  double total_flops = flops_per_iter * iter;

  double gflops = total_flops / (elapsed * 1.0e9);

  // Output results on rank 0
  if (msg.rank == 0) {

    printf("==========================================\n");
    printf("         Parallel Jacobi Solver\n");
    printf("==========================================\n");
    printf("MPI ranks:                   %d\n", msg.size);
    printf("Processor decomposition:    %d x %d\n", msg.px, msg.py);
    printf("Interior grid points:       %d x %d\n", nx_global, ny_global);
    printf("Grid spacing:               %.6e\n", h);
    printf("Requested digits:           %d\n", d);
    printf("Tolerance:                  %.6e\n", tol);
    printf("Execution mode:             %s\n",
           fixed_iterations ? "Fixed iterations" : "Convergence");
    printf("Maximum iterations:         %d\n", maxiter);
    printf("------------------------------------------\n");
    printf("Minimum eigenvalue:         %.6e\n", lambda_min);
    printf("Maximum eigenvalue:         %.6e\n", lambda_max);
    printf("Condition number:           %.6e\n", kappa);
    printf("Spectral radius:            %.6e\n", spectral_radius);
    printf("------------------------------------------\n");
    printf("Estimated iterations (d*k): %.0f\n", k_estimate);
    printf("Theoretical iterations:     %.0f\n", k_theory);
    printf("Actual iterations:          %d\n", iter);
    printf("Ratio k/(d*kappa):          %.6f\n", iter / k_estimate);
    printf("------------------------------------------\n");
    printf("Initial residual:           %.6e\n", rnorm0);
    printf("Final residual:             %.6e\n", rnorm);
    printf("Relative residual:          %.6e\n", relres);
    printf("Algebraic error bound:      %.6e\n", relerr);
    printf("RMS discretization error:   %.6e\n", rms_error);
    printf("------------------------------------------\n");
    printf("Wall-clock time:            %.6f s\n", elapsed);
    printf("FLOPs per iteration:        %.6e\n", flops_per_iter);
    printf("Total FLOPs:                %.6e\n", total_flops);
    printf("Performance (GFLOPS):       %.6f\n", gflops);
    printf("------------------------------------------\n");
    printf("Communication Statistics\n");
    printf("------------------------------------------\n");
    printf("Halo exchange calls:        %d\n", halo_calls);
    printf("Allreduce SUM calls:        %d\n", sum_calls);
    printf("Allreduce MAX calls:        %d\n", max_calls);
    printf("------------------------------------------\n");
    printf("Average execution time:     %.6e s\n", elapsed_avg);
    printf("Average halo time:          %.6e s\n", halo_avg);
    printf("Average Allreduce SUM time: %.6e s\n", sum_avg);
    printf("Average Allreduce MAX time: %.6e s\n", max_avg);
    printf("Average other time:         %.6e s\n", other_avg);
    printf("------------------------------------------\n");
    printf("Halo exchange cost:         %.2f %%\n", halo_pct);
    printf("Allreduce SUM cost:         %.2f %%\n", sum_pct);
    printf("Allreduce MAX cost:         %.2f %%\n", max_pct);
    printf("Other cost:                 %.2f %%\n", other_pct);
    printf("------------------------------------------\n");
    if (fixed_iterations) {
      printf("Benchmark completed:        %s\n",
             iter == maxiter ? "Yes" : "No");
    } else {
      printf("Converged:                  %s\n", relerr <= tol ? "Yes" : "No");
    }
    printf("==========================================\n");
  }

  // Free
  free(u);
  free(unew);
  free(Au);

  // Finalize MPI
  msg_finalize(&msg);

  return 0;
}