#include <math.h>
#include <stdio.h>
#include <stdlib.h>

#include "grid.h"
#include "msg.h"

// Apply Jacobi preconditioner
static void jacobi_precondition(const double *r, double *z, int nx, int ny,
                                double h) {

  double dinv = 0.25 * h * h;

  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      int k = grid_idx(i, j, nx);

      z[k] = dinv * r[k];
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
  double *ub = grid_allocate(nx, ny);
  double *b = grid_allocate(nx, ny);
  double *r = grid_allocate(nx, ny);
  double *z = grid_allocate(nx, ny);
  double *p = grid_allocate(nx, ny);
  double *Ap = grid_allocate(nx, ny);

  // Check allocation
  if (u == NULL || ub == NULL || b == NULL || r == NULL || z == NULL ||
      p == NULL || Ap == NULL) {
    fprintf(stderr, "Rank %d: Memory allocation failed.\n", msg.rank);
    MPI_Abort(msg.comm, EXIT_FAILURE);
  }

  // Determine physical boundaries
  int left = msg.left == MPI_PROC_NULL;
  int right = msg.right == MPI_PROC_NULL;
  int bottom = msg.bottom == MPI_PROC_NULL;
  int top = msg.top == MPI_PROC_NULL;

  // Construct inhomogeneous boundary contribution
  grid_set_bc(ub, nx, ny, h, msg.i_offset, msg.j_offset, left, right, bottom,
              top);

  // Construct right-hand side: b = -Agrid(ub)
  grid_apply_operator(ub, b, nx, ny, h);

  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      int k = grid_idx(i, j, nx);

      b[k] = -b[k];
    }
  }

  // Theoretical eigenvalues and condition number
  double pi = acos(-1.0);
  double theta = pi / (2.0 * (nx_global + 1));

  double lambda_min = 8.0 * pow(sin(theta), 2) / (h * h);
  double lambda_max = 8.0 * pow(cos(theta), 2) / (h * h);

  double kappa = lambda_max / lambda_min;
  double sqrt_kappa = sqrt(kappa);

  double k_estimate = d * sqrt_kappa;

  // CG convergence factor
  double convergence_factor = (sqrt_kappa - 1.0) / (sqrt_kappa + 1.0);

  // Theoretical iteration bound in the energy norm
  double k_theory =
      nx_global == 1 ? 1.0 : ceil(log(tol / 2.0) / log(convergence_factor));

  // Initialize residual: r = b - Au
  // Since u = 0 initially, r = b
  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      int k = grid_idx(i, j, nx);

      r[k] = b[k];
    }
  }

  // Apply Jacobi preconditioner: z = M^(-1)r
  jacobi_precondition(r, z, nx, ny, h);

  // Initialize search direction: p = z
  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      int k = grid_idx(i, j, nx);

      p[k] = z[k];
    }
  }

  // Initial inner product: rho = (r,z)
  double rho = msg_global_sum(grid_dot(r, z, nx, ny), &msg);

  // Initial residual norm
  double rnorm0 = sqrt(msg_global_sum(grid_dot(r, r, nx, ny), &msg));

  double rnorm = rnorm0;
  double relres = 1.0;
  double relerr = INFINITY;

  // Performance counters
  int iter = 0;
  int direction_updates = 0;
  int residual_checks = 0;

  // Reset communication timers and counters
  msg_reset_timers(&msg);

  // Synchronize before starting timer
  msg_barrier(&msg);

  // Start timer
  double start = msg_wtime();

  // JPCG iteration loop
  while (iter < maxiter && (fixed_iterations || relerr > tol)) {

    // Exchange search direction halos
    msg_exchange(p, &msg);

    // Compute matrix-vector product: Ap = A*p
    grid_apply_operator(p, Ap, nx, ny, h);

    // Compute (p,Ap)
    double pAp = msg_global_sum(grid_dot(p, Ap, nx, ny), &msg);

    // Check for numerical breakdown
    if (pAp <= 0.0 || rho <= 0.0 || !isfinite(pAp) || !isfinite(rho)) {
      if (msg.rank == 0) {
        fprintf(stderr, "JPCG numerical breakdown.\n");
      }

      break;
    }

    // Compute alpha
    double alpha = rho / pAp;

    // Update solution and residual
    for (int j = 1; j <= ny; ++j) {
      for (int i = 1; i <= nx; ++i) {
        int k = grid_idx(i, j, nx);

        u[k] += alpha * p[k];
        r[k] -= alpha * Ap[k];
      }
    }

    // Compute global residual norm
    rnorm = sqrt(msg_global_sum(grid_dot(r, r, nx, ny), &msg));

    relres = rnorm / rnorm0;

    // Compute global solution norm
    double unorm = sqrt(msg_global_sum(grid_dot(u, u, nx, ny), &msg));

    // Compute upper bound on relative algebraic error
    double delta = rnorm / lambda_min;

    if (unorm > delta) {
      relerr = delta / (unorm - delta);
    } else {
      relerr = INFINITY;
    }

    iter++;

    // Verify convergence using the true residual
    if (!fixed_iterations && relerr <= tol) {

      // Compute Au
      msg_exchange(u, &msg);
      grid_apply_operator(u, Ap, nx, ny, h);

      // Recompute true residual: r = b - Au
      for (int j = 1; j <= ny; ++j) {
        for (int i = 1; i <= nx; ++i) {
          int k = grid_idx(i, j, nx);

          r[k] = b[k] - Ap[k];
        }
      }

      rnorm = sqrt(msg_global_sum(grid_dot(r, r, nx, ny), &msg));

      relres = rnorm / rnorm0;
      delta = rnorm / lambda_min;

      if (unorm > delta) {
        relerr = delta / (unorm - delta);
      } else {
        relerr = INFINITY;
      }

      residual_checks++;

      // Terminate if true residual confirms convergence
      if (relerr <= tol) {
        break;
      }

      // Otherwise restart JPCG using the true residual
      jacobi_precondition(r, z, nx, ny, h);

      for (int j = 1; j <= ny; ++j) {
        for (int i = 1; i <= nx; ++i) {
          int k = grid_idx(i, j, nx);

          p[k] = z[k];
        }
      }

      rho = msg_global_sum(grid_dot(r, z, nx, ny), &msg);

      continue;
    }

    // Apply Jacobi preconditioner: z = M^(-1)r
    jacobi_precondition(r, z, nx, ny, h);

    // Compute new inner product
    double rho_new = msg_global_sum(grid_dot(r, z, nx, ny), &msg);

    // Compute beta
    double beta = rho_new / rho;

    // Update search direction
    for (int j = 1; j <= ny; ++j) {
      for (int i = 1; i <= nx; ++i) {
        int k = grid_idx(i, j, nx);

        p[k] = z[k] + beta * p[k];
      }
    }

    // Update rho
    rho = rho_new;

    direction_updates++;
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

  // Recover full solution: u = u0 + ub
  for (int j = 0; j <= ny + 1; ++j) {
    for (int i = 0; i <= nx + 1; ++i) {
      int k = grid_idx(i, j, nx);

      u[k] += ub[k];
    }
  }

  // Exchange final solution halos
  msg_exchange(u, &msg);

  // Error analysis
  double local_error_sq =
      grid_error_sq(u, nx, ny, h, msg.i_offset, msg.j_offset);

  double global_error_sq = msg_global_sum(local_error_sq, &msg);

  double rms_error = sqrt(global_error_sq / ((double)nx_global * ny_global));

  // Performance analysis
  double n_global = (double)nx_global * ny_global;

  double flops_per_point = 21.0;
  double flops_per_iter = flops_per_point * n_global;

  // Core iteration, search direction updates,
  // and true residual verification
  double total_flops = n_global * (16.0 * iter + 5.0 * direction_updates +
                                   9.0 * residual_checks);

  // Account for preconditioner restarts after failed verification
  int restarts = iter - direction_updates;

  if (relerr <= tol) {
    restarts--;
  }

  if (restarts > 0) {
    total_flops += 3.0 * n_global * restarts;
  }

  double gflops = elapsed > 0.0 ? total_flops / (elapsed * 1.0e9) : 0.0;

  // Output results on rank 0
  if (msg.rank == 0) {

    printf("==========================================\n");
    printf("         Parallel JPCG Solver\n");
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
    printf("Sqrt condition number:      %.6e\n", sqrt_kappa);
    printf("CG convergence factor:      %.6e\n", convergence_factor);
    printf("------------------------------------------\n");
    printf("Estimated iterations:       %.0f\n", k_estimate);
    printf("Energy norm iteration bound:%.0f\n", k_theory);
    printf("Actual iterations:          %d\n", iter);
    printf("Ratio k/(d*sqrt(kappa)):     %.6f\n", iter / k_estimate);
    printf("------------------------------------------\n");
    printf("Initial residual:           %.6e\n", rnorm0);
    printf("Final residual:             %.6e\n", rnorm);
    printf("Relative residual:          %.6e\n", relres);
    if (fixed_iterations) {
      printf("Estimated algebraic bound:  %.6e\n", relerr);
    } else {
      printf("Algebraic error bound:      %.6e\n", relerr);
    }
    printf("RMS discretization error:   %.6e\n", rms_error);
    printf("True residual checks:       %d\n", residual_checks);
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
  free(ub);
  free(b);
  free(r);
  free(z);
  free(p);
  free(Ap);

  // Finalize MPI
  msg_finalize(&msg);

  // Return execution status
  if (fixed_iterations) {
    return iter == maxiter ? EXIT_SUCCESS : EXIT_FAILURE;
  }

  return relerr <= tol ? EXIT_SUCCESS : EXIT_FAILURE;
}