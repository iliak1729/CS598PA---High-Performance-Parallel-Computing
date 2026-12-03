#ifndef POISSON_3D_COMM_H
#define POISSON_3D_COMM_H

#include <mpi.h>

enum { XMIN = 0, XMAX, YMIN, YMAX, ZMIN, ZMAX, NUM_FACES };

typedef struct {
  int nx, ny, nz;

  int counts[NUM_FACES];

  double *sendbuf[NUM_FACES];
  double *recvbuf[NUM_FACES];

  MPI_Request requests[2 * NUM_FACES];

  // Independent communication timing
  double time_setup;
  double time_exchange;
  double time_wait;
  double time_cleanup;

  long long exchange_calls;

  // Include in global fine-grid communication timers?
  int track_global;

} HaloExchange3D;

typedef struct {
  double time_halo;
  double time_halo_wait;

  double time_sum;
  double time_max;

  long long halo_calls;
  long long sum_calls;
  long long max_calls;

} CommTimers;

typedef struct {
  int nx, ny, nz;

  int counts[3];
  int capacity;

  // Reusable communication buffers
  double *sendbuf[2];
  double *recvbuf[2];

  // Setup and cleanup timings
  double time_setup;
  double time_cleanup;

  // Forward communication timings
  double time_exchange;
  double time_wait;

  long long exchange_calls;
  long long wait_calls;

  // Additive reverse communication timings
  double time_additive;
  double time_additive_wait;

  long long additive_calls;
  long long additive_wait_calls;

} FullHalo3D;

void comm_setup(int *rank, int *size, int pdmins[3], int pcoords[3], int px,
                int py, int pz);

void comm_finalize(void);

double comm_sum(double value);

double comm_max(double value);

double comm_wtime(void);

void comm_sync(void);

void update_boundary(double *u, int nx, int ny, int nz);

void comm_exchange_setup(HaloExchange3D *halo, int nx, int ny, int nz);

void comm_exchange_free(HaloExchange3D *halo);

void comm_exchange_start(double *u, HaloExchange3D *halo);

void comm_exchange_finish(double *u, HaloExchange3D *halo);

void comm_reset_timers(void);

CommTimers comm_get_timers(void);

void comm_exchange_reset_timers(HaloExchange3D *halo);

int comm_full_setup(FullHalo3D *halo, int nx, int ny, int nz);

void comm_exchange_full(double *u, FullHalo3D *halo);

void comm_full_free(FullHalo3D *halo);

void comm_full_reset_timers(FullHalo3D *halo);

void comm_exchange_additive(double *u, FullHalo3D *halo);
#endif