#include "poisson_3D_par.h"
#include "poisson_3D_coarse.h"
#include "poisson_3D_comm.h"
#include <math.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

#define PI 3.14159265358979323846

#ifndef RUN_COARSE_TESTS
#define RUN_COARSE_TESTS 1
#endif

#define IDX(i, j, k) (((size_t)(k) * (g->ny + 2) + (j)) * (g->nx + 2) + (i))

static SolverTimers solver_timers = {0};

void solver_reset_timers(void) { solver_timers = (SolverTimers){0}; }

SolverTimers solver_get_timers(void) { return solver_timers; }

void setup_par_domains(Grid3D *g, int global_nx, int global_ny, int global_nz,
                       const int pdims[3], const int pcoords[3]) {
  int global_n[3] = {global_nx, global_ny, global_nz};

  int local_n[3];
  int start[3];

  for (int d = 0; d < 3; ++d) // Loop Over Dimensions
  {
    // Initial Guess and Remainder
    int base = global_n[d] / pdims[d];
    int remainder = global_n[d] % pdims[d];

    // Distribute Remaining cells among first few ranks
    local_n[d] = base + (pcoords[d] < remainder ? 1 : 0);

    // Starting Global Index
    start[d] =
        pcoords[d] * base + (pcoords[d] < remainder ? pcoords[d] : remainder);
  }

  // Local Interior
  g->nx = local_n[0];
  g->ny = local_n[1];
  g->nz = local_n[2];

  // Global interior dimensions
  g->global_nx = global_nx;
  g->global_ny = global_ny;
  g->global_nz = global_nz;

  // Global starting indices
  g->start_x = start[0];
  g->start_y = start[1];
  g->start_z = start[2];

  // Physical grid spacing
  g->dx = 1.0 / (global_nx + 1);
  g->dy = 1.0 / (global_ny + 1);
  g->dz = 1.0 / (global_nz + 1);
}
// This dot product only uses interior unknowns instead of all values
double grid_dot_product(const double *x, const double *y, const Grid3D *g) {
  double t0 = comm_wtime();

  double local_sum = 0.0;

  for (int k = 1; k <= g->nz; ++k)
    for (int j = 1; j <= g->ny; ++j)
      for (int i = 1; i <= g->nx; ++i) {
        size_t l = IDX(i, j, k);

        local_sum += x[l] * y[l];
      }

  double global_sum = comm_sum(local_sum);

  solver_timers.time_dot_product += comm_wtime() - t0;
  solver_timers.dot_product_calls++;

  return global_sum;
}

// Enacts A on p to get w
void ax(double *w, double *p, const Grid3D *g) {
  double t0 = comm_wtime();
  const double dxi = 1.0 / (g->dx * g->dx);
  const double dyi = 1.0 / (g->dy * g->dy);
  const double dzi = 1.0 / (g->dz * g->dz);

  const double diag = 2.0 * (dxi + dyi + dzi);

  /* Refresh neighboring values before stencil evaluation. */
  update_boundary(p, g->nx, g->ny, g->nz);

  for (int k = 1; k <= g->nz; ++k) {
    for (int j = 1; j <= g->ny; ++j) {
      for (int i = 1; i <= g->nx; ++i) {
        size_t l = IDX(i, j, k);

        w[l] = diag * p[l] - dxi * (p[IDX(i - 1, j, k)] + p[IDX(i + 1, j, k)]) -
               dyi * (p[IDX(i, j - 1, k)] + p[IDX(i, j + 1, k)]) -
               dzi * (p[IDX(i, j, k - 1)] + p[IDX(i, j, k + 1)]);
      }
    }
  }

  solver_timers.time_matvec += comm_wtime() - t0;
  solver_timers.matvec_calls++;
}

static inline double ax_point(const double *p, const Grid3D *g, int i, int j,
                              int k, double diag, double dxi, double dyi,
                              double dzi) {
  return diag * p[IDX(i, j, k)] -
         dxi * (p[IDX(i - 1, j, k)] + p[IDX(i + 1, j, k)]) -
         dyi * (p[IDX(i, j - 1, k)] + p[IDX(i, j + 1, k)]) -
         dzi * (p[IDX(i, j, k - 1)] + p[IDX(i, j, k + 1)]);
}
void ax_interior(double *w, const double *p, const Grid3D *g) {
  double t0 = comm_wtime();
  const double dxi = 1.0 / (g->dx * g->dx);
  const double dyi = 1.0 / (g->dy * g->dy);
  const double dzi = 1.0 / (g->dz * g->dz);

  const double diag = 2.0 * (dxi + dyi + dzi);

  for (int k = 2; k < g->nz; ++k)
    for (int j = 2; j < g->ny; ++j)
      for (int i = 2; i < g->nx; ++i) {
        size_t l = IDX(i, j, k);
        w[l] = ax_point(p, g, i, j, k, diag, dxi, dyi, dzi);
      }
  solver_timers.time_interior += comm_wtime() - t0;
}

void ax_boundary(double *w, const double *p, const Grid3D *g) {
  double t0 = comm_wtime();
  const int nx = g->nx;
  const int ny = g->ny;
  const int nz = g->nz;

  const double dxi = 1.0 / (g->dx * g->dx);
  const double dyi = 1.0 / (g->dy * g->dy);
  const double dzi = 1.0 / (g->dz * g->dz);

  const double diag = 2.0 * (dxi + dyi + dzi);

  // X faces
  for (int k = 1; k <= nz; ++k)
    for (int j = 1; j <= ny; ++j) {
      w[IDX(1, j, k)] = ax_point(p, g, 1, j, k, diag, dxi, dyi, dzi);

      if (nx > 1)
        w[IDX(nx, j, k)] = ax_point(p, g, nx, j, k, diag, dxi, dyi, dzi);
    }

  // Y faces (excluding X faces)
  for (int k = 1; k <= nz; ++k)
    for (int i = 2; i < nx; ++i) {
      w[IDX(i, 1, k)] = ax_point(p, g, i, 1, k, diag, dxi, dyi, dzi);

      if (ny > 1)
        w[IDX(i, ny, k)] = ax_point(p, g, i, ny, k, diag, dxi, dyi, dzi);
    }

  // Z faces (excluding X and Y faces)
  for (int j = 2; j < ny; ++j)
    for (int i = 2; i < nx; ++i) {
      w[IDX(i, j, 1)] = ax_point(p, g, i, j, 1, diag, dxi, dyi, dzi);

      if (nz > 1)
        w[IDX(i, j, nz)] = ax_point(p, g, i, j, nz, diag, dxi, dyi, dzi);
    }
  solver_timers.time_boundary += comm_wtime() - t0;
}

void ax_overlapping(double *w, double *p, const Grid3D *g,
                    HaloExchange3D *halo) {
  double t0 = comm_wtime();

  comm_exchange_start(p, halo);

  ax_interior(w, p, g);

  comm_exchange_finish(p, halo);

  ax_boundary(w, p, g);

  solver_timers.time_matvec += comm_wtime() - t0;
  solver_timers.matvec_calls++;
}

// x = y+a*x
void add2s1(double *x, const double *y, double a, const Grid3D *g) {
  double t0 = comm_wtime();
  for (int k = 1; k <= g->nz; ++k)
    for (int j = 1; j <= g->ny; ++j)
      for (int i = 1; i <= g->nx; ++i) {
        size_t l = IDX(i, j, k);
        x[l] = y[l] + a * x[l];
      }
  solver_timers.time_vector_update += comm_wtime() - t0;
  solver_timers.vector_update_calls++;
}
// x = x + a*y
void add2s2(double *x, const double *y, double a, const Grid3D *g) {
  double t0 = comm_wtime();
  for (int k = 1; k <= g->nz; ++k)
    for (int j = 1; j <= g->ny; ++j)
      for (int i = 1; i <= g->nx; ++i) {
        size_t l = IDX(i, j, k);
        x[l] += a * y[l];
      }
  solver_timers.time_vector_update += comm_wtime() - t0;
  solver_timers.vector_update_calls++;
}

// Diagonal Preconditioning
void apply_preconditioner(double *z, const double *r, const Grid3D *g) {
  double t0 = comm_wtime();
  double dxi = 1.0 / (g->dx * g->dx);
  double dyi = 1.0 / (g->dy * g->dy);
  double dzi = 1.0 / (g->dz * g->dz);

  double dinv = 1.0 / (2.0 * (dxi + dyi + dzi));

  for (int k = 1; k <= g->nz; ++k)
    for (int j = 1; j <= g->ny; ++j)
      for (int i = 1; i <= g->nx; ++i) {
        size_t l = IDX(i, j, k);
        z[l] = dinv * r[l];
      }
  solver_timers.time_preconditioner += comm_wtime() - t0;
  solver_timers.preconditioner_calls++;
}

int jpcg_solve(double *x, const double *b, const Grid3D *g,
               const SolverOptions *options, HaloExchange3D *halo, int maxit,
               double *tol, int rank) {
  double t_init = comm_wtime();
  size_t n = (g->nx + 2) * (g->ny + 2) * (g->nz + 2);

  double *r = calloc(n, sizeof(double));
  double *p = calloc(n, sizeof(double));
  double *w = calloc(n, sizeof(double));
  double *z = calloc(n, sizeof(double));
  double allocation_failed = comm_max((!r || !p || !w || !z) ? 1.0 : 0.0);

  if (allocation_failed > 0.0) {
    fprintf(stderr, "Rank %d: allocation failed\n", rank);
    double t_cleanup = comm_wtime();

    free(r);
    free(p);
    free(w);
    free(z);

    solver_timers.time_cleanup += comm_wtime() - t_cleanup;
    return -1;
  }

  // Initial residual: r = b - A*x
  if (options->overlap)
    ax_overlapping(w, x, g, halo);
  else
    ax(w, x, g);

  for (int k = 1; k <= g->nz; ++k)
    for (int j = 1; j <= g->ny; ++j)
      for (int i = 1; i <= g->nx; ++i) {
        size_t l = IDX(i, j, k);
        r[l] = b[l] - w[l];
      }

  double r0 = sqrt(grid_dot_product(r, r, g));
  double rel = 0.0;
  int iterations = 0;
  solver_timers.time_initialization += comm_wtime() - t_init;
  if (r0 == 0.0) {
    *tol = 0.0;
    double t_cleanup = comm_wtime();

    free(r);
    free(p);
    free(w);
    free(z);

    solver_timers.time_cleanup += comm_wtime() - t_cleanup;
    return iterations;
  }

  double rho_old = 0.0;

  for (int iter = 1; iter <= maxit; ++iter) {
    /* z = M^{-1} r */
    apply_preconditioner(z, r, g);

    double rho = grid_dot_product(r, z, g);

    if (rho <= 0.0 || !isfinite(rho)) {
      iterations = -1;
      break;
    }

    if (iter == 1) {
      /* p = z */
      add2s1(p, z, 0.0, g);
    } else {
      double beta = rho / rho_old;

      /* p = z + beta*p */
      add2s1(p, z, beta, g);
    }

    /* w = A*p, including halo exchange */
    if (options->overlap)
      ax_overlapping(w, p, g, halo);
    else
      ax(w, p, g);

    double gamma = grid_dot_product(p, w, g);

    if (gamma <= 0.0 || !isfinite(gamma)) {
      iterations = -1;
      break;
    }

    double alpha = rho / gamma;

    /* x = x + alpha*p */
    add2s2(x, p, alpha, g);

    /* r = r - alpha*w */
    add2s2(r, w, -alpha, g);

    rel = sqrt(grid_dot_product(r, r, g)) / r0;

    iterations = iter;

    if (rank == 0 && (iter == 1 || iter % 50 == 0)) {
      printf("Iteration %5d  Relative residual: %.9e\n", iter, rel);
    }

    if (rel <= *tol)
      break;

    rho_old = rho;
  }

  *tol = rel;

  // Cleanup
  double t_cleanup = comm_wtime();

  free(r);
  free(p);
  free(w);
  free(z);

  solver_timers.time_cleanup += comm_wtime() - t_cleanup;

  return iterations;
}

/* ---------------------------------------------------------
 * Manufactured solution:
 *     u = sin(pi*x) sin(pi*y) sin(pi*z)
 *     f = 3*pi^2*u
 * --------------------------------------------------------- */
double exact_solution(double x, double y, double z) {
  return sin(PI * x) * sin(PI * y) * sin(PI * z);
}

void setup_rhs(double *b, const Grid3D *g) {
  for (int k = 1; k <= g->nz; ++k)
    for (int j = 1; j <= g->ny; ++j)
      for (int i = 1; i <= g->nx; ++i) {
        // double x = (g->start_x + i) * g->dx;
        // double y = (g->start_y + j) * g->dy;
        // double z = (g->start_z + k) * g->dz;

        b[IDX(i, j, k)] = 1.0;
        // 3.0 * PI * PI * exact_solution(x, y, z);
      }
}

double compute_error(const double *u, const Grid3D *g) {
  double local_error = 0.0;

  for (int k = 1; k <= g->nz; ++k)
    for (int j = 1; j <= g->ny; ++j)
      for (int i = 1; i <= g->nx; ++i) {
        double x = (g->start_x + i) * g->dx;
        double y = (g->start_y + j) * g->dy;
        double z = (g->start_z + k) * g->dz;

        double diff = u[IDX(i, j, k)] - exact_solution(x, y, z);

        local_error += diff * diff;
      }

  double global_error = comm_sum(local_error);

  double n_global = (double)g->global_nx * g->global_ny * g->global_nz;

  return sqrt(global_error / n_global);
}

int main(int argc, char **argv) {
  int rank, size;
  int pdims[3], pcoords[3];

  // Default global grid dimensions
  int global_nx = 63;
  int global_ny = 63;
  int global_nz = 63;

  // Default processor decomposition
  int px = 1;
  int py = 1;
  int pz = 1;

  SolverOptions options = {.overlap = 0,
                           .coarse_correction = 0,
                           .coarsening_factor = 4,
                           .coarse_iterations = 20,
                           .coarse_omega = 0.5};
  if (argc == 7 || argc == 9 || argc == 12) {
    global_nx = atoi(argv[1]);
    global_ny = atoi(argv[2]);
    global_nz = atoi(argv[3]);

    px = atoi(argv[4]);
    py = atoi(argv[5]);
    pz = atoi(argv[6]);

    if (argc >= 9) {
      options.overlap = atoi(argv[7]);
      options.coarse_correction = atoi(argv[8]);
    }

    if (argc == 12) {
      options.coarsening_factor = atoi(argv[9]);
      options.coarse_iterations = atoi(argv[10]);
      options.coarse_omega = atof(argv[11]);
    }
  } else if (argc != 1) {
    fprintf(stderr,
            "Usage: %s [Nx Ny Nz Px Py Pz "
            "[overlap coarse "
            "[coarsening_factor coarse_iterations coarse_omega]]]\n",
            argv[0]);

    return EXIT_FAILURE;
  }
  if ((options.overlap != 0 && options.overlap != 1) ||
      (options.coarse_correction != 0 && options.coarse_correction != 1) ||
      options.coarsening_factor < 2 || options.coarse_iterations < 1 ||
      !isfinite(options.coarse_omega) || options.coarse_omega <= 0.0 ||
      options.coarse_omega > 1.0) {
    fprintf(stderr, "Invalid solver options.\n");

    return EXIT_FAILURE;
  }
  // Initialize MPI with requested decomposition
  comm_setup(&rank, &size, pdims, pcoords, px, py, pz);

  // Validate global grid dimensions
  if (global_nx <= 0 || global_ny <= 0 || global_nz <= 0 || global_nx < px ||
      global_ny < py || global_nz < pz) {
    if (rank == 0) {
      fprintf(stderr, "Invalid global grid dimensions.\n");
    }
    // Free reusable halo communication buffers

    comm_finalize();
    return EXIT_FAILURE;
  }

  Grid3D grid;

  setup_par_domains(&grid, global_nx, global_ny, global_nz, pdims, pcoords);

  // ============================================================
  // Initialize coarse-grid geometry
  // ============================================================

  CoarseGrid3D coarse = {0};

  double avg_coarse_setup = 0.0;
  double max_coarse_setup = 0.0;

  double avg_coarse_allocation = 0.0;
  double max_coarse_allocation = 0.0;

  double total_coarse_memory = 0.0;
  double max_coarse_memory = 0.0;

  double avg_coarse_halo_setup = 0.0;
  double max_coarse_halo_setup = 0.0;

  double total_coarse_halo_memory = 0.0;
  double max_coarse_halo_memory = 0.0;

  double avg_full_halo_setup = 0.0;
  double max_full_halo_setup = 0.0;

  double total_full_halo_memory = 0.0;
  double max_full_halo_memory = 0.0;
  if (options.coarse_correction) {

    // ========================================================
    // 1. Initialize coarse-grid geometry
    // ========================================================

    int status = coarse_setup(&coarse, &grid, &options, pdims, pcoords);

    if (status != 0) {
      if (rank == 0) {
        fprintf(stderr, "Invalid coarse-grid configuration.\n"
                        "Require (Nf + 1) divisible by s * P "
                        "in each direction.\n"
                        "Require at least one coarse unknown "
                        "per rank in each direction.\n");
      }

      comm_finalize();
      return EXIT_FAILURE;
    }

    // ========================================================
    // 2. Allocate coarse-grid arrays
    // ========================================================

    int alloc_status = coarse_allocate(&coarse);

    double alloc_failed = comm_max(alloc_status != 0 ? 1.0 : 0.0);

    if (alloc_failed > 0.0) {
      if (rank == 0) {
        fprintf(stderr, "Coarse-grid allocation failed.\n");
      }

      coarse_free(&coarse);
      comm_finalize();

      return EXIT_FAILURE;
    }

    // ========================================================
    // 3. Initialize axial communication
    // ========================================================

    comm_exchange_setup(&coarse.halo, coarse.grid.nx, coarse.grid.ny,
                        coarse.grid.nz);

    coarse.halo.track_global = 0;

    // ========================================================
    // 4. Initialize full communication
    // ========================================================

    int full_status = comm_full_setup(&coarse.full_halo, coarse.grid.nx,
                                      coarse.grid.ny, coarse.grid.nz);

    double full_failed = comm_max(full_status != 0 ? 1.0 : 0.0);

    if (full_failed > 0.0) {
      if (rank == 0) {
        fprintf(stderr, "Full coarse halo allocation failed.\n");
      }

      coarse_free(&coarse);
      comm_finalize();

      return EXIT_FAILURE;
    }

    // ============================================================
    // Coarse-grid geometry setup timings
    // ============================================================

    avg_coarse_setup = comm_sum(coarse.timers.time_setup) / size;

    max_coarse_setup = comm_max(coarse.timers.time_setup);

    // ============================================================
    // Coarse-grid allocation timings
    // ============================================================

    avg_coarse_allocation = comm_sum(coarse.timers.time_allocation) / size;

    max_coarse_allocation = comm_max(coarse.timers.time_allocation);

    // ============================================================
    // Coarse-grid numerical array memory
    // ============================================================

    double local_coarse_memory = 3.0 * coarse.n * sizeof(double);

    total_coarse_memory = comm_sum(local_coarse_memory);

    max_coarse_memory = comm_max(local_coarse_memory);
    // Collect setup timings
    avg_coarse_halo_setup = comm_sum(coarse.halo.time_setup) / size;

    max_coarse_halo_setup = comm_max(coarse.halo.time_setup);

    avg_full_halo_setup = comm_sum(coarse.full_halo.time_setup) / size;

    max_full_halo_setup = comm_max(coarse.full_halo.time_setup);

    // Two send buffers and two receive buffers
    double local_full_halo_memory =
        4.0 * coarse.full_halo.capacity * sizeof(double);

    total_full_halo_memory = comm_sum(local_full_halo_memory);

    max_full_halo_memory = comm_max(local_full_halo_memory);

    // Local communication buffer memory
    double local_coarse_halo_memory = 0.0;

    for (int d = 0; d < NUM_FACES; ++d) {
      local_coarse_halo_memory += 2.0 * coarse.halo.counts[d] * sizeof(double);
    }

    // Global and maximum local communication memory
    total_coarse_halo_memory = comm_sum(local_coarse_halo_memory);

    max_coarse_halo_memory = comm_max(local_coarse_halo_memory);

    // ============================================================
    // Coarse-grid verification
    // ============================================================

#if RUN_COARSE_TESTS
    if (coarse_run_tests(&grid, &coarse, rank) != 0) {
      coarse_free(&coarse);
      comm_finalize();

      return EXIT_FAILURE;
    }
#endif
  }
  // Local dimensions
  int nx = grid.nx;
  int ny = grid.ny;
  int nz = grid.nz;

  // Initialize reusable halo communication buffers
  HaloExchange3D halo = {0};

  if (options.overlap) {
    comm_exchange_setup(&halo, nx, ny, nz);
  }
  // Allocate local arrays including ghost layers
  size_t n = (size_t)(nx + 2) * (ny + 2) * (nz + 2);

  double *u = calloc(n, sizeof(double));
  double *f = calloc(n, sizeof(double));
  double allocation_failed = comm_max((!u || !f) ? 1.0 : 0.0);

  if (allocation_failed > 0.0) {
    fprintf(stderr, "Rank %d: allocation failed\n", rank);
    free(u);
    free(f);
    // Free reusable halo communication buffers
    if (options.overlap) {
      comm_exchange_free(&halo);
    }
    if (options.coarse_correction) {
      coarse_free(&coarse);
    }
    comm_finalize();
    return EXIT_FAILURE;
  }

  setup_rhs(f, &grid);

  int maxit = 5000;
  double tol = 1.0e-8;

  comm_sync();

  comm_reset_timers();
  solver_reset_timers();
  if (options.overlap) {
    comm_exchange_reset_timers(&halo);
  }

  if (options.coarse_correction) {
    comm_exchange_reset_timers(&coarse.halo);
    comm_full_reset_timers(&coarse.full_halo);
  }
  double t0 = comm_wtime();

  int iterations = jpcg_solve(u, f, &grid, &options, &halo, maxit, &tol, rank);

  // Local elapsed solve time
  double elapsed_local = comm_wtime() - t0;

  // Save timers before performing reporting reductions
  CommTimers timers = comm_get_timers();
  SolverTimers st = solver_get_timers();

  // Total solve times
  double elapsed = comm_max(elapsed_local);
  double avg_elapsed = comm_sum(elapsed_local) / size;

  // ============================================================
  // Communication timings
  // ============================================================

  double avg_halo = comm_sum(timers.time_halo) / size;
  double max_halo = comm_max(timers.time_halo);

  double avg_halo_wait = comm_sum(timers.time_halo_wait) / size;
  double max_halo_wait = comm_max(timers.time_halo_wait);

  double avg_sum = comm_sum(timers.time_sum) / size;
  double max_sum = comm_max(timers.time_sum);

  double avg_max = comm_sum(timers.time_max) / size;
  double max_max = comm_max(timers.time_max);

  // ============================================================
  // Computational timings
  // ============================================================

  double avg_preconditioner = comm_sum(st.time_preconditioner) / size;
  double max_preconditioner = comm_max(st.time_preconditioner);

  // Exclusive computational timings
  double matvec_local = st.time_matvec - timers.time_halo;
  double dot_local = st.time_dot_product - timers.time_sum;

  // Matrix-vector computation
  double avg_matvec = comm_sum(matvec_local) / size;
  double max_matvec = comm_max(matvec_local);

  // Local dot product computation
  double avg_dot = comm_sum(dot_local) / size;
  double max_dot = comm_max(dot_local);

  double avg_vector = comm_sum(st.time_vector_update) / size;
  double max_vector = comm_max(st.time_vector_update);

  double avg_interior = comm_sum(st.time_interior) / size;
  double max_interior = comm_max(st.time_interior);

  double avg_boundary = comm_sum(st.time_boundary) / size;
  double max_boundary = comm_max(st.time_boundary);

  // ============================================================
  // Initialization and cleanup timings
  // ============================================================

  double avg_init = comm_sum(st.time_initialization) / size;
  double max_init = comm_max(st.time_initialization);

  double avg_cleanup = comm_sum(st.time_cleanup) / size;
  double max_cleanup = comm_max(st.time_cleanup);

  // ============================================================
  // Remaining execution time
  // ============================================================

  double other_local = elapsed_local - timers.time_halo - timers.time_sum -
                       timers.time_max - st.time_preconditioner - matvec_local -
                       dot_local - st.time_vector_update;

  double avg_other = comm_sum(other_local) / size;
  double max_other = comm_max(other_local);

  // Compute numerical error
  double error = compute_error(u, &grid);

  if (rank == 0) {
    printf("\n====================================\n");
    printf("3D Jacobi-PCG Poisson Solver\n");
    printf("====================================\n");
    printf("MPI ranks:         %d\n", size);
    printf("Global grid:       %d x %d x %d\n", grid.global_nx, grid.global_ny,
           grid.global_nz);
    printf("Local grid:        %d x %d x %d\n", nx, ny, nz);
    printf("Iterations:        %d\n", iterations);
    printf("Relative residual: %.9e\n", tol);
    printf("RMS error:         %.9e\n", error);
    printf("Solve time:        %.9e s\n", elapsed);
    printf("====================================\n");
    printf("Overlap requested:       %s\n",
           options.overlap ? "Enabled" : "Disabled");

    printf("Coarse correction requested: %s\n",
           options.coarse_correction ? "Enabled" : "Disabled");

    if (options.coarse_correction) {
      const Grid3D *cg = &coarse.grid;

      // ============================================================
      // Coarse grid configuration
      // ============================================================
      printf("\n====================================\n");
      printf("Coarse Grid Configuration\n");
      printf("====================================\n");

      printf("Coarsening factor:   %d\n", coarse.coarsening_factor);

      printf("Coarse global grid:  %d x %d x %d\n", cg->global_nx,
             cg->global_ny, cg->global_nz);

      printf("Coarse local grid:   %d x %d x %d\n", cg->nx, cg->ny, cg->nz);

      printf("Coarse grid spacing: %.6e %.6e %.6e\n", cg->dx, cg->dy, cg->dz);

      printf("Coarse iterations:   %d\n", coarse.iterations);

      printf("Coarse omega:        %.3f\n", coarse.omega);

      double fine_unknowns =
          (double)grid.global_nx * grid.global_ny * grid.global_nz;

      double coarse_unknowns =
          (double)cg->global_nx * cg->global_ny * cg->global_nz;

      printf("Fine unknowns:       %.0f\n", fine_unknowns);

      printf("Coarse unknowns:     %.0f\n", coarse_unknowns);

      printf("Unknown reduction:   %.2fx\n", fine_unknowns / coarse_unknowns);

      printf("Average setup time:  %.9e s\n", avg_coarse_setup);

      printf("Maximum setup time:  %.9e s\n", max_coarse_setup);

      printf("Local storage size:  %zu\n", coarse.n);

      printf("Total coarse memory: %.3f KiB\n", total_coarse_memory / 1024.0);

      printf("Max memory per rank: %.3f KiB\n", max_coarse_memory / 1024.0);

      printf("Avg allocation time: %.9e s\n", avg_coarse_allocation);

      printf("Max allocation time: %.9e s\n", max_coarse_allocation);

      printf("Avg halo setup time: %.9e s\n", avg_coarse_halo_setup);

      printf("Max halo setup time: %.9e s\n", max_coarse_halo_setup);

      printf("Total halo memory:   %.3f KiB\n",
             total_coarse_halo_memory / 1024.0);

      printf("Max halo memory:     %.3f KiB\n",
             max_coarse_halo_memory / 1024.0);

      printf("Combined memory:     %.3f KiB\n",
             (total_coarse_memory + total_coarse_halo_memory +
              total_full_halo_memory) /
                 1024.0);

      printf("Avg full halo setup: %.9e s\n", avg_full_halo_setup);

      printf("Max full halo setup: %.9e s\n", max_full_halo_setup);

      printf("Full halo memory:    %.3f KiB\n",
             total_full_halo_memory / 1024.0);

      printf("Max full halo memory: %.3f KiB\n", max_full_halo_memory / 1024.0);

      printf("Coarse correction:   Not yet implemented\n");

      printf("====================================\n");
    }
    printf("\n");
    printf("==================================================================="
           "=\n");
    printf("                       Performance Breakdown\n");
    printf("==================================================================="
           "=\n");

    printf("%-24s %15s %15s %10s\n", "Operation", "Average (s)", "Maximum (s)",
           "Avg. (%)");

    printf("-------------------------------------------------------------------"
           "-\n");

    // ============================================================
    // Communication
    // ============================================================

    printf("COMMUNICATION\n");

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "Halo exchange", avg_halo, max_halo,
           100.0 * avg_halo / avg_elapsed);

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "  MPI_Waitall", avg_halo_wait,
           max_halo_wait, 100.0 * avg_halo_wait / avg_elapsed);

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "Allreduce SUM", avg_sum, max_sum,
           100.0 * avg_sum / avg_elapsed);

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "Allreduce MAX", avg_max, max_max,
           100.0 * avg_max / avg_elapsed);

    // ============================================================
    // Computation
    // ============================================================

    printf("-------------------------------------------------------------------"
           "-\n");
    printf("COMPUTATION\n");

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "Preconditioning",
           avg_preconditioner, max_preconditioner,
           100.0 * avg_preconditioner / avg_elapsed);

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "Local matrix-vector", avg_matvec,
           max_matvec, 100.0 * avg_matvec / avg_elapsed);

    if (options.overlap) {
      printf("%-24s %15.6e %15.6e %9.2f%%\n", "  Interior stencil",
             avg_interior, max_interior, 100.0 * avg_interior / avg_elapsed);

      printf("%-24s %15.6e %15.6e %9.2f%%\n", "  Boundary stencil",
             avg_boundary, max_boundary, 100.0 * avg_boundary / avg_elapsed);
    }

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "Local dot products", avg_dot,
           max_dot, 100.0 * avg_dot / avg_elapsed);

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "Vector updates", avg_vector,
           max_vector, 100.0 * avg_vector / avg_elapsed);

    // ============================================================
    // Other
    // ============================================================

    printf("-------------------------------------------------------------------"
           "-\n");

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "Other", avg_other, max_other,
           100.0 * avg_other / avg_elapsed);

    // ============================================================
    // Total
    // ============================================================

    printf("==================================================================="
           "=\n");

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "Total solve time", avg_elapsed,
           elapsed, 100.0);

    printf("==================================================================="
           "=\n");

    // ============================================================
    // Additional diagnostic timings
    // ============================================================

    printf("\n");
    printf("Additional Timings (Inclusive)\n");
    printf("-------------------------------------------------------------------"
           "-\n");

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "Initialization", avg_init,
           max_init, 100.0 * avg_init / avg_elapsed);

    printf("%-24s %15.6e %15.6e %9.2f%%\n", "Cleanup", avg_cleanup, max_cleanup,
           100.0 * avg_cleanup / avg_elapsed);

    // ============================================================
    // Function call counts
    // ============================================================

    printf("\n");
    printf("Function Call Counts (Rank 0)\n");
    printf("-------------------------------------------------------------------"
           "-\n");

    printf("%-24s %lld\n", "Halo exchanges", timers.halo_calls);
    printf("%-24s %lld\n", "Allreduce SUM", timers.sum_calls);
    printf("%-24s %lld\n", "Allreduce MAX", timers.max_calls);
    printf("%-24s %lld\n", "Preconditioning", st.preconditioner_calls);
    printf("%-24s %lld\n", "Matrix-vector", st.matvec_calls);
    printf("%-24s %lld\n", "Dot products", st.dot_product_calls);
    printf("%-24s %lld\n", "Vector updates", st.vector_update_calls);

    printf("==================================================================="
           "=\n");
  }

  free(u);
  free(f);
  // Free reusable halo communication buffers
  if (options.overlap) {
    comm_exchange_free(&halo);
  }
  if (options.coarse_correction) {
    coarse_free(&coarse);
  }
  comm_finalize();

  return iterations < 0 ? EXIT_FAILURE : EXIT_SUCCESS;
}

#undef IDX
