#include "poisson_3D_comm.h"
#include <limits.h>
#include <math.h>
#include <mpi.h>
#include <stdio.h>
#include <stdlib.h>

static MPI_Comm cart_comm = MPI_COMM_NULL;
static int rank_id;
static int num_ranks;
static int dims[3];
static int coords[3];
static int neighbors[6];
static CommTimers timers = {0};

#define IDX(i, j, k) (((size_t)(k) * (ny + 2) + (j)) * (nx + 2) + (i))

void comm_setup(int *rank, int *size, int pdims[3], int pcoords[3], int px,
                int py, int pz) {
  MPI_Init(NULL, NULL);

  MPI_Comm_size(MPI_COMM_WORLD, &num_ranks);

  // Domain Decomposition
  dims[0] = px;
  dims[1] = py;
  dims[2] = pz;

  // Verify decomposition matches number of MPI ranks
  if (px <= 0 || py <= 0 || pz <= 0 || (long long)px * py * pz != num_ranks) {
    fprintf(stderr,
            "Invalid processor decomposition: %d x %d x %d "
            "for %d MPI ranks\n",
            px, py, pz, num_ranks);

    MPI_Abort(MPI_COMM_WORLD, 1);
  }

  int periods[3] = {0, 0, 0};

  MPI_Cart_create(MPI_COMM_WORLD, 3, dims, periods, 0, &cart_comm);

  MPI_Comm_rank(cart_comm, &rank_id);
  MPI_Cart_coords(cart_comm, rank_id, 3, coords);

  MPI_Cart_shift(cart_comm, 0, 1, &neighbors[XMIN], &neighbors[XMAX]);

  MPI_Cart_shift(cart_comm, 1, 1, &neighbors[YMIN], &neighbors[YMAX]);

  MPI_Cart_shift(cart_comm, 2, 1, &neighbors[ZMIN], &neighbors[ZMAX]);

  *rank = rank_id;
  *size = num_ranks;

  for (int d = 0; d < 3; ++d) {
    pdims[d] = dims[d];
    pcoords[d] = coords[d];
  }

  if (rank_id == 0) {
    printf("\nProcessor decomposition: %d x %d x %d\n", dims[0], dims[1],
           dims[2]);
  }
}

void comm_finalize(void) {
  MPI_Comm_free(&cart_comm);
  MPI_Finalize();
}

double comm_sum(double value) {
  double result;

  double t0 = MPI_Wtime();

  MPI_Allreduce(&value, &result, 1, MPI_DOUBLE, MPI_SUM, cart_comm);

  timers.time_sum += MPI_Wtime() - t0;
  timers.sum_calls++;

  return result;
}

double comm_max(double value) {
  double result;

  double t0 = MPI_Wtime();

  MPI_Allreduce(&value, &result, 1, MPI_DOUBLE, MPI_MAX, cart_comm);

  timers.time_max += MPI_Wtime() - t0;
  timers.max_calls++;

  return result;
}

double comm_wtime(void) { return MPI_Wtime(); }

void comm_sync(void) { MPI_Barrier(cart_comm); }

void update_boundary(double *u, int nx, int ny, int nz) {
  double t0 = MPI_Wtime();
  int counts[6] = {
      ny * nz, // XMIN
      ny * nz, // XMAX
      nx * nz, // YMIN
      nx * nz, // YMAX
      nx * ny, // ZMIN
      nx * ny  // ZMAX
  };

  double *sendbuf[6];
  double *recvbuf[6];

  MPI_Request requests[12];
  // ALLOCATE BUFFERS
  for (int d = 0; d < 6; ++d) {
    sendbuf[d] = malloc((size_t)counts[d] * sizeof(double));
    recvbuf[d] = malloc((size_t)counts[d] * sizeof(double));

    if (!sendbuf[d] || !recvbuf[d]) {
      fprintf(stderr, "Rank %d: halo allocation failed\n", rank_id);

      MPI_Abort(cart_comm, 1);
    }
  }

  // PHYSICAL BOUNDARIES

  // X faces
  for (int k = 1; k <= nz; ++k) {
    for (int j = 1; j <= ny; ++j) {
      u[IDX(0, j, k)] = 0.0;
      u[IDX(nx + 1, j, k)] = 0.0;
    }
  }
  // Y faces
  for (int k = 1; k <= nz; ++k) {
    for (int i = 1; i <= nx; ++i) {
      u[IDX(i, 0, k)] = 0.0;
      u[IDX(i, ny + 1, k)] = 0.0;
    }
  }
  // Z faces
  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      u[IDX(i, j, 0)] = 0.0;
      u[IDX(i, j, nz + 1)] = 0.0;
    }
  }

  // COMMUNICATED BOUNDARIES

  // Pack X
  int n = 0;
  for (int k = 1; k <= nz; ++k) {
    for (int j = 1; j <= ny; ++j) {
      sendbuf[XMIN][n] = u[IDX(1, j, k)];
      sendbuf[XMAX][n] = u[IDX(nx, j, k)];
      ++n;
    }
  }

  // Pack Y
  n = 0;

  for (int k = 1; k <= nz; ++k)
    for (int i = 1; i <= nx; ++i) {
      sendbuf[YMIN][n] = u[IDX(i, 1, k)];
      sendbuf[YMAX][n] = u[IDX(i, ny, k)];
      ++n;
    }

  // Pack Z
  n = 0;
  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      sendbuf[ZMIN][n] = u[IDX(i, j, 1)];
      sendbuf[ZMAX][n] = u[IDX(i, j, nz)];
      ++n;
    }
  }
  // Post Recieves
  int req = 0;
  for (int d = 0; d < 6; ++d) {
    MPI_Irecv(recvbuf[d], counts[d], MPI_DOUBLE, neighbors[d], d, cart_comm,
              &requests[req++]);
  }

  // Post Sends
  int opposite[6] = {XMAX, XMIN, YMAX, YMIN, ZMAX, ZMIN};

  for (int d = 0; d < 6; ++d) {
    MPI_Isend(sendbuf[d], counts[d], MPI_DOUBLE, neighbors[d], opposite[d],
              cart_comm, &requests[req++]);
  }

  // Wait
  double tw = MPI_Wtime();

  MPI_Waitall(12, requests, MPI_STATUSES_IGNORE);

  timers.time_halo_wait += MPI_Wtime() - tw;

  // Unpack X
  n = 0;
  for (int k = 1; k <= nz; ++k) {
    for (int j = 1; j <= ny; ++j) {
      if (neighbors[XMIN] != MPI_PROC_NULL)
        u[IDX(0, j, k)] = recvbuf[XMIN][n];

      if (neighbors[XMAX] != MPI_PROC_NULL)
        u[IDX(nx + 1, j, k)] = recvbuf[XMAX][n];

      ++n;
    }
  }

  // Unpack Y
  n = 0;
  for (int k = 1; k <= nz; ++k) {
    for (int i = 1; i <= nx; ++i) {
      if (neighbors[YMIN] != MPI_PROC_NULL)
        u[IDX(i, 0, k)] = recvbuf[YMIN][n];

      if (neighbors[YMAX] != MPI_PROC_NULL)
        u[IDX(i, ny + 1, k)] = recvbuf[YMAX][n];

      ++n;
    }
  }
  // Unpack Z
  n = 0;
  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      if (neighbors[ZMIN] != MPI_PROC_NULL)
        u[IDX(i, j, 0)] = recvbuf[ZMIN][n];

      if (neighbors[ZMAX] != MPI_PROC_NULL)
        u[IDX(i, j, nz + 1)] = recvbuf[ZMAX][n];

      ++n;
    }
  }
  // Free
  for (int d = 0; d < 6; ++d) {
    free(sendbuf[d]);
    free(recvbuf[d]);
  }

  timers.time_halo += MPI_Wtime() - t0;
  timers.halo_calls++;
}

void comm_exchange_setup(HaloExchange3D *halo, int nx, int ny, int nz) {
  // Store local dimensions
  halo->nx = nx;
  halo->ny = ny;
  halo->nz = nz;

  // Number of values on each face
  halo->counts[XMIN] = ny * nz;
  halo->counts[XMAX] = ny * nz;

  halo->counts[YMIN] = nx * nz;
  halo->counts[YMAX] = nx * nz;

  halo->counts[ZMIN] = nx * ny;
  halo->counts[ZMAX] = nx * ny;

  // Allocate communication buffers
  for (int d = 0; d < NUM_FACES; ++d) {
    halo->sendbuf[d] = malloc((size_t)halo->counts[d] * sizeof(double));

    halo->recvbuf[d] = malloc((size_t)halo->counts[d] * sizeof(double));

    if (!halo->sendbuf[d] || !halo->recvbuf[d]) {
      fprintf(stderr, "Rank %d: halo allocation failed\n", rank_id);

      MPI_Abort(cart_comm, 1);
    }
  }

  // Initialize MPI requests
  for (int d = 0; d < 2 * NUM_FACES; ++d) {
    halo->requests[d] = MPI_REQUEST_NULL;
  }
}

void comm_exchange_free(HaloExchange3D *halo) {
  for (int d = 0; d < NUM_FACES; ++d) {
    free(halo->sendbuf[d]);
    free(halo->recvbuf[d]);

    halo->sendbuf[d] = NULL;
    halo->recvbuf[d] = NULL;
  }
}

void comm_exchange_start(double *u, HaloExchange3D *halo) {
  double t0 = MPI_Wtime();
  const int nx = halo->nx;
  const int ny = halo->ny;
  const int nz = halo->nz;

  // =========================================
  // Initialize physical boundary values
  // =========================================

  // X faces
  for (int k = 1; k <= nz; ++k)
    for (int j = 1; j <= ny; ++j) {
      u[IDX(0, j, k)] = 0.0;
      u[IDX(nx + 1, j, k)] = 0.0;
    }

  // Y faces
  for (int k = 1; k <= nz; ++k)
    for (int i = 1; i <= nx; ++i) {
      u[IDX(i, 0, k)] = 0.0;
      u[IDX(i, ny + 1, k)] = 0.0;
    }

  // Z faces
  for (int j = 1; j <= ny; ++j)
    for (int i = 1; i <= nx; ++i) {
      u[IDX(i, j, 0)] = 0.0;
      u[IDX(i, j, nz + 1)] = 0.0;
    }

  // =========================================
  // Post nonblocking receives
  // =========================================

  int req = 0;

  for (int d = 0; d < NUM_FACES; ++d) {
    MPI_Irecv(halo->recvbuf[d], halo->counts[d], MPI_DOUBLE, neighbors[d], d,
              cart_comm, &halo->requests[req++]);
  }

  // =========================================
  // Pack send buffers
  // =========================================

  // X faces
  int n = 0;

  for (int k = 1; k <= nz; ++k)
    for (int j = 1; j <= ny; ++j) {
      halo->sendbuf[XMIN][n] = u[IDX(1, j, k)];
      halo->sendbuf[XMAX][n] = u[IDX(nx, j, k)];

      ++n;
    }

  // Y faces
  n = 0;

  for (int k = 1; k <= nz; ++k)
    for (int i = 1; i <= nx; ++i) {
      halo->sendbuf[YMIN][n] = u[IDX(i, 1, k)];
      halo->sendbuf[YMAX][n] = u[IDX(i, ny, k)];

      ++n;
    }

  // Z faces
  n = 0;

  for (int j = 1; j <= ny; ++j)
    for (int i = 1; i <= nx; ++i) {
      halo->sendbuf[ZMIN][n] = u[IDX(i, j, 1)];
      halo->sendbuf[ZMAX][n] = u[IDX(i, j, nz)];

      ++n;
    }

  // =========================================
  // Post nonblocking sends
  // =========================================

  const int opposite[NUM_FACES] = {XMAX, XMIN, YMAX, YMIN, ZMAX, ZMIN};

  for (int d = 0; d < NUM_FACES; ++d) {
    MPI_Isend(halo->sendbuf[d], halo->counts[d], MPI_DOUBLE, neighbors[d],
              opposite[d], cart_comm, &halo->requests[req++]);
  }
  timers.time_halo += MPI_Wtime() - t0;
  timers.halo_calls++;
}

void comm_exchange_finish(double *u, HaloExchange3D *halo) {
  double t0 = MPI_Wtime();
  const int nx = halo->nx;
  const int ny = halo->ny;
  const int nz = halo->nz;

  // =========================================
  // Wait for communication to complete
  // =========================================

  double tw = MPI_Wtime();

  MPI_Waitall(2 * NUM_FACES, halo->requests, MPI_STATUSES_IGNORE);

  timers.time_halo_wait += MPI_Wtime() - tw;

  // =========================================
  // Unpack X faces
  // =========================================

  int n = 0;

  for (int k = 1; k <= nz; ++k)
    for (int j = 1; j <= ny; ++j) {
      if (neighbors[XMIN] != MPI_PROC_NULL)
        u[IDX(0, j, k)] = halo->recvbuf[XMIN][n];

      if (neighbors[XMAX] != MPI_PROC_NULL)
        u[IDX(nx + 1, j, k)] = halo->recvbuf[XMAX][n];

      ++n;
    }

  // =========================================
  // Unpack Y faces
  // =========================================

  n = 0;

  for (int k = 1; k <= nz; ++k)
    for (int i = 1; i <= nx; ++i) {
      if (neighbors[YMIN] != MPI_PROC_NULL)
        u[IDX(i, 0, k)] = halo->recvbuf[YMIN][n];

      if (neighbors[YMAX] != MPI_PROC_NULL)
        u[IDX(i, ny + 1, k)] = halo->recvbuf[YMAX][n];

      ++n;
    }

  // =========================================
  // Unpack Z faces
  // =========================================

  n = 0;

  for (int j = 1; j <= ny; ++j)
    for (int i = 1; i <= nx; ++i) {
      if (neighbors[ZMIN] != MPI_PROC_NULL)
        u[IDX(i, j, 0)] = halo->recvbuf[ZMIN][n];

      if (neighbors[ZMAX] != MPI_PROC_NULL)
        u[IDX(i, j, nz + 1)] = halo->recvbuf[ZMAX][n];

      ++n;
    }
  timers.time_halo += MPI_Wtime() - t0;
}

void comm_reset_timers(void) { timers = (CommTimers){0}; }

CommTimers comm_get_timers(void) { return timers; }

void comm_transfer(double *u, int nx, int ny, int nz, int transpose) {
  int n[3] = {nx, ny, nz};

  // Maximum number of values exchanged in any direction
  size_t capacity = (size_t)ny * nz;

  size_t cy = ((size_t)nx + 2) * nz;
  size_t cz = ((size_t)nx + 2) * (ny + 2);

  if (cy > capacity)
    capacity = cy;

  if (cz > capacity)
    capacity = cz;

  double *send = malloc(capacity * sizeof(double));
  double *recv = malloc(capacity * sizeof(double));

  if (!send || !recv)
    MPI_Abort(cart_comm, 1);

  for (int step = 0; step < 3; ++step) {
    // Reverse direction order for transpose communication
    int d = transpose ? 2 - step : step;

    int lo[3] = {1, 1, 1};
    int hi[3] = {nx, ny, nz};

    // Include ghost nodes from earlier forward exchanges
    for (int q = 0; q < d; ++q) {
      lo[q] = 0;
      hi[q] = n[q] + 1;
    }

    for (int side = 0; side < 2; ++side) {
      int dest = neighbors[2 * d + side];
      int source = neighbors[2 * d + (1 - side)];

      int owned_send = side == 0 ? 1 : n[d];
      int ghost_send = side == 0 ? 0 : n[d] + 1;

      int owned_recv = side == 0 ? n[d] : 1;
      int ghost_recv = side == 0 ? n[d] + 1 : 0;

      int send_plane = transpose ? ghost_send : owned_send;
      int recv_plane = transpose ? owned_recv : ghost_recv;

      // Pack sending plane
      lo[d] = hi[d] = send_plane;

      int count = 0;

      for (int k = lo[2]; k <= hi[2]; ++k)
        for (int j = lo[1]; j <= hi[1]; ++j)
          for (int i = lo[0]; i <= hi[0]; ++i) {
            size_t l = IDX(i, j, k);

            send[count++] = u[l];

            if (transpose)
              u[l] = 0.0;
          }

      MPI_Sendrecv(send, count, MPI_DOUBLE, dest, 100 + 2 * d + side, recv,
                   count, MPI_DOUBLE, source, 100 + 2 * d + side, cart_comm,
                   MPI_STATUS_IGNORE);

      // Unpack receiving plane
      lo[d] = hi[d] = recv_plane;

      count = 0;

      for (int k = lo[2]; k <= hi[2]; ++k)
        for (int j = lo[1]; j <= hi[1]; ++j)
          for (int i = lo[0]; i <= hi[0]; ++i) {
            size_t l = IDX(i, j, k);

            if (transpose) {
              if (source != MPI_PROC_NULL)
                u[l] += recv[count];
            } else {
              u[l] = source != MPI_PROC_NULL ? recv[count] : 0.0;
            }

            ++count;
          }
    }
  }

  free(send);
  free(recv);
}