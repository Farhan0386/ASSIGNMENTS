"""
Hack Assembler for Nand to Tetris Capstone Project
Roll No: 2501730002 (K = 2, K mod 3 = 2)

Usage:
    python assembler.py <file.asm> [output.hack]

Features:
- Two-pass assembler for Hack assembly (.asm -> .hack).
- Pass 1: Strips comments and whitespace, resolves labels (LABEL) and maps them to ROM addresses.
- K mod 3 = 2 Feature: Prints a warning if a duplicate label is declared in Pass 1.
- Pass 2: Resolves predefined symbols, dynamic variables starting at RAM address 16, and encodes A- and C-instructions into 16-bit binary string representations.
"""

import sys
import os

K = 2  # Roll No: 2501730002, K = 2, K mod 3 = 2

PREDEFINED_SYMBOLS = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "R0": 0, "R1": 1, "R2": 2, "R3": 3, "R4": 4, "R5": 5, "R6": 6, "R7": 7,
    "R8": 8, "R9": 9, "R10": 10, "R11": 11, "R12": 12, "R13": 13, "R14": 14, "R15": 15,
    "SCREEN": 16384, "KBD": 24576
}

COMP_TABLE = {
    "0":   "0101010", "1":   "0111111", "-1":  "0111010",
    "D":   "0001100", "A":   "0110000", "!D":  "0001101",
    "!A":  "0110001", "-D":  "0001111", "-A":  "0110011",
    "D+1": "0011111", "A+1": "0110111", "D-1": "0001110",
    "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M":   "1110000", "!M":  "1110001", "-M":  "1110011",
    "M+1": "1110111", "M-1": "1110010", "D+M": "1000010",
    "D-M": "1010011", "M-D": "1000111", "D&M": "1000000",
    "D|M": "1010101"
}

DEST_TABLE = {
    "":    "000", "M":   "001", "D":   "010", "MD":  "011",
    "A":   "100", "AM":  "101", "AD":  "110", "AMD": "111"
}

JUMP_TABLE = {
    "":    "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"
}


def clean_line(raw_line):
    """Strip comments and surrounding whitespace."""
    return raw_line.split("//")[0].strip()


def assemble(asm_path, output_path=None, k_val=K):
    """Assembles an .asm file to a .hack binary file."""
    if not os.path.exists(asm_path):
        print(f"Error: File '{asm_path}' not found.")
        return False

    with open(asm_path, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()

    symbol_table = dict(PREDEFINED_SYMBOLS)
    cleaned_instructions = []  # Stores tuple of (line_number, clean_instruction_text)
    rom_address = 0
    mode = k_val % 3

    # PASS 1: Clean lines, register labels, and count ROM instructions
    for line_num, raw in enumerate(raw_lines, start=1):
        line = clean_line(raw)
        if not line:
            continue

        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1].strip()
            if label in symbol_table:
                if mode == 2:
                    print(f"Warning: duplicate label ({label}) at source line {line_num}")
                continue
            symbol_table[label] = rom_address
        else:
            cleaned_instructions.append((line_num, line))
            rom_address += 1

    # PASS 2: Symbol resolution and instruction translation
    next_var_addr = 16
    binary_lines = []
    has_errors = False

    for line_num, inst in cleaned_instructions:
        # A-Instruction: @value or @symbol
        if inst.startswith("@"):
            symbol = inst[1:].strip()
            if not symbol:
                print(f"Error at line {line_num}: empty A-instruction '{inst}'")
                has_errors = True
                continue

            if symbol.isdigit():
                addr = int(symbol)
            else:
                if symbol not in symbol_table:
                    symbol_table[symbol] = next_var_addr
                    next_var_addr += 1
                addr = symbol_table[symbol]

            if addr < 0 or addr > 32767:
                print(f"Error at line {line_num}: address out of range ({addr})")
                has_errors = True
                continue

            binary_lines.append(f"0{addr:015b}")

        # C-Instruction: [dest=]comp[;jump]
        else:
            dest_part = ""
            jump_part = ""
            comp_part = inst

            if "=" in comp_part:
                parts = comp_part.split("=")
                dest_part, comp_part = parts[0].strip(), parts[1].strip()

            if ";" in comp_part:
                parts = comp_part.split(";")
                comp_part, jump_part = parts[0].strip(), parts[1].strip()

            if comp_part not in COMP_TABLE or dest_part not in DEST_TABLE or jump_part not in JUMP_TABLE:
                print(f"Error at line {line_num}: invalid C-instruction '{inst}'")
                has_errors = True
                continue

            c_bits = COMP_TABLE[comp_part]
            d_bits = DEST_TABLE[dest_part]
            j_bits = JUMP_TABLE[jump_part]
            binary_lines.append(f"111{c_bits}{d_bits}{j_bits}")

    if has_errors:
        print("Assembly failed due to errors.")
        return False

    if not output_path:
        output_path = os.path.splitext(asm_path)[0] + ".hack"

    with open(output_path, "w", encoding="utf-8") as out_f:
        out_f.write("\n".join(binary_lines) + ("\n" if binary_lines else ""))

    print(f"Successfully assembled '{asm_path}' -> '{output_path}' ({len(binary_lines)} instructions)")
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python assembler.py <Program.asm> [Output.hack]")
        sys.exit(1)

    asm_file = sys.argv[1]
    out_file = sys.argv[2] if len(sys.argv) > 2 else None
    assemble(asm_file, out_file, K)
