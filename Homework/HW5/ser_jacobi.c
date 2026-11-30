#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <time.h>

#include "grid.h"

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
  // Parameters
  if (argc != 3) {
    fprintf(stderr, "Usage: %s nx d\n", argv[0]);
    return 1;
  }

  int nx = atoi(argv[1]);
  int ny = nx;
  int d = atoi(argv[2]);
  int maxiter = 1000000;

  if (nx < 1 || d < 1) {
    fprintf(stderr, "Invalid simulation parameters.\n");
    return 1;
  }

  double h = 1.0 / (double)(nx + 1);
  double tol = pow(10.0, -d);

  // Allocate
  double *u = grid_allocate(nx, ny);
  double *unew = grid_allocate(nx, ny);
  double *Au = grid_allocate(nx, ny);

  // Check allocation
  if (u == NULL || unew == NULL || Au == NULL) {
    fprintf(stderr, "Memory allocation failed.\n");
    free(u);
    free(unew);
    free(Au);
    return 1;
  }

  // Initial and boundary conditions
  grid_set_bc(u, nx, ny, h, 0, 0, 1, 1, 1, 1);
  grid_set_bc(unew, nx, ny, h, 0, 0, 1, 1, 1, 1);

  // Theoretical eigenvalues and condition number
  double pi = acos(-1.0);
  double theta = pi / (2.0 * (nx + 1));

  double lambda_min = 8.0 * pow(sin(theta), 2) / (h * h);
  double lambda_max = 8.0 * pow(cos(theta), 2) / (h * h);

  double kappa = lambda_max / lambda_min;

  double k_estimate = d * kappa;

  double spectral_radius = cos(pi / (nx + 1));

  double k_theory = ceil(log(tol) / log(spectral_radius));

  // Initial residual
  grid_apply_operator(u, Au, nx, ny, h);

  double rnorm0 = sqrt(grid_dot(Au, Au, nx, ny));
  double rnorm = rnorm0;
  double relres = 1.0;
  double relerr = INFINITY;

  // Start timer
  clock_t start = clock();

  // Jacobi iteration loop
  int iter = 0;

  while (iter < maxiter && relerr > tol) {

    // Perform Jacobi iteration
    jacobi_update(u, unew, nx, ny);

    // Swap pointers
    double *tmp = u;
    u = unew;
    unew = tmp;

    // Compute residual
    grid_apply_operator(u, Au, nx, ny, h);

    rnorm = sqrt(grid_dot(Au, Au, nx, ny));
    relres = rnorm / rnorm0;

    // Compute upper bound on relative algebraic error
    double unorm = sqrt(grid_dot(u, u, nx, ny));
    double delta = rnorm / lambda_min;

    if (unorm > delta) {
      relerr = delta / (unorm - delta);
    } else {
      relerr = INFINITY;
    }

    iter++;
  }

  // Stop timer
  clock_t end = clock();
  double elapsed = (double)(end - start) / CLOCKS_PER_SEC;

  // Error analysis
  double rms_error = grid_rms_error(u, nx, ny, h);

  // Performance analysis
  double flops_per_point = 14.0;
  double flops_per_iter = flops_per_point * nx * ny;
  double total_flops = flops_per_iter * iter;

  double gflops = total_flops / (elapsed * 1.0e9);
  // Output results
  printf("==========================================\n");
  printf("         Serial Jacobi Solver\n");
  printf("==========================================\n");
  printf("Interior grid points:       %d x %d\n", nx, ny);
  printf("Grid spacing:               %.6e\n", h);
  printf("Requested digits:           %d\n", d);
  printf("Tolerance:                  %.6e\n", tol);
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
  printf("CPU time:                   %.6f s\n", elapsed);
  printf("FLOPs per iteration:        %.6e\n", flops_per_iter);
  printf("Total FLOPs:                %.6e\n", total_flops);
  printf("Performance (GFLOPS):       %.6f\n", gflops);
  printf("Converged:                  %s\n", relerr <= tol ? "Yes" : "No");
  printf("==========================================\n");

  // Free
  free(u);
  free(unew);
  free(Au);

  return 0;
}