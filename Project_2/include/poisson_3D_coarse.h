#ifndef POISSON_3D_COARSE_H
#define POISSON_3D_COARSE_H

#include "poisson_3D_par.h"
#include <limits.h>
#include <mpi.h>

// Lapack functions
extern void dpotrf_(const char *uplo, const int *n, double *a, const int *lda,
                    int *info);

extern void dpotri_(const char *uplo, const int *n, double *a, const int *lda,
                    int *info);

typedef struct CoarseGrid3D {
  Grid3D grid;
  int s;

  double *Ac_inv;
  double *rc;
  double *ec;
  double *correction;

} CoarseGrid3D;

int coarse_setup(CoarseGrid3D *coarse, const Grid3D *fine, int s,
                 const int pdims[3], const int pcoords[3]);

double interpolation_weight(int i, int I, int s);

void apply_J(double *vf, double *vc, const Grid3D *fine,
             const CoarseGrid3D *coarse);

void apply_JT(double *vc, const double *vf, const Grid3D *fine,
              const CoarseGrid3D *coarse);

void coarse_ax(double *wc, double *vc, double *vf, double *wf,
               const Grid3D *fine, const CoarseGrid3D *coarse);

double *construct_Ac_inverse(const Grid3D *fine, const CoarseGrid3D *coarse,
                             int rank);

void apply_Ac_inverse(double *ec, const double *rc, const double *Ac_inv,
                      const CoarseGrid3D *coarse);

void apply_coarse_correction(double *z, const double *r, double *rc, double *ec,
                             double *correction, const double *Ac_inv,
                             const Grid3D *fine, const CoarseGrid3D *coarse);
#endif