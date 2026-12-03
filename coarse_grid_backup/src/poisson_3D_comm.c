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
  double t0 = comm_wtime();

  halo->time_setup = 0.0;
  halo->time_exchange = 0.0;
  halo->time_wait = 0.0;
  halo->time_cleanup = 0.0;

  halo->exchange_calls = 0;

  // Preserve existing fine-grid timing behavior
  halo->track_global = 1;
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

  halo->time_setup += comm_wtime() - t0;
}

void comm_exchange_free(HaloExchange3D *halo) {
  double t0 = comm_wtime();
  for (int d = 0; d < NUM_FACES; ++d) {
    free(halo->sendbuf[d]);
    free(halo->recvbuf[d]);

    halo->sendbuf[d] = NULL;
    halo->recvbuf[d] = NULL;
  }
  halo->time_cleanup += comm_wtime() - t0;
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
  double elapsed = comm_wtime() - t0;

  // Instance-specific timing
  halo->time_exchange += elapsed;
  halo->exchange_calls++;

  // Existing fine-grid timing
  if (halo->track_global) {
    timers.time_halo += elapsed;
    timers.halo_calls++;
  }
}

void comm_exchange_finish(double *u, HaloExchange3D *halo) {
  double t0 = MPI_Wtime();
  const int nx = halo->nx;
  const int ny = halo->ny;
  const int nz = halo->nz;

  // =========================================
  // Wait for communication to complete
  // =========================================

  double tw = comm_wtime();

  MPI_Waitall(2 * NUM_FACES, halo->requests, MPI_STATUSES_IGNORE);

  double wait_elapsed = comm_wtime() - tw;

  // Instance-specific waiting time
  halo->time_wait += wait_elapsed;

  // Existing fine-grid waiting time
  if (halo->track_global) {
    timers.time_halo_wait += wait_elapsed;
  }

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
  double elapsed = comm_wtime() - t0;

  // Instance-specific timing
  halo->time_exchange += elapsed;

  // Existing fine-grid timing
  if (halo->track_global) {
    timers.time_halo += elapsed;
  }
}

void comm_reset_timers(void) { timers = (CommTimers){0}; }

CommTimers comm_get_timers(void) { return timers; }

void comm_exchange_reset_timers(HaloExchange3D *halo) {
  halo->time_exchange = 0.0;
  halo->time_wait = 0.0;
  halo->exchange_calls = 0;
}

int comm_full_setup(FullHalo3D *halo, int nx, int ny, int nz) {
  double t0 = comm_wtime();

  *halo = (FullHalo3D){0};

  halo->nx = nx;
  halo->ny = ny;
  halo->nz = nz;

  size_t counts[3] = {(size_t)ny * nz, ((size_t)nx + 2) * nz,
                      ((size_t)nx + 2) * ((size_t)ny + 2)};

  for (int d = 0; d < 3; ++d) {
    if (counts[d] > INT_MAX)
      return -1;

    halo->counts[d] = (int)counts[d];

    if (halo->counts[d] > halo->capacity)
      halo->capacity = halo->counts[d];
  }

  int status = 0;

  for (int side = 0; side < 2; ++side) {
    halo->sendbuf[side] = malloc((size_t)halo->capacity * sizeof(double));

    halo->recvbuf[side] = malloc((size_t)halo->capacity * sizeof(double));

    if (!halo->sendbuf[side] || !halo->recvbuf[side]) {
      status = -1;
    }
  }

  halo->time_setup += comm_wtime() - t0;

  return status;
}

void comm_full_free(FullHalo3D *halo) {
  double t0 = comm_wtime();

  for (int side = 0; side < 2; ++side) {
    free(halo->sendbuf[side]);
    free(halo->recvbuf[side]);

    halo->sendbuf[side] = NULL;
    halo->recvbuf[side] = NULL;
  }

  halo->capacity = 0;

  halo->time_cleanup += comm_wtime() - t0;
}

void comm_full_reset_timers(FullHalo3D *halo) {
  // Forward communication
  halo->time_exchange = 0.0;
  halo->time_wait = 0.0;

  halo->exchange_calls = 0;
  halo->wait_calls = 0;

  // Additive reverse communication
  halo->time_additive = 0.0;
  halo->time_additive_wait = 0.0;

  halo->additive_calls = 0;
  halo->additive_wait_calls = 0;
}

static void full_pack_plane(const double *u, double *buf,
                            const FullHalo3D *halo, int d, int plane) {
  const int nx = halo->nx;
  const int ny = halo->ny;

  const int n[3] = {halo->nx, halo->ny, halo->nz};

  int lo[3] = {1, 1, 1};
  int hi[3] = {n[0], n[1], n[2]};

  // Include previously communicated ghost nodes
  for (int a = 0; a < d; ++a) {
    lo[a] = 0;
    hi[a] = n[a] + 1;
  }

  // Select nodal plane
  lo[d] = plane;
  hi[d] = plane;

  size_t l = 0;

  for (int k = lo[2]; k <= hi[2]; ++k)
    for (int j = lo[1]; j <= hi[1]; ++j)
      for (int i = lo[0]; i <= hi[0]; ++i) {
        buf[l++] = u[IDX(i, j, k)];
      }
}

static void full_unpack_plane(double *u, const double *buf,
                              const FullHalo3D *halo, int d, int plane,
                              int neighbor) {
  const int nx = halo->nx;
  const int ny = halo->ny;

  const int n[3] = {halo->nx, halo->ny, halo->nz};

  int lo[3] = {1, 1, 1};
  int hi[3] = {n[0], n[1], n[2]};

  // Include previously communicated ghost nodes
  for (int a = 0; a < d; ++a) {
    lo[a] = 0;
    hi[a] = n[a] + 1;
  }

  lo[d] = plane;
  hi[d] = plane;

  size_t l = 0;

  for (int k = lo[2]; k <= hi[2]; ++k)
    for (int j = lo[1]; j <= hi[1]; ++j)
      for (int i = lo[0]; i <= hi[0]; ++i) {
        u[IDX(i, j, k)] = neighbor == MPI_PROC_NULL ? 0.0 : buf[l];

        ++l;
      }
}

static void full_add_plane(double *u, const double *buf, const FullHalo3D *halo,
                           int d, int plane, int neighbor) {
  // No contributions from outside the physical domain
  if (neighbor == MPI_PROC_NULL)
    return;

  const int nx = halo->nx;
  const int ny = halo->ny;

  const int n[3] = {halo->nx, halo->ny, halo->nz};

  int lo[3] = {1, 1, 1};
  int hi[3] = {n[0], n[1], n[2]};

  // Include transverse ghost nodes
  for (int a = 0; a < d; ++a) {
    lo[a] = 0;
    hi[a] = n[a] + 1;
  }

  lo[d] = plane;
  hi[d] = plane;

  size_t l = 0;

  for (int k = lo[2]; k <= hi[2]; ++k)
    for (int j = lo[1]; j <= hi[1]; ++j)
      for (int i = lo[0]; i <= hi[0]; ++i) {
        u[IDX(i, j, k)] += buf[l++];
      }
}

static void full_clear_plane(double *u, const FullHalo3D *halo, int d,
                             int plane) {
  const int nx = halo->nx;
  const int ny = halo->ny;

  const int n[3] = {halo->nx, halo->ny, halo->nz};

  int lo[3] = {1, 1, 1};
  int hi[3] = {n[0], n[1], n[2]};

  // Include transverse ghost nodes
  for (int a = 0; a < d; ++a) {
    lo[a] = 0;
    hi[a] = n[a] + 1;
  }

  // Select nodal plane
  lo[d] = plane;
  hi[d] = plane;

  // Clear ghost-node contributions
  for (int k = lo[2]; k <= hi[2]; ++k)
    for (int j = lo[1]; j <= hi[1]; ++j)
      for (int i = lo[0]; i <= hi[0]; ++i) {
        u[IDX(i, j, k)] = 0.0;
      }
}

void comm_exchange_full(double *u, FullHalo3D *halo) {
  double t0 = comm_wtime();

  const int n[3] = {halo->nx, halo->ny, halo->nz};

  const int face[3][2] = {{XMIN, XMAX}, {YMIN, YMAX}, {ZMIN, ZMAX}};

  // Sequential communication in x, y, and z
  for (int d = 0; d < 3; ++d) {
    MPI_Request requests[4];

    int count = halo->counts[d];

    int minus = neighbors[face[d][0]];
    int plus = neighbors[face[d][1]];

    int tag_minus = 100 + 2 * d;
    int tag_plus = 101 + 2 * d;

    // ====================================================
    // Post receives
    // ====================================================

    MPI_Irecv(halo->recvbuf[0], count, MPI_DOUBLE, minus, tag_plus, cart_comm,
              &requests[0]);

    MPI_Irecv(halo->recvbuf[1], count, MPI_DOUBLE, plus, tag_minus, cart_comm,
              &requests[1]);

    // ====================================================
    // Pack owned nodal planes
    // ====================================================

    full_pack_plane(u, halo->sendbuf[0], halo, d, 1);

    full_pack_plane(u, halo->sendbuf[1], halo, d, n[d]);

    // ====================================================
    // Post sends
    // ====================================================

    MPI_Isend(halo->sendbuf[0], count, MPI_DOUBLE, minus, tag_minus, cart_comm,
              &requests[2]);

    MPI_Isend(halo->sendbuf[1], count, MPI_DOUBLE, plus, tag_plus, cart_comm,
              &requests[3]);

    // ====================================================
    // Complete directional communication
    // ====================================================

    double tw = comm_wtime();

    MPI_Waitall(4, requests, MPI_STATUSES_IGNORE);

    halo->time_wait += comm_wtime() - tw;
    halo->wait_calls++;

    // ====================================================
    // Unpack ghost nodal planes
    // ====================================================

    full_unpack_plane(u, halo->recvbuf[0], halo, d, 0, minus);

    full_unpack_plane(u, halo->recvbuf[1], halo, d, n[d] + 1, plus);
  }

  halo->time_exchange += comm_wtime() - t0;
  halo->exchange_calls++;
}

void comm_exchange_additive(double *u, FullHalo3D *halo) {
  double t0 = comm_wtime();

  const int n[3] = {halo->nx, halo->ny, halo->nz};

  const int face[3][2] = {{XMIN, XMAX}, {YMIN, YMAX}, {ZMIN, ZMAX}};

  // Reverse directional communication: z, y, x
  for (int d = 2; d >= 0; --d) {
    MPI_Request requests[4];

    const int count = halo->counts[d];

    const int minus = neighbors[face[d][0]];
    const int plus = neighbors[face[d][1]];

    // Separate tags for reverse communication
    const int tag_minus = 200 + 2 * d;
    const int tag_plus = 201 + 2 * d;

    // ====================================================
    // Post receives
    // ====================================================

    MPI_Irecv(halo->recvbuf[0], count, MPI_DOUBLE, minus, tag_plus, cart_comm,
              &requests[0]);

    MPI_Irecv(halo->recvbuf[1], count, MPI_DOUBLE, plus, tag_minus, cart_comm,
              &requests[1]);

    // ====================================================
    // Pack ghost-node contributions
    // ====================================================

    full_pack_plane(u, halo->sendbuf[0], halo, d, 0);

    full_pack_plane(u, halo->sendbuf[1], halo, d, n[d] + 1);

    // Clear transferred ghost contributions
    full_clear_plane(u, halo, d, 0);
    full_clear_plane(u, halo, d, n[d] + 1);

    // ====================================================
    // Post sends
    // ====================================================

    MPI_Isend(halo->sendbuf[0], count, MPI_DOUBLE, minus, tag_minus, cart_comm,
              &requests[2]);

    MPI_Isend(halo->sendbuf[1], count, MPI_DOUBLE, plus, tag_plus, cart_comm,
              &requests[3]);

    // ====================================================
    // Complete directional communication
    // ====================================================

    double tw = comm_wtime();

    MPI_Waitall(4, requests, MPI_STATUSES_IGNORE);

    halo->time_additive_wait += comm_wtime() - tw;
    halo->additive_wait_calls++;

    // ====================================================
    // Accumulate received contributions
    // ====================================================

    full_add_plane(u, halo->recvbuf[0], halo, d, 1, minus);

    full_add_plane(u, halo->recvbuf[1], halo, d, n[d], plus);
  }

  halo->time_additive += comm_wtime() - t0;
  halo->additive_calls++;
}