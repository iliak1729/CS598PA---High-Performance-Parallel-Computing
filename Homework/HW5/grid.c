#include "grid.h"
#include <math.h>
#include <stdlib.h>

// Allocate memory for the grid
double *grid_allocate(int nx, int ny) {
  return (double *)calloc((nx + 2) * (ny + 2), sizeof(double));
}

// Evaluate exact solution at (x,y)
double grid_exact(double x, double y) { return sin(2.0 * x) * exp(-2.0 * y); }

// Apply Dirichlet boundary conditions
// Set left/right/bottom/top to 1 if you want to apply bc, otherwise 0
// Offsets are used to shift in the x and y directions for the ranks
void grid_set_bc(double *u, int nx, int ny, double h, int i_offset,
                 int j_offset, int left, int right, int bottom, int top) {
  // Bottom boundary
  if (bottom) {
    for (int i = 1; i <= nx; i++) {
      u[grid_idx(i, 0, nx)] = grid_exact((i_offset + i) * h, j_offset * h);
    }
  }

  // Top boundary
  if (top) {
    for (int i = 1; i <= nx; i++) {
      u[grid_idx(i, ny + 1, nx)] =
          grid_exact((i_offset + i) * h, (j_offset + ny + 1) * h);
    }
  }

  // Left boundary
  if (left) {
    for (int j = 1; j <= ny; j++) {
      u[grid_idx(0, j, nx)] = grid_exact(i_offset * h, (j_offset + j) * h);
    }
  }

  // Right boundary
  if (right) {
    for (int j = 1; j <= ny; j++) {
      u[grid_idx(nx + 1, j, nx)] =
          grid_exact((i_offset + nx + 1) * h, (j_offset + j) * h);
    }
  }
}

// Apply the discrete Laplacian to the grid value u =
void grid_apply_operator(const double *u, double *Au, int nx, int ny,
                         double h) {
  double hinv2 = 1.0 / (h * h);
  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      Au[grid_idx(i, j, nx)] =
          hinv2 * (-u[grid_idx(i - 1, j, nx)] - u[grid_idx(i + 1, j, nx)] -
                   u[grid_idx(i, j - 1, nx)] - u[grid_idx(i, j + 1, nx)] +
                   4.0 * u[grid_idx(i, j, nx)]);
    }
  }
}

// Dot product with only interior elements of the grid
double grid_dot(const double *u, const double *v, int nx, int ny) {
  double sum = 0.0;
  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      int k = grid_idx(i, j, nx);
      sum += u[k] * v[k];
    }
  }
  return sum;
}

// Compute the RMS error of the grad value against hte exact solution
double grid_rms_error(const double *u, int nx, int ny, double h) {
  double sum = 0.0;
  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      double x = i * h;
      double y = j * h;
      int k = grid_idx(i, j, nx);
      double diff = u[k] - grid_exact(x, y);
      sum += diff * diff;
    }
  }
  return sqrt(sum / ((double)(nx * ny)));
}

// Compute the local sum of squared errors
double grid_error_sq(const double *u, int nx, int ny, double h, int i_offset,
                     int j_offset) {
  double sum = 0.0;

  for (int j = 1; j <= ny; ++j) {
    for (int i = 1; i <= nx; ++i) {
      double x = (i_offset + i) * h;
      double y = (j_offset + j) * h;

      int k = grid_idx(i, j, nx);

      double diff = u[k] - grid_exact(x, y);

      sum += diff * diff;
    }
  }

  return sum;
}