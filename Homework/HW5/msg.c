#include "msg.h"
#include "grid.h"
#include <stdio.h>
#include <stdlib.h>
// Initialize MPI
void msg_init(int *argc, char ***argv) { MPI_Init(argc, argv); }

// Finalize MPI and release decomposition resources
void msg_finalize(Msg *msg) {
  MPI_Comm_free(&msg->comm);
  MPI_Finalize();
}

// Construct the domain decomposition
void msg_decompose(Msg *msg, int nx_global, int ny_global) {

  // Initialize communication timers and counters
  msg_reset_timers(msg);
  // Store global grid dimensions
  msg->nx_global = nx_global;
  msg->ny_global = ny_global;

  // Get number of MPI ranks
  MPI_Comm_size(MPI_COMM_WORLD, &msg->size);

  // Determine processor grid dimensions
  int dims[2] = {0, 0};
  MPI_Dims_create(msg->size, 2, dims);

  msg->px = dims[0];
  msg->py = dims[1];

  // Check that every rank has at least one interior point
  if (nx_global < msg->px || ny_global < msg->py) {
    fprintf(stderr, "Too many MPI ranks for the grid size.\n");
    MPI_Abort(MPI_COMM_WORLD, 1);
  }

  // Create a nonperiodic Cartesian communicator
  int periods[2] = {0, 0};
  int reorder = 0;

  MPI_Cart_create(MPI_COMM_WORLD, 2, dims, periods, reorder, &msg->comm);

  // Get rank in Cartesian communicator
  MPI_Comm_rank(msg->comm, &msg->rank);

  // Get processor coordinates
  int coords[2];

  MPI_Cart_coords(msg->comm, msg->rank, 2, coords);

  msg->coord_x = coords[0];
  msg->coord_y = coords[1];

  // Determine neighboring ranks
  MPI_Cart_shift(msg->comm, 0, 1, &msg->left, &msg->right);
  MPI_Cart_shift(msg->comm, 1, 1, &msg->bottom, &msg->top);

  // Compute local grid dimensions
  int nx_base = nx_global / msg->px;
  int ny_base = ny_global / msg->py;

  int nx_rem = nx_global % msg->px;
  int ny_rem = ny_global % msg->py;

  msg->nx = nx_base;
  msg->ny = ny_base;

  // Distribute remaining grid points
  if (msg->coord_x < nx_rem) {
    msg->nx++;
  }

  if (msg->coord_y < ny_rem) {
    msg->ny++;
  }

  // Compute global grid offsets
  msg->i_offset = msg->coord_x * nx_base;
  msg->j_offset = msg->coord_y * ny_base;

  if (msg->coord_x < nx_rem) {
    msg->i_offset += msg->coord_x;
  } else {
    msg->i_offset += nx_rem;
  }

  if (msg->coord_y < ny_rem) {
    msg->j_offset += msg->coord_y;
  } else {
    msg->j_offset += ny_rem;
  }
}

// Perform halo exchanges
void msg_exchange(double *u, Msg *msg) {

  // Start halo exchange timer
  double t_start = MPI_Wtime();

  // Local grid dimensions
  int nx = msg->nx;
  int ny = msg->ny;

  // Communication directions
  enum { XMIN, XMAX, YMIN, YMAX };

  // Number of elements communicated in each direction
  int counts[4] = {
      ny, // XMIN
      ny, // XMAX
      nx, // YMIN
      nx  // YMAX
  };

  // Neighboring ranks
  int neighbors[4] = {msg->left, msg->right, msg->bottom, msg->top};

  // Opposite communication directions
  int opposite[4] = {XMAX, XMIN, YMAX, YMIN};

  // Communication buffers
  double *sendbuf[4];
  double *recvbuf[4];

  MPI_Request requests[8];

  // ==========================================================
  // Allocate communication buffers
  // ==========================================================

  for (int d = 0; d < 4; ++d) {

    sendbuf[d] = malloc(counts[d] * sizeof(double));
    recvbuf[d] = malloc(counts[d] * sizeof(double));

    if (!sendbuf[d] || !recvbuf[d]) {
      fprintf(stderr, "Rank %d: Halo allocation failed.\n", msg->rank);

      MPI_Abort(msg->comm, EXIT_FAILURE);
    }
  }

  // ==========================================================
  // Post all nonblocking receives
  // ==========================================================

  int req = 0;

  for (int d = 0; d < 4; ++d) {

    MPI_Irecv(recvbuf[d], counts[d], MPI_DOUBLE, neighbors[d], d, msg->comm,
              &requests[req]);
    req++;
  }

  // ==========================================================
  // Pack X-direction send buffers
  // ==========================================================

  for (int j = 1; j <= ny; ++j) {

    sendbuf[XMIN][j - 1] = u[grid_idx(1, j, nx)];

    sendbuf[XMAX][j - 1] = u[grid_idx(nx, j, nx)];
  }

  // ==========================================================
  // Pack Y-direction send buffers
  // ==========================================================

  for (int i = 1; i <= nx; ++i) {

    sendbuf[YMIN][i - 1] = u[grid_idx(i, 1, nx)];

    sendbuf[YMAX][i - 1] = u[grid_idx(i, ny, nx)];
  }

  // ==========================================================
  // Post all nonblocking sends
  // ==========================================================

  for (int d = 0; d < 4; ++d) {

    MPI_Isend(sendbuf[d], counts[d], MPI_DOUBLE, neighbors[d], opposite[d],
              msg->comm, &requests[req]);
    req++;
  }

  // ==========================================================
  // Wait for all communication to complete
  // ==========================================================

  MPI_Waitall(req, requests, MPI_STATUSES_IGNORE);

  // ==========================================================
  // Unpack X-direction receive buffers
  // ==========================================================

  for (int j = 1; j <= ny; ++j) {

    if (neighbors[XMIN] != MPI_PROC_NULL) {
      u[grid_idx(0, j, nx)] = recvbuf[XMIN][j - 1];
    }

    if (neighbors[XMAX] != MPI_PROC_NULL) {
      u[grid_idx(nx + 1, j, nx)] = recvbuf[XMAX][j - 1];
    }
  }

  // ==========================================================
  // Unpack Y-direction receive buffers
  // ==========================================================

  for (int i = 1; i <= nx; ++i) {

    if (neighbors[YMIN] != MPI_PROC_NULL) {
      u[grid_idx(i, 0, nx)] = recvbuf[YMIN][i - 1];
    }

    if (neighbors[YMAX] != MPI_PROC_NULL) {
      u[grid_idx(i, ny + 1, nx)] = recvbuf[YMAX][i - 1];
    }
  }

  // ==========================================================
  // Free communication buffers
  // ==========================================================

  for (int d = 0; d < 4; ++d) {

    free(sendbuf[d]);
    free(recvbuf[d]);
  }

  // Accumulate halo exchange time
  msg->time_halo += MPI_Wtime() - t_start;

  // Increment halo exchange counter
  msg->halo_calls++;
}

// Compute a global sum
double msg_global_sum(double local_value, Msg *msg) {

  double global_value;

  // Start timer
  double t_start = MPI_Wtime();

  MPI_Allreduce(&local_value, &global_value, 1, MPI_DOUBLE, MPI_SUM, msg->comm);

  // Accumulate time and increment counter
  msg->time_sum += MPI_Wtime() - t_start;
  msg->sum_calls++;

  return global_value;
}

// Compute a global maximum
double msg_global_max(double local_value, Msg *msg) {

  double global_value;

  // Start timer
  double t_start = MPI_Wtime();

  MPI_Allreduce(&local_value, &global_value, 1, MPI_DOUBLE, MPI_MAX, msg->comm);

  // Accumulate time and increment counter
  msg->time_max += MPI_Wtime() - t_start;
  msg->max_calls++;

  return global_value;
}

// Reset communication timers and counters
void msg_reset_timers(Msg *msg) {

  // Reset timers
  msg->time_halo = 0.0;
  msg->time_sum = 0.0;
  msg->time_max = 0.0;

  // Reset counters
  msg->halo_calls = 0;
  msg->sum_calls = 0;
  msg->max_calls = 0;
}

// Synchronize all MPI ranks
void msg_barrier(const Msg *msg) { MPI_Barrier(msg->comm); }

// Return wall-clock time
double msg_wtime(void) { return MPI_Wtime(); }