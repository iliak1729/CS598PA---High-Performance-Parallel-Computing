#include "poisson_3D_coarse.h"

#include <stddef.h>
#include <stdlib.h>

// Lapack functions
extern void dpotrf_(const char *uplo, const int *n, double *a, const int *lda,
                    int *info);

extern void dpotri_(const char *uplo, const int *n, double *a, const int *lda,
                    int *info);
static CoarseTimers coarse_timers = {0};
static CoarseSetupTimers coarse_setup_timers = {0};

void coarse_setup_reset_timers(void) {
  coarse_setup_timers = (CoarseSetupTimers){0};
}

CoarseSetupTimers coarse_setup_get_timers(void) { return coarse_setup_timers; }
void coarse_reset_timers(void) { coarse_timers = (CoarseTimers){0}; }

CoarseTimers coarse_get_timers(void) { return coarse_timers; }

int coarse_setup(CoarseGrid3D *coarse, const Grid3D *fine, int s,
                 const int pdims[3], const int pcoords[3]) {
  if (s < 2)
    return -1;

  int Nf[3] = {fine->global_nx, fine->global_ny, fine->global_nz};

  int Nc[3];

  for (int d = 0; d < 3; ++d) {
    if ((Nf[d] + 1) % ((long long)s * pdims[d]) != 0)
      return -1;

    Nc[d] = (Nf[d] + 1) / s - 1;

    if (Nc[d] < pdims[d])
      return -1;
  }

  coarse->s = s;

  setup_par_domains(&coarse->grid, Nc[0], Nc[1], Nc[2], pdims, pcoords);

  return 0;
}

double interpolation_weight(int i, int I, int s) {
  int distance = abs(i - s * I);

  if (distance >= s)
    return 0.0;

  return 1.0 - (double)distance / s;
}

void apply_J(double *vf, double *vc, const Grid3D *fine,
             const CoarseGrid3D *coarse) {
  double t0 = comm_wtime();
  const Grid3D *cg = &coarse->grid;
  const int s = coarse->s;

  double tc = comm_wtime();

  comm_transfer(vc, cg->nx, cg->ny, cg->nz, 0);

  coarse_timers.time_J_comm += comm_wtime() - tc;

  for (int k = 1; k <= fine->nz; ++k)
    for (int j = 1; j <= fine->ny; ++j)
      for (int i = 1; i <= fine->nx; ++i) {
        // Global fine-grid indices
        int ig = fine->start_x + i;
        int jg = fine->start_y + j;
        int kg = fine->start_z + k;

        // Lower global coarse-grid indices
        int I = ig / s;
        int J = jg / s;
        int K = kg / s;

        double value = 0.0;

        for (int c = 0; c <= 1; ++c)
          for (int b = 0; b <= 1; ++b)
            for (int a = 0; a <= 1; ++a) {
              double weight = interpolation_weight(ig, I + a, s) *
                              interpolation_weight(jg, J + b, s) *
                              interpolation_weight(kg, K + c, s);

              if (weight == 0.0)
                continue;

              // Exclude physical boundary nodes
              if (I + a < 1 || I + a > cg->global_nx || J + b < 1 ||
                  J + b > cg->global_ny || K + c < 1 || K + c > cg->global_nz)
                continue;
              // Local coarse-grid indices
              int ic = I + a - cg->start_x;
              int jc = J + b - cg->start_y;
              int kc = K + c - cg->start_z;

              size_t lc = ((size_t)kc * (cg->ny + 2) + jc) * (cg->nx + 2) + ic;

              value += weight * vc[lc];
            }

        size_t lf = ((size_t)k * (fine->ny + 2) + j) * (fine->nx + 2) + i;

        vf[lf] = value;
      }
  coarse_timers.time_J += comm_wtime() - t0;
}

void apply_JT(double *vc, const double *vf, const Grid3D *fine,
              const CoarseGrid3D *coarse) {
  double t0 = comm_wtime();
  const Grid3D *cg = &coarse->grid;
  const int s = coarse->s;

  // Initialize coarse vector to zero
  size_t nc =
      ((size_t)cg->nx + 2) * ((size_t)cg->ny + 2) * ((size_t)cg->nz + 2);

  for (size_t l = 0; l < nc; ++l)
    vc[l] = 0.0;

  for (int k = 1; k <= fine->nz; ++k)
    for (int j = 1; j <= fine->ny; ++j)
      for (int i = 1; i <= fine->nx; ++i) {
        // Global fine-grid indices
        int ig = fine->start_x + i;
        int jg = fine->start_y + j;
        int kg = fine->start_z + k;

        // Lower global coarse-grid indices
        int I = ig / s;
        int J = jg / s;
        int K = kg / s;

        size_t lf = ((size_t)k * (fine->ny + 2) + j) * (fine->nx + 2) + i;

        for (int c = 0; c <= 1; ++c)
          for (int b = 0; b <= 1; ++b)
            for (int a = 0; a <= 1; ++a) {
              double weight = interpolation_weight(ig, I + a, s) *
                              interpolation_weight(jg, J + b, s) *
                              interpolation_weight(kg, K + c, s);

              if (weight == 0.0)
                continue;

              // Exclude physical boundary nodes
              if (I + a < 1 || I + a > cg->global_nx || J + b < 1 ||
                  J + b > cg->global_ny || K + c < 1 || K + c > cg->global_nz)
                continue;

              // Local coarse-grid indices
              int ic = I + a - cg->start_x;
              int jc = J + b - cg->start_y;
              int kc = K + c - cg->start_z;

              size_t lc = ((size_t)kc * (cg->ny + 2) + jc) * (cg->nx + 2) + ic;

              vc[lc] += weight * vf[lf];
            }
      }
  double tc = comm_wtime();

  comm_transfer(vc, cg->nx, cg->ny, cg->nz, 1);

  coarse_timers.time_JT_comm += comm_wtime() - tc;

  coarse_timers.time_JT += comm_wtime() - t0;
}

void coarse_ax(double *wc, double *vc, double *vf, double *wf,
               const Grid3D *fine, const CoarseGrid3D *coarse) {
  apply_J(vf, vc, fine, coarse);

  ax(wf, vf, fine);

  apply_JT(wc, wf, fine, coarse);
}

// Helpers
static int coarse_global_index(int i, int j, int k, const Grid3D *g) {
  int I = g->start_x + i;
  int J = g->start_y + j;
  int K = g->start_z + k;

  return (I - 1) + g->global_nx * (J - 1) +
         g->global_nx * g->global_ny * (K - 1);
}

double *construct_Ac_inverse(const Grid3D *fine, const CoarseGrid3D *coarse,
                             int rank) {
  double t_total = comm_wtime();
  double t0 = comm_wtime();
  double tc;
  const Grid3D *cg = &coarse->grid;

  // Number of global coarse unknowns
  size_t Nc_size = (size_t)cg->global_nx * cg->global_ny * cg->global_nz;

  if (Nc_size > INT_MAX)
    return NULL;

  int Nc = (int)Nc_size;

  // Number of locally owned coarse unknowns
  size_t Nc_local = (size_t)cg->nx * cg->ny * cg->nz;

  // Local storage including ghost nodes
  size_t nf =
      ((size_t)fine->nx + 2) * ((size_t)fine->ny + 2) * ((size_t)fine->nz + 2);

  size_t nc =
      ((size_t)cg->nx + 2) * ((size_t)cg->ny + 2) * ((size_t)cg->nz + 2);

  // Workspace for applying Ac
  double *vf = calloc(nf, sizeof(double));
  double *wf = calloc(nf, sizeof(double));

  double *vc = calloc(nc, sizeof(double));
  double *wc = calloc(nc, sizeof(double));

  double *column = calloc(Nc, sizeof(double));
  double *global_column = calloc(Nc, sizeof(double));

  // Full matrix stored only on rank 0
  double *Ac = NULL;

  if (rank == 0)
    Ac = calloc((size_t)Nc * Nc, sizeof(double));

  // Local rows of the inverse
  double *Ac_inv = calloc(Nc_local * Nc, sizeof(double));

  if (comm_max((!vf || !wf || !vc || !wc || !column || !global_column ||
                !Ac_inv || (rank == 0 && !Ac))
                   ? 1.0
                   : 0.0))
    goto failure;
  coarse_setup_timers.time_allocation += comm_wtime() - t0;
  t0 = comm_wtime();
  // Construct Ac column by column
  for (int col = 0; col < Nc; ++col) {
    for (size_t l = 0; l < nc; ++l)
      vc[l] = 0.0;

    for (int l = 0; l < Nc; ++l)
      column[l] = 0.0;

    // Initialize standard basis vector
    for (int k = 1; k <= cg->nz; ++k)
      for (int j = 1; j <= cg->ny; ++j)
        for (int i = 1; i <= cg->nx; ++i) {
          int global = coarse_global_index(i, j, k, cg);

          size_t local = ((size_t)k * (cg->ny + 2) + j) * (cg->nx + 2) + i;

          if (global == col)
            vc[local] = 1.0;
        }

    // wc = J^T A J vc
    coarse_ax(wc, vc, vf, wf, fine, coarse);

    // Extract locally owned column entries
    for (int k = 1; k <= cg->nz; ++k)
      for (int j = 1; j <= cg->ny; ++j)
        for (int i = 1; i <= cg->nx; ++i) {
          int global = coarse_global_index(i, j, k, cg);

          size_t local = ((size_t)k * (cg->ny + 2) + j) * (cg->nx + 2) + i;

          column[global] = wc[local];
        }

    // Assemble column on rank 0
    tc = comm_wtime();

    MPI_Reduce(column, global_column, Nc, MPI_DOUBLE, MPI_SUM, 0,
               MPI_COMM_WORLD);

    coarse_setup_timers.time_assembly_comm += comm_wtime() - tc;

    // Store in column-major format for LAPACK
    if (rank == 0)
      for (int row = 0; row < Nc; ++row)
        Ac[(size_t)col * Nc + row] = global_column[row];
  }

  coarse_setup_timers.time_assembly += comm_wtime() - t0;

  // Invert Ac on rank 0
  int info = 0;

  if (rank == 0) {
    char uplo = 'L';

    // Cholesky factorization
    t0 = comm_wtime();

    dpotrf_(&uplo, &Nc, Ac, &Nc, &info);

    coarse_setup_timers.time_factorization += comm_wtime() - t0;

    // Matrix inversion
    if (info == 0) {
      t0 = comm_wtime();

      dpotri_(&uplo, &Nc, Ac, &Nc, &info);

      coarse_setup_timers.time_inversion += comm_wtime() - t0;
    }

    // Complete the upper triangle
    if (info == 0) {
      t0 = comm_wtime();

      for (int col = 0; col < Nc; ++col)
        for (int row = 0; row < col; ++row)
          Ac[(size_t)col * Nc + row] = Ac[(size_t)row * Nc + col];

      coarse_setup_timers.time_symmetry += comm_wtime() - t0;
    }
  }

  MPI_Bcast(&info, 1, MPI_INT, 0, MPI_COMM_WORLD);

  if (info != 0)
    goto failure;

  // Distribute the rows of Ac inverse
  t0 = comm_wtime();
  for (int col = 0; col < Nc; ++col) {
    if (rank == 0)
      for (int row = 0; row < Nc; ++row)
        global_column[row] = Ac[(size_t)col * Nc + row];

    tc = comm_wtime();

    MPI_Bcast(global_column, Nc, MPI_DOUBLE, 0, MPI_COMM_WORLD);

    coarse_setup_timers.time_distribution_comm += comm_wtime() - tc;

    size_t row = 0;

    for (int k = 1; k <= cg->nz; ++k)
      for (int j = 1; j <= cg->ny; ++j)
        for (int i = 1; i <= cg->nx; ++i) {
          int global = coarse_global_index(i, j, k, cg);

          Ac_inv[row * Nc + col] = global_column[global];

          ++row;
        }
  }
  coarse_setup_timers.time_distribution += comm_wtime() - t0;

  t0 = comm_wtime();

  free(Ac);
  free(vf);
  free(wf);
  free(vc);
  free(wc);
  free(column);
  free(global_column);

  coarse_setup_timers.time_cleanup += comm_wtime() - t0;

  coarse_setup_timers.time_total += comm_wtime() - t_total;

  return Ac_inv;

failure:

  free(Ac);
  free(Ac_inv);
  free(vf);
  free(wf);
  free(vc);
  free(wc);
  free(column);
  free(global_column);

  return NULL;
}

void apply_Ac_inverse(double *ec, const double *rc, const double *Ac_inv,
                      const CoarseGrid3D *coarse) {
  double t0 = comm_wtime();
  const Grid3D *cg = &coarse->grid;

  int Nc = cg->global_nx * cg->global_ny * cg->global_nz;

  double *global_rc = calloc(Nc, sizeof(double));

  if (!global_rc)
    MPI_Abort(MPI_COMM_WORLD, 1);

  // Insert locally owned residual values
  for (int k = 1; k <= cg->nz; ++k)
    for (int j = 1; j <= cg->ny; ++j)
      for (int i = 1; i <= cg->nx; ++i) {
        int global = coarse_global_index(i, j, k, cg);

        size_t local = ((size_t)k * (cg->ny + 2) + j) * (cg->nx + 2) + i;

        global_rc[global] = rc[local];
      }

  // Assemble the complete coarse residual on every rank
  double tc = comm_wtime();

  MPI_Allreduce(MPI_IN_PLACE, global_rc, Nc, MPI_DOUBLE, MPI_SUM,
                MPI_COMM_WORLD);

  coarse_timers.time_Ac_inverse_comm += comm_wtime() - tc;

  // Apply locally owned rows of Ac inverse
  size_t row = 0;

  for (int k = 1; k <= cg->nz; ++k)
    for (int j = 1; j <= cg->ny; ++j)
      for (int i = 1; i <= cg->nx; ++i) {
        double value = 0.0;

        for (int col = 0; col < Nc; ++col)
          value += Ac_inv[row * Nc + col] * global_rc[col];

        size_t local = ((size_t)k * (cg->ny + 2) + j) * (cg->nx + 2) + i;

        ec[local] = value;

        ++row;
      }

  free(global_rc);
  coarse_timers.time_Ac_inverse += comm_wtime() - t0;
}

void apply_coarse_correction(double *z, const double *r, double *rc, double *ec,
                             double *correction, const double *Ac_inv,
                             const Grid3D *fine, const CoarseGrid3D *coarse) {
  apply_JT(rc, r, fine, coarse);

  apply_Ac_inverse(ec, rc, Ac_inv, coarse);

  apply_J(correction, ec, fine, coarse);
  double t0 = comm_wtime();
  for (int k = 1; k <= fine->nz; ++k)
    for (int j = 1; j <= fine->ny; ++j)
      for (int i = 1; i <= fine->nx; ++i) {
        size_t l = ((size_t)k * (fine->ny + 2) + j) * (fine->nx + 2) + i;

        z[l] += correction[l];
      }
  coarse_timers.time_addition += comm_wtime() - t0;
}