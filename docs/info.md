
## How it works

Este proyecto implementa una **Unidad Aritmético-Lógica (ALU) combinacional y modular de 4/8 bits** en Verilog HDL, cuyo módulo principal es `tt_um_alu_top`.

La arquitectura ejecuta en paralelo cuatro operaciones aritméticas y cuatro operaciones lógicas sobre dos operandos de entrada de 4 bits:

- **Operando A:** `ui_in[3:0]`
- **Operando B:** `ui_in[7:4]`

La selección de las operaciones se realiza mediante un árbol jerárquico de multiplexores 2 a 1, implementado en el módulo `mux_alu_8bit`.

### Modo aritmético (M = uio_in[2] = 0)

El selector `S = uio_in[1:0]` determina la operación:

| Selector S | Operación | Descripción |
|:---:|---|---|
| `00` | Suma | Suma de 4 bits (A + B), implementada mediante sumadores completos. El acarreo de salida (`COUT_SUM`) está disponible en `uio_out[3]`. |
| `01` | Resta | Resta de 4 bits (A - B), implementada mediante restadores completos. El préstamo de salida (`BOUT_SUB`) está disponible en `uio_out[4]`. |
| `10` | Multiplicación | Multiplicación sin signo de 4 × 4 bits, utilizando sumas parciales y sumadores completos. El producto completo de 8 bits se obtiene en `uo_out[7:0]`. |
| `11` | División | División entera de 2 bits (`A[1:0] / B[1:0]`), implementada mediante celdas CAS (Controlled Adder-Subtractor). El cociente se obtiene en `uo_out[1:0]`, el residuo en `uo_out[5:4]` y la bandera de división entre cero (`ERR_DIV`) en `uio_out[5]`. |

### Modo lógico (M = uio_in[2] = 1)

El selector `S = uio_in[1:0]` determina la operación lógica:

| Selector S | Operación | Descripción |
|:---:|---|---|
| `00` | AND | Operación lógica AND bit a bit entre A y B. |
| `01` | OR | Operación lógica OR bit a bit entre A y B. |
| `10` | NAND | Complemento de la operación AND bit a bit. |
| `11` | NOR | Complemento de la operación OR bit a bit. |

Todas las operaciones se calculan en paralelo y el multiplexor estructural selecciona cuál de los resultados se envía al bus de salida de 8 bits (`uo_out[7:0]`).

### Banderas de estado

El diseño proporciona tres banderas de estado mediante los pines bidireccionales configurados como salidas:

| Pin | Señal | Descripción |
|---|---|---|
| `uio_out[3]` | `COUT_SUM` | Acarreo de salida de la suma. |
| `uio_out[4]` | `BOUT_SUB` | Préstamo de salida de la resta. |
| `uio_out[5]` | `ERR_DIV` | Indicador de división entre cero. |
