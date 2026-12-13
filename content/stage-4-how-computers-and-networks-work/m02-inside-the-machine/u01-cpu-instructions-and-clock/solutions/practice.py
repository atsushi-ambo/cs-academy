def run_cpu(program):
    regs = {"R0": 0, "R1": 0, "R2": 0}
    pc = 0
    while 0 <= pc < len(program):
        instr = program[pc]
        op = instr[0]
        if op == "LOAD":
            regs[instr[1]] = instr[2]
            pc += 1
        elif op == "ADD":
            regs[instr[1]] += regs[instr[2]]
            pc += 1
        elif op == "SUB":
            regs[instr[1]] -= regs[instr[2]]
            pc += 1
        elif op == "JMP":
            pc = instr[1]
        elif op == "JZ":
            pc = instr[2] if regs[instr[1]] == 0 else pc + 1
        elif op == "HALT":
            break
        else:
            raise ValueError(f"Unknown opcode: {op}")
    return regs


def cpu_metrics(counts, cpi_table, ghz):
    total_instructions = sum(counts.values())
    if total_instructions == 0:
        return 0, 0, 0.0
    total_cycles = sum(count * cpi_table[op] for op, count in counts.items())
    return total_instructions, total_cycles, total_cycles / ghz
