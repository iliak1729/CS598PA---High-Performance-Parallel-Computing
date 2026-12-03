#include <stdio.h>
#include <stdlib.h>

#include "poisson_3D_coarse.h"
#include "poisson_3D_comm.h"

#include <math.h>

#define PI 3.14159265358979323846

int coarse_setup(CoarseGrid3D *coarse, const Grid3D *fine,
                 const SolverOptions *options, const int pdims[3],
                 const int pcoords[3]) {
  double t0 = comm_wtime();

  // Initialize structure
  *coarse = (CoarseGrid3D){0};

  // Coarse-grid solver parameters
  coarse->coarsening_factor = options->coarsening_factor;
  coarse->iterations = options->coarse_iterations;
  coarse->omega = options->coarse_omega;

  const int s = coarse->coarsening_factor;

  if (s < 2)
    return -1;

  // Global fine-grid dimensions
  const int fine_n[3] = {fine->global_nx, fine->global_ny, fine->global_nz};

  int coarse_n[3];

  // Validate and calculate coarse-grid dimensions
  for (int d = 0; d < 3; ++d) {
    long long intervals = (long long)fine_n[d] + 1;

    // Require aligned processor subdomains
    if (intervals % ((long long)s * pdims[d]) != 0)
      return -1;

    // Number of coarse interior unknowns
    coarse_n[d] = (int)(intervals / s - 1);

    // Require at least one unknown per processor
    if (coarse_n[d] < pdims[d])
      return -1;
  }

  // Construct distributed coarse-grid geometry
  setup_par_domains(&coarse->grid, coarse_n[0], coarse_n[1], coarse_n[2], pdims,
                    pcoords);

  // Record setup time
  coarse->timers.time_setup += comm_wtime() - t0;

  return 0;
}

int coarse_allocate(CoarseGrid3D *coarse) {
  double t0 = comm_wtime();

  const Grid3D *g = &coarse->grid;

  // Total local storage, including ghost cells
  coarse->n = (size_t)(g->nx + 2) * (size_t)(g->ny + 2) * (size_t)(g->nz + 2);

  // Allocate local coarse-grid arrays
  coarse->r = calloc(coarse->n, sizeof(double));
  coarse->e = calloc(coarse->n, sizeof(double));
  coarse->w = calloc(coarse->n, sizeof(double));

  // Check allocations
  int status = 0;

  if (!coarse->r || !coarse->e || !coarse->w) {
    status = -1;
  }

  coarse->timers.time_allocation += comm_wtime() - t0;

  return status;
}

void coarse_free(CoarseGrid3D *coarse) {
  double t0 = comm_wtime();

  free(coarse->r);
  free(coarse->e);
  free(coarse->w);

  coarse->r = NULL;
  coarse->e = NULL;
  coarse->w = NULL;

  coarse->n = 0;

  // Free axial communication buffers
  comm_exchange_free(&coarse->halo);
  comm_full_free(&coarse->full_halo);
  coarse->timers.time_cleanup += comm_wtime() - t0;
}

void coarse_ax(double *w, double *p, CoarseGrid3D *coarse) {
  double t0 = comm_wtime();

  const Grid3D *g = &coarse->grid;

  const int nx = g->nx;
  const int ny = g->ny;
  const int nz = g->nz;

  const double dxi = 1.0 / (g->dx * g->dx);
  const double dyi = 1.0 / (g->dy * g->dy);
  const double dzi = 1.0 / (g->dz * g->dz);

  const double diag = 2.0 * (dxi + dyi + dzi);

  // Refresh axial ghost nodes
  coarse_exchange_axial(p, coarse);

  // Apply seven-point finite-difference stencil
  for (int k = 1; k <= nz; ++k)
    for (int j = 1; j <= ny; ++j)
      for (int i = 1; i <= nx; ++i) {
        size_t l = ((size_t)k * (ny + 2) + j) * (nx + 2) + i;

        const size_t sy = (size_t)nx + 2;
        const size_t sz = sy * (ny + 2);

        w[l] = diag * p[l] - dxi * (p[l - 1] + p[l + 1]) -
               dyi * (p[l - sy] + p[l + sy]) - dzi * (p[l - sz] + p[l + sz]);
      }

  coarse->timers.time_matvec += comm_wtime() - t0;
  coarse->timers.matvec_calls++;
}

Interpolation3D coarse_interpolation(int i, int j, int k, const Grid3D *fine,
                                     const CoarseGrid3D *coarse) {
  Interpolation3D interp;

  const Grid3D *cg = &coarse->grid;

  const int s = coarse->coarsening_factor;

  // Convert local fine indices to global fine indices
  const int I = fine->start_x + i;
  const int J = fine->start_y + j;
  const int K = fine->start_z + k;

  // Lower surrounding global coarse indices
  const int Ic = I / s;
  const int Jc = J / s;
  const int Kc = K / s;

  // Fractional positions within the coarse intervals
  const double alpha = (double)(I % s) / s;
  const double beta = (double)(J % s) / s;
  const double gamma = (double)(K % s) / s;

  // Convert global coarse indices to local coarse indices
  interp.i = Ic - cg->start_x;
  interp.j = Jc - cg->start_y;
  interp.k = Kc - cg->start_z;

  // One-dimensional interpolation weights
  interp.wx[0] = 1.0 - alpha;
  interp.wx[1] = alpha;

  interp.wy[0] = 1.0 - beta;
  interp.wy[1] = beta;

  interp.wz[0] = 1.0 - gamma;
  interp.wz[1] = gamma;

  return interp;
}

void coarse_exchange_axial(double *u, CoarseGrid3D *coarse) {
  comm_exchange_start(u, &coarse->halo);

  comm_exchange_finish(u, &coarse->halo);
}

int coarse_test_axial(CoarseGrid3D *coarse) {
  const Grid3D *g = &coarse->grid;

  const int nx = g->nx;
  const int ny = g->ny;
  const int nz = g->nz;

  const int Nx = g->global_nx;
  const int Ny = g->global_ny;
  const int Nz = g->global_nz;

  double *u = coarse->e;

  // Initialize all entries to an invalid value
  for (size_t l = 0; l < coarse->n; ++l) {
    u[l] = -1.0;
  }

  // Assign unique global identifiers to owned nodes
  for (int k = 1; k <= nz; ++k)
    for (int j = 1; j <= ny; ++j)
      for (int i = 1; i <= nx; ++i) {
        int I = g->start_x + i;
        int J = g->start_y + j;
        int K = g->start_z + k;

        size_t l = ((size_t)k * (ny + 2) + j) * (nx + 2) + i;

        u[l] = I + (double)Nx * ((J - 1) + (double)Ny * (K - 1));
      }

  // Exchange axial ghost nodes
  coarse_exchange_axial(u, coarse);

  int errors = 0;

  // Verify owned and axial ghost nodes
  for (int k = 0; k <= nz + 1; ++k)
    for (int j = 0; j <= ny + 1; ++j)
      for (int i = 0; i <= nx + 1; ++i) {
        int ghost_directions = (i == 0 || i == nx + 1) +
                               (j == 0 || j == ny + 1) +
                               (k == 0 || k == nz + 1);

        // Diagonal ghosts are not communicated
        if (ghost_directions > 1)
          continue;

        int I = g->start_x + i;
        int J = g->start_y + j;
        int K = g->start_z + k;

        size_t l = ((size_t)k * (ny + 2) + j) * (nx + 2) + i;

        double expected;

        if (I < 1 || I > Nx || J < 1 || J > Ny || K < 1 || K > Nz) {
          expected = 0.0;
        } else {
          expected = I + (double)Nx * ((J - 1) + (double)Ny * (K - 1));
        }

        if (u[l] != expected) {
          ++errors;
        }
      }

  // Restore correction array
  for (size_t l = 0; l < coarse->n; ++l) {
    u[l] = 0.0;
  }

  return errors;
}

int coarse_test_full(CoarseGrid3D *coarse) {
  const Grid3D *g = &coarse->grid;

  const int nx = g->nx;
  const int ny = g->ny;
  const int nz = g->nz;

  const int Nx = g->global_nx;
  const int Ny = g->global_ny;
  const int Nz = g->global_nz;

  double *u = coarse->e;

  // Initialize all entries to an invalid value
  for (size_t l = 0; l < coarse->n; ++l) {
    u[l] = -1.0;
  }

  // Assign unique global identifiers to owned nodes
  for (int k = 1; k <= nz; ++k)
    for (int j = 1; j <= ny; ++j)
      for (int i = 1; i <= nx; ++i) {
        int I = g->start_x + i;
        int J = g->start_y + j;
        int K = g->start_z + k;

        size_t l = ((size_t)k * (ny + 2) + j) * (nx + 2) + i;

        u[l] = I + (double)Nx * ((J - 1) + (double)Ny * (K - 1));
      }

  // Exchange axial ghost nodes
  comm_exchange_full(u, &coarse->full_halo);

  int errors = 0;

  // Verify owned and axial ghost nodes
  for (int k = 0; k <= nz + 1; ++k)
    for (int j = 0; j <= ny + 1; ++j)
      for (int i = 0; i <= nx + 1; ++i) {
        int I = g->start_x + i;
        int J = g->start_y + j;
        int K = g->start_z + k;

        size_t l = ((size_t)k * (ny + 2) + j) * (nx + 2) + i;

        double expected;

        if (I < 1 || I > Nx || J < 1 || J > Ny || K < 1 || K > Nz) {
          expected = 0.0;
        } else {
          expected = I + (double)Nx * ((J - 1) + (double)Ny * (K - 1));
        }

        if (u[l] != expected) {
          ++errors;
        }
      }

  // Restore correction array
  for (size_t l = 0; l < coarse->n; ++l) {
    u[l] = 0.0;
  }

  return errors;
}

int coarse_test_additive(CoarseGrid3D *coarse) {
  const Grid3D *g = &coarse->grid;

  const int nx = g->nx;
  const int ny = g->ny;
  const int nz = g->nz;

  double *u = coarse->r;

  // Initialize every node, including ghosts
  for (size_t l = 0; l < coarse->n; ++l) {
    u[l] = 1.0;
  }

  // Perform additive reverse communication
  comm_exchange_additive(u, &coarse->full_halo);

  int errors = 0;

  // Verify all owned and ghost nodes
  for (int k = 0; k <= nz + 1; ++k)
    for (int j = 0; j <= ny + 1; ++j)
      for (int i = 0; i <= nx + 1; ++i) {
        size_t l = ((size_t)k * (ny + 2) + j) * (nx + 2) + i;

        double expected = 0.0;

        // Check whether this is an owned node
        if (i >= 1 && i <= nx && j >= 1 && j <= ny && k >= 1 && k <= nz) {
          // Number of contributing ranks
          // in each coordinate direction

          int cx = 1 + (i == 1 && g->start_x > 0) +
                   (i == nx && g->start_x + nx < g->global_nx);

          int cy = 1 + (j == 1 && g->start_y > 0) +
                   (j == ny && g->start_y + ny < g->global_ny);

          int cz = 1 + (k == 1 && g->start_z > 0) +
                   (k == nz && g->start_z + nz < g->global_nz);

          expected = (double)cx * cy * cz;
        }

        if (u[l] != expected) {
          ++errors;
        }
      }

  // Restore coarse residual array
  for (size_t l = 0; l < coarse->n; ++l) {
    u[l] = 0.0;
  }

  return errors;
}

int coarse_test_interpolation(const Grid3D *fine, const CoarseGrid3D *coarse) {
  const Grid3D *cg = &coarse->grid;

  int errors = 0;

  for (int k = 1; k <= fine->nz; ++k)
    for (int j = 1; j <= fine->ny; ++j)
      for (int i = 1; i <= fine->nx; ++i) {
        Interpolation3D interp = coarse_interpolation(i, j, k, fine, coarse);

        double weight_sum = 0.0;

        for (int c = 0; c < 2; ++c)
          for (int b = 0; b < 2; ++b)
            for (int a = 0; a < 2; ++a) {
              double weight = interp.wx[a] * interp.wy[b] * interp.wz[c];

              weight_sum += weight;

              if (!isfinite(weight) || weight < 0.0 || weight > 1.0)
                ++errors;

              // Zero-weight nodes are never accessed
              if (weight == 0.0)
                continue;

              int ic = interp.i + a;
              int jc = interp.j + b;
              int kc = interp.k + c;

              // Check allocated coarse storage
              if (ic < 0 || ic > cg->nx + 1 || jc < 0 || jc > cg->ny + 1 ||
                  kc < 0 || kc > cg->nz + 1) {
                ++errors;
              }
            }

        if (!isfinite(weight_sum) || fabs(weight_sum - 1.0) > 1.0e-12) {
          ++errors;
        }
      }

  return errors;
}

int coarse_run_tests(const Grid3D *fine, CoarseGrid3D *coarse, int rank) {
  int failed = 0;

  // ========================================================
  // Test 1: Axial communication
  // ========================================================

  int axial_errors = coarse_test_axial(coarse);

  double global_axial_errors = comm_sum((double)axial_errors);

  // ========================================================
  // Test 2: Full communication
  // ========================================================

  int full_errors = coarse_test_full(coarse);

  double global_full_errors = comm_sum((double)full_errors);

  // ========================================================
  // Test 3: Additive communication
  // ========================================================

  int additive_errors = coarse_test_additive(coarse);

  double global_additive_errors = comm_sum((double)additive_errors);

  // Test 4: Coarse-grid matrix-vector multiplication
  int matvec_errors = coarse_test_matvec(coarse);

  double global_matvec_errors = comm_sum((double)matvec_errors);

  // Test 5: Trilinear interpolation weights
  int interpolation_errors = coarse_test_interpolation(fine, coarse);

  double global_interpolation_errors = comm_sum((double)interpolation_errors);
  // ========================================================
  // Print test results
  // ========================================================

  if (rank == 0) {
    printf("\n");
    printf("====================================================\n");
    printf("Coarse Grid Verification Tests\n");
    printf("====================================================\n");

    printf("%-25s %12s %10s\n", "Test", "Errors", "Result");

    printf("----------------------------------------------------\n");

    printf("%-25s %12.0f %10s\n", "Axial communication", global_axial_errors,
           global_axial_errors == 0.0 ? "PASS" : "FAIL");

    printf("%-25s %12.0f %10s\n", "Full communication", global_full_errors,
           global_full_errors == 0.0 ? "PASS" : "FAIL");

    printf("%-25s %12.0f %10s\n", "Additive communication",
           global_additive_errors,
           global_additive_errors == 0.0 ? "PASS" : "FAIL");

    printf("%-25s %12.0f %10s\n", "Coarse matrix-vector", global_matvec_errors,
           global_matvec_errors == 0.0 ? "PASS" : "FAIL");

    printf("%-25s %12.0f %10s\n", "Interpolation weights",
           global_interpolation_errors,
           global_interpolation_errors == 0.0 ? "PASS" : "FAIL");
    printf("====================================================\n");
  }

  // Determine whether any test failed
  failed = global_axial_errors > 0.0 || global_full_errors > 0.0 ||
           global_additive_errors > 0.0 || global_matvec_errors > 0.0 ||
           global_interpolation_errors > 0.0;

  // Remove verification timings
  comm_exchange_reset_timers(&coarse->halo);
  comm_full_reset_timers(&coarse->full_halo);

  return failed ? -1 : 0;
}

int coarse_test_matvec(CoarseGrid3D *coarse) {
  const Grid3D *g = &coarse->grid;

  const int nx = g->nx;
  const int ny = g->ny;
  const int nz = g->nz;

  double *e = coarse->e;
  double *w = coarse->w;

  // Initialize coarse-grid eigenfunction
  for (int k = 1; k <= nz; ++k)
    for (int j = 1; j <= ny; ++j)
      for (int i = 1; i <= nx; ++i) {
        double x = (g->start_x + i) * g->dx;
        double y = (g->start_y + j) * g->dy;
        double z = (g->start_z + k) * g->dz;

        size_t l = ((size_t)k * (ny + 2) + j) * (nx + 2) + i;

        e[l] = sin(PI * x) * sin(PI * y) * sin(PI * z);
      }

  // Discrete eigenvalue
  double sx = sin(0.5 * PI * g->dx);
  double sy = sin(0.5 * PI * g->dy);
  double sz = sin(0.5 * PI * g->dz);

  double lambda = 4.0 * sx * sx / (g->dx * g->dx) +
                  4.0 * sy * sy / (g->dy * g->dy) +
                  4.0 * sz * sz / (g->dz * g->dz);

  // Compute w = A_c e
  coarse_ax(w, e, coarse);

  int errors = 0;

  // Verify numerical operator
  for (int k = 1; k <= nz; ++k)
    for (int j = 1; j <= ny; ++j)
      for (int i = 1; i <= nx; ++i) {
        size_t l = ((size_t)k * (ny + 2) + j) * (nx + 2) + i;

        double expected = lambda * e[l];

        double error = fabs(w[l] - expected);

        if (!isfinite(error) || error > 1.0e-10 * fmax(1.0, fabs(expected))) {
          errors++;
        }
      }

  // Restore coarse-grid arrays
  for (size_t l = 0; l < coarse->n; ++l) {
    e[l] = 0.0;
    w[l] = 0.0;
  }

  return errors;
}
