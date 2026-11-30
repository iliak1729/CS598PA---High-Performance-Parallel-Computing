#ifndef GRID_H
#define GRID_H

#include <stdlib.h>

static int grid_idx(int i, int j, int nx) { return j * (nx + 2) + i; }

double *grid_allocate(int nx, int ny);

double grid_exact(double x, double y);

void grid_set_bc(double *u, int nx, int ny, double h, int i_offset,
                 int j_offset, int left, int right, int bottom, int top);

void grid_apply_operator(const double *u, double *Au, int nx, int ny, double h);

double grid_dot(const double *u, const double *v, int nx, int ny);

double grid_rms_error(const double *u, int nx, int ny, double h);

double grid_error_sq(const double *u, int nx, int ny, double h, int i_offset,
                     int j_offset);
#endif