"""Hack Assembler (Nand to Tetris - Capstone Project Part B).

Roll No: 2501730002 -> K = 02 -> K mod 3 = 2
Extra feature (K mod 3 == 2): Print a warning if the same label is written twice.

Usage:
    python assembler.py <input.asm> [output.hack]
"""

import sys
from pathlib import Path

PREDEFINED_SYMBOLS = {
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,
    "SCREEN": 16384,
    "KBD": 24576,
    **{f"R{i}": i for i in range(16)},
}

COMP_TABLE = {
    # a = 0
    "0":   "0101010",
    "1":   "0111111",
    "-1":  "0111010",
    "D":   "0001100",
    "A":   "0110000",
    "!D":  "0001101",
    "!A":  "0110001",
    "-D":  "0001111",
    "-A":  "0110011",
    "D+1": "0011111",
    "A+1": "0110111",
    "D-1": "0001110",
    "A-1": "0110010",
    "D+A": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "D|A": "0010101",
    # a = 1
    "M":   "1110000",
    "!M":  "1110001",
    "-M":  "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "D|M": "1010101",
}

DEST_TABLE = {
    "":    "000",
    "M":   "001",
    "D":   "010",
    "MD":  "011",
    "A":   "100",
    "AM":  "101",
    "AD":  "110",
    "AMD": "111",
}

JUMP_TABLE = {
    "":    "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111",
}


def clean_line(raw_line: str) -> str:
    """Remove inline/full-line comments and whitespace."""
    return raw_line.split("//", 1)[0].strip()


def first_pass(raw_lines: list[str]) -> tuple[list[tuple[int, str]], dict[str, int]]:
    """Strip comments/blanks and record label -> ROM address, warning on duplicates."""
    symbol_table = dict(PREDEFINED_SYMBOLS)
    defined_labels: dict[str, int] = {}
    instructions: list[tuple[int, str]] = []
    rom_address = 0

    for line_num, raw_line in enumerate(raw_lines, start=1):
        line = clean_line(raw_line)
        if not line:
            continue

        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1].strip()
            if label in defined_labels:
                print(
                    f"Warning (line {line_num}): label '({label})' is defined more than once "
                    f"(first defined at line {defined_labels[label]}, ROM {symbol_table[label]})."
                )
            else:
                defined_labels[label] = line_num
                symbol_table[label] = rom_address
        else:
            instructions.append((line_num, line))
            rom_address += 1

    return instructions, symbol_table


def translate_c_instruction(line: str) -> str:
    """Translate a Hack C-instruction into a 16-bit binary string."""
    dest = ""
    jump = ""
    rest = line

    if "=" in rest:
        dest, rest = rest.split("=", 1)
    if ";" in rest:
        comp, jump = rest.split(";", 1)
    else:
        comp = rest

    comp = comp.strip()
    dest = dest.strip()
    jump = jump.strip()

    if comp not in COMP_TABLE:
        raise ValueError(f"Unknown comp mnemonic '{comp}' in '{line}'")
    if dest not in DEST_TABLE:
        raise ValueError(f"Unknown dest mnemonic '{dest}' in '{line}'")
    if jump not in JUMP_TABLE:
        raise ValueError(f"Unknown jump mnemonic '{jump}' in '{line}'")

    return f"111{COMP_TABLE[comp]}{DEST_TABLE[dest]}{JUMP_TABLE[jump]}"


def second_pass(
    instructions: list[tuple[int, str]], symbol_table: dict[str, int]
) -> list[str]:
    """Translate cleaned instructions into 16-bit binary machine code."""
    machine_code: list[str] = []
    next_ram_address = 16

    for _, line in instructions:
        if line.startswith("@"):
            symbol = line[1:].strip()
            if symbol.isdigit():
                address = int(symbol)
            else:
                if symbol not in symbol_table:
                    symbol_table[symbol] = next_ram_address
                    next_ram_address += 1
                address = symbol_table[symbol]
            machine_code.append(f"0{address:015b}")
        else:
            machine_code.append(translate_c_instruction(line))

    return machine_code


def assemble(asm_path: Path, hack_path: Path | None = None) -> Path:
    """Assemble an .asm file into a .hack file."""
    raw_lines = asm_path.read_text(encoding="utf-8").splitlines()
    instructions, symbol_table = first_pass(raw_lines)
    binary_lines = second_pass(instructions, symbol_table)

    out_path = hack_path if hack_path is not None else asm_path.with_suffix(".hack")
    out_path.write_text("\n".join(binary_lines) + "\n", encoding="utf-8")
    return out_path


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python assembler.py <input.asm> [output.hack]")
        sys.exit(1)

    asm_path = Path(sys.argv[1])
    hack_path = Path(sys.argv[2]) if len(sys.argv) >= 3 else None
    out_path = assemble(asm_path, hack_path)
    print(f"Assembled {asm_path} -> {out_path}")


if __name__ == "__main__":
    main()
