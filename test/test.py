import cocotb
from cocotb.clock import Clock
from cocotb.triggers import Timer

# Código = {M, S1, S0} en uio_in[2:0]
ADD, SUB, MUL, DIV, AND, OR, NAND, NOR = range(8)
NAMES = ["ADD", "SUB", "MUL", "DIV", "AND", "OR", "NAND", "NOR"]


def expected_y(op, a, b):
    if op == ADD:
        return a + b                                   # 5 bits (incluye carry)
    if op == SUB:
        return ((1 if a < b else 0) << 4) | ((a - b) & 0xF)
    if op == MUL:
        return a * b
    if op == DIV:                                      # solo usa los 2 bits bajos
        a2, b2 = a & 3, b & 3
        if b2 == 0:
            return None                                # división entre cero: solo se revisa ERR_DIV
        return ((a2 % b2) << 4) | (a2 // b2)           # {00, r, 00, q}
    if op == AND:
        return a & b
    if op == OR:
        return a | b
    if op == NAND:
        return ~(a & b) & 0xF
    if op == NOR:
        return ~(a | b) & 0xF


@cocotb.test()
async def test_alu(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="us").start())
    dut.ena.value = 1
    dut.rst_n.value = 0
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    await Timer(20, unit="us")
    dut.rst_n.value = 1
    await Timer(1, unit="us")

    for op in range(8):
        for a in range(16):
            for b in range(16):
                dut.ui_in.value = (b << 4) | a         # A = ui[3:0], B = ui[7:4]
                dut.uio_in.value = op                  # S = uio[1:0], M = uio[2]
                await Timer(1, unit="ns")              # lógica combinacional

                y = int(dut.uo_out.value)
                flags = (int(dut.uio_out.value) >> 3) & 0b111

                exp = expected_y(op, a, b)
                if exp is not None:
                    assert y == exp, f"{NAMES[op]}: A={a} B={b} -> {y:#04x}, esperado {exp:#04x}"

                # Banderas (siempre activas, sin importar la operación seleccionada)
                exp_flags = ((a + b) >> 4) | ((1 if a < b else 0) << 1) | ((1 if (b & 3) == 0 else 0) << 2)
                assert flags == exp_flags, f"Flags A={a} B={b}: {flags:03b}, esperado {exp_flags:03b}"


@cocotb.test()
async def test_division_by_zero(dut):
    dut.ena.value = 1
    dut.rst_n.value = 1
    dut.ui_in.value = (0b0100 << 4) | 0b0011           # B[1:0] = 0, A[1:0] = 3
    dut.uio_in.value = DIV
    await Timer(1, unit="ns")
    assert (int(dut.uio_out.value) >> 5) & 1 == 1, "ERR_DIV debería estar en 1"
