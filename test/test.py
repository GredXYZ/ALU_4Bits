import cocotb
from cocotb.clock import Clock
from cocotb.triggers import Timer

# TODO: ajustar el código (M,S1,S0) de cada operación según tu project.v
OPS = {
    "ADD":  0b000,
    "SUB":  0b001,
    "MUL":  0b010,
    "DIV":  0b011,
    "AND":  0b100,
    "OR":   0b101,
    "NAND": 0b110,
    "NOR":  0b111,
}

def expected(op, a, b):
    if op == "ADD":  return (a + b) & 0xFF
    if op == "SUB":  return (a - b) & 0xFF   # revisar cómo defines el resultado cuando A<B
    if op == "MUL":  return (a * b) & 0xFF
    if op == "DIV":  return (a // b) & 0xFF if b != 0 else None
    if op == "AND":  return a & b
    if op == "OR":   return a | b
    if op == "NAND": return (~(a & b)) & 0xF
    if op == "NOR":  return (~(a | b)) & 0xF

@cocotb.test()
async def test_alu(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="us").start())
    dut.ena.value = 1
    dut.rst_n.value = 0
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    await Timer(20, unit="us")
    dut.rst_n.value = 1

    for op, code in OPS.items():
        for a in range(16):
            for b in range(16):
                exp = expected(op, a, b)
                if exp is None:      # división entre cero: lo revisas con ERR_DIV
                    continue
                dut.ui_in.value = (b << 4) | a
                dut.uio_in.value = code
                await Timer(1, unit="us")   # lógica combinacional: solo hay que esperar
                got = int(dut.uo_out.value)
                assert got == exp, f"{op}: A={a} B={b} -> {got}, esperado {exp}"
