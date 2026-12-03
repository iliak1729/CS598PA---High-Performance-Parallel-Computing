#ifndef POISSON_3D_PAR_H
#define POISSON_3D_PAR_H

#include "poisson_3D_comm.h"

typedef struct {
  int nx, ny, nz; // Local Dimensions
  int global_nx, global_ny, global_nz;

  int start_x, start_y, start_z;
  double dx, dy, dz;
} Grid3D;

typedef struct {
  int overlap;
  int coarse_correction;
  int coarsening_factor;
} SolverOptions;

typedef struct {
  double time_initialization;
  double time_preconditioner;
  double time_matvec;
  double time_dot_product;
  double time_vector_update;
  double time_cleanup;

  double time_interior;
  double time_boundary;

  long long preconditioner_calls;
  long long matvec_calls;
  long long dot_product_calls;
  long long vector_update_calls;

} SolverTimers;

void setup_par_domains(Grid3D *g, int global_nx, int global_ny, int global_nz,
                       const int pdims[3], const int pcoords[3]);

double grid_dot_product(const double *x, const double *y, const Grid3D *g);

// w = A*p
void ax(double *w, double *p, const Grid3D *g);

void ax_interior(double *w, const double *p, const Grid3D *g);

void ax_boundary(double *w, const double *p, const Grid3D *g);

void ax_overlapping(double *w, double *p, const Grid3D *g,
                    HaloExchange3D *halo);
// x = y + a*x
void add2s1(double *x, const double *y, double a, const Grid3D *g);

void add2s2(double *x, const double *y, double a, const Grid3D *g);

void apply_preconditioner(double *z, const double *r, const Grid3D *g);

struct CoarseGrid3D;
int jpcg_solve(double *x, const double *b, const Grid3D *g,
               const SolverOptions *options, HaloExchange3D *halo,
               struct CoarseGrid3D *coarse, int maxit, double *tol, int rank);
void solver_reset_timers(void);

SolverTimers solver_get_timers(void);
#endif
