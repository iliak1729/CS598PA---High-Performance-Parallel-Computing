.SILENT:

# Compiler
CC = gcc

# Compiler flags
CFLAGS = -O3 -Wall -Wextra -std=c11

# Libraries
LDLIBS = -lm

# Executable
TARGET = ser_jacobi

# Object files
OBJ = ser_jacobi.o grid.o

# Default target
all: $(TARGET)

# Link executable
$(TARGET): $(OBJ)
	$(CC) $(CFLAGS) $(OBJ) -o $(TARGET) $(LDLIBS)
	printf "\033[1;32mCOMPILATION COMPLETE\033[0m\n"

# Compile source files
ser_jacobi.o: ser_jacobi.c grid.h
	$(CC) $(CFLAGS) -c ser_jacobi.c

grid.o: grid.c grid.h
	$(CC) $(CFLAGS) -c grid.c

# Remove compiled files
clean:
	rm -f $(OBJ) $(TARGET)

.PHONY: all clean