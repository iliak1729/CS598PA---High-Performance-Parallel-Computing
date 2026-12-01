.SILENT:

# Compilers
CC = gcc
MPICC = mpicc

# Compiler flags
CFLAGS = -O3 -Wall -Wextra -std=c11

# Libraries
LDLIBS = -lm

# Executables
TARGETS = ser_jacobi par_jacobi par_jpcg

# Object files
SER_OBJ = ser_jacobi.o grid.o
PAR_OBJ = par_jacobi.o grid.o msg.o
JPCG_OBJ = par_jpcg.o grid.o msg.o

# Default target
all: $(TARGETS)

# Link serial Jacobi executable
ser_jacobi: $(SER_OBJ)
	$(CC) $(CFLAGS) $(SER_OBJ) -o ser_jacobi $(LDLIBS)
	printf "\033[1;32mSERIAL JACOBI COMPILATION COMPLETE\033[0m\n"

# Link parallel Jacobi executable
par_jacobi: $(PAR_OBJ)
	$(MPICC) $(CFLAGS) $(PAR_OBJ) -o par_jacobi $(LDLIBS)
	printf "\033[1;32mPARALLEL JACOBI COMPILATION COMPLETE\033[0m\n"

# Link parallel JPCG executable
par_jpcg: $(JPCG_OBJ)
	$(MPICC) $(CFLAGS) $(JPCG_OBJ) -o par_jpcg $(LDLIBS)
	printf "\033[1;32mPARALLEL JPCG COMPILATION COMPLETE\033[0m\n"

# Compile serial Jacobi
ser_jacobi.o: ser_jacobi.c grid.h
	$(CC) $(CFLAGS) -c ser_jacobi.c

# Compile parallel Jacobi
par_jacobi.o: par_jacobi.c grid.h msg.h
	$(MPICC) $(CFLAGS) -c par_jacobi.c

# Compile parallel JPCG
par_jpcg.o: par_jpcg.c grid.h msg.h
	$(MPICC) $(CFLAGS) -c par_jpcg.c

# Compile grid functions
grid.o: grid.c grid.h
	$(CC) $(CFLAGS) -c grid.c

# Compile MPI functions
msg.o: msg.c msg.h grid.h
	$(MPICC) $(CFLAGS) -c msg.c

# Remove compiled files
clean:
	rm -f $(SER_OBJ) $(PAR_OBJ) $(JPCG_OBJ) $(TARGETS)

.PHONY: all clean