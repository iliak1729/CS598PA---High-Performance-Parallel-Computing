#ifndef POISSON_3D_COARSE_H
#define POISSON_3D_COARSE_H

#include "poisson_3D_comm.h"
#include "poisson_3D_par.h"
#include <stddef.h>
typedef struct {
  // Initialization and cleanup
  double time_setup;
  double time_allocation;
  double time_cleanup;

  // Numerical operators
  double time_matvec;

  // Function call counts
  long long matvec_calls;

} CoarseTimers;

typedef struct {
  Grid3D grid;

  int coarsening_factor;
  int iterations;
  double omega;

  // Local coarse-grid arrays
  size_t n;

  double *r;
  double *e;
  double *w;

  // Axial communication for the Laplacian
  HaloExchange3D halo;

  // Full communication for grid transfers
  FullHalo3D full_halo;

  // Performance timers
  CoarseTimers timers;

} CoarseGrid3D;

typedef struct {
  // Lower surrounding coarse-grid local indices
  int i;
  int j;
  int k;

  // Interpolation weights in each direction
  double wx[2];
  double wy[2];
  double wz[2];

} Interpolation3D;

// Initialize distributed coarse-grid geometry
int coarse_setup(CoarseGrid3D *coarse, const Grid3D *fine,
                 const SolverOptions *options, const int pdims[3],
                 const int pcoords[3]);

int coarse_allocate(CoarseGrid3D *coarse);

void coarse_free(CoarseGrid3D *coarse);

void coarse_ax(double *w, double *p, CoarseGrid3D *coarse);

Interpolation3D coarse_interpolation(int i, int j, int k, const Grid3D *fine,
                                     const CoarseGrid3D *coarse);

void coarse_exchange_axial(double *u, CoarseGrid3D *coarse);

int coarse_test_axial(CoarseGrid3D *coarse);

int coarse_test_full(CoarseGrid3D *coarse);

int coarse_test_additive(CoarseGrid3D *coarse);

int coarse_test_matvec(CoarseGrid3D *coarse);

int coarse_test_interpolation(const Grid3D *fine, const CoarseGrid3D *coarse);

int coarse_run_tests(const Grid3D *fine, CoarseGrid3D *coarse, int rank);

#endif