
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

Las tres banderas se calculan continuamente a partir de A y B, sin importar la operación seleccionada con M y S:

| Pin | Señal | Descripción |
|---|---|---|
| `uio_out[3]` | `COUT_SUM` | Vale 1 cuando A + B genera acarreo. |
| `uio_out[4]` | `BOUT_SUB` | Vale 1 cuando A < B (hay préstamo en la resta). |
| `uio_out[5]` | `ERR_DIV` | Vale 1 cuando `B[1:0] = 00` (división entre cero). |

## How to test

1. Pon el operando A en `ui[3:0]` y el operando B en `ui[7:4]`.
2. Selecciona la operación con `uio[2:0]` (`M`, `S1`, `S0`) según la tabla anterior.
3. Lee el resultado en `uo[7:0]` y las banderas en `uio[5:3]`.

Ejemplo: con `A = 0100` (4), `B = 0001` (1) y `M S1 S0 = 000`, la salida es `00000101` (5). Con `M S1 S0 = 110` (NAND), la salida es `00001111`.

La simulación con cocotb (`test/test.py`) recorre las 16x16 combinaciones de A y B para las 8 operaciones y verifica el resultado y las banderas.

## External hardware

No se requiere hardware externo. Para probarlo en físico basta con interruptores (o un microcontrolador) para las entradas y LEDs para las salidas.
