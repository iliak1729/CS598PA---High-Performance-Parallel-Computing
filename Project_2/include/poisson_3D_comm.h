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

void comm_transfer(double *u, int nx, int ny, int nz, int transpose);

#endif