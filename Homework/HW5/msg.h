#ifndef MSG_H
#define MSG_H

#include <mpi.h>

// MPI domain decomposition information
typedef struct {
  // MPI information
  MPI_Comm comm;
  int rank;
  int size;

  // Processor grid dimensions
  int px;
  int py;

  // Processor coordinates
  int coord_x;
  int coord_y;

  // Global grid dimensions
  int nx_global;
  int ny_global;

  // Local grid dimensions
  int nx;
  int ny;

  // Global grid offsets
  int i_offset;
  int j_offset;

  // Neighboring ranks
  int left;
  int right;
  int bottom;
  int top;

} Msg;

// Initialize MPI
void msg_init(int *argc, char ***argv);

// Finalize MPI and release decomposition resources
void msg_finalize(Msg *msg);

// Construct the domain decomposition
void msg_decompose(Msg *msg, int nx_global, int ny_global);

// Perform halo exchanges
void msg_exchange(double *u, const Msg *msg);

// Compute a global sum
double msg_global_sum(double local_value, const Msg *msg);

// Compute a global maximum
double msg_global_max(double local_value, const Msg *msg);

// Synchronize all MPI ranks
void msg_barrier(const Msg *msg);

// Return wall-clock time
double msg_wtime(void);

#endif