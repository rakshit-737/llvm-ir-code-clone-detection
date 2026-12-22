# Sample C Programs (`c_programs/`)

This directory contains the eight independent, valid C11 source files specified by **BCSE307L – Digital Assignment 1 (DA1)**. Each program includes a dedicated core computation function and a standalone `main()` driver that exercises the function and prints the result via `printf`.

## Program Inventory

| Program ID | Source File | Core Function | Operation | Clone Taxonomy Role | Sample Output |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P1** | `P1_addition.c` | `add_numbers(int, int)` | Addition (`+`) | Reference (Baseline) | `Sum = 24` |
| **P2** | `P2_addition.c` | `add_numbers(int, int)` | Addition (`+`) | **Type-1 Clone of P1** (formatting, spacing, Allman braces, comments) | `Sum = 24` |
| **P3** | `P3_multiplication.c` | `multiply_values(int, int)` | Multiplication (`*`) | Reference (Baseline) | `Product = 63` |
| **P4** | `P4_multiplication.c` | `compute_product(int, int)` | Multiplication (`*`) | **Type-2 Clone of P3** (renamed identifiers, commutative operand order, split declaration/assignment, different constants in `main`) | `Result = 60` |
| **P5** | `P5_subtraction.c` | `subtract_values(int, int)` | Subtraction (`-`) | Reference (Baseline) | `Difference = 14` |
| **P6** | `P6_subtraction.c` | `find_difference(int, int)` | Subtraction (`-`) | **Type-2 Clone of P5** (renamed identifiers, explicit zero-initialization before assignment, different constants in `main`) | `Output = 23` |
| **P7** | `P7_maximum.c` | `find_maximum(int, int)` | Maximum (`>`) | Reference (Baseline — `if-else` diamond CFG) | `Maximum = 32` |
| **P8** | `P8_maximum.c` | `get_larger(int, int)` | Maximum (`>`) | **Type-3 Clone of P7** (initialize-then-update single-`if` triangle CFG, renamed identifiers, different constants in `main`) | `Largest = 45` |

## Labelled Program Pairs (DA1 Specification)

### Positive Pairs (`label = 1` — Clones)
- **P1–P2**: Addition (Type-1 clone: formatting/comment/whitespace variations only).
- **P3–P4**: Multiplication (Type-2 clone: renamed variables/function + formatting + commutative order).
- **P5–P6**: Subtraction (Type-2 clone: renamed variables/function + zero-initialization).
- **P7–P8**: Maximum functionality (Type-3 clone: distinct control-flow structures computing `max(a, b)`).

### Negative Pairs (`label = 0` — Non-Clones)
- **P1–P3**: Addition vs. Multiplication (different arithmetic operations).
- **P1–P5**: Addition vs. Subtraction (different arithmetic operations).
- **P3–P7**: Multiplication vs. Maximum (arithmetic vs. conditional comparison).
- **P5–P8**: Subtraction vs. Maximum (arithmetic vs. conditional comparison).

## Compiling and Running Manually

```bash
# Example for P7 using Clang
clang -std=c11 -Wall -Wextra P7_maximum.c -o P7_maximum && ./P7_maximum

# Emit LLVM textual IR (-O0) for P7
clang -std=c11 -S -emit-llvm -O0 -Xclang -disable-O0-optnone -fno-discard-value-names P7_maximum.c -o ../llvm_ir/P7_maximum.ll
```

*(Note: Keep the `c_programs/` directory limited to these eight primary benchmark files. Supplementary synthetic benchmark programs are kept separately in `../experiments/extended_c_programs/`.)*
