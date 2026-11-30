#!/usr/bin/env python3
"""
Hack Assembler for Nand to Tetris Capstone Project
Student: Kartavya
Roll Number: 2501010099
K = 99
K mod 3 = 0 -> Extra feature: Save all labels and variables with their addresses in symbols.txt
"""

import sys
import os

# Predefined symbols mapping to RAM/ROM addresses
PREDEFINED_SYMBOLS = {
    'SP': 0,
    'LCL': 1,
    'ARG': 2,
    'THIS': 3,
    'THAT': 4,
    'SCREEN': 16384,
    'KBD': 24576,
    'R0': 0, 'R1': 1, 'R2': 2, 'R3': 3,
    'R4': 4, 'R5': 5, 'R6': 6, 'R7': 7,
    'R8': 8, 'R9': 9, 'R10': 10, 'R11': 11,
    'R12': 12, 'R13': 13, 'R14': 14, 'R15': 15
}

# Computation bit patterns (a c1 c2 c3 c4 c5 c6)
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
    "A+D": "0000010",
    "D-A": "0010011",
    "A-D": "0000111",
    "D&A": "0000000",
    "A&D": "0000000",
    "D|A": "0010101",
    "A|D": "0010101",

    # a = 1 (when M is used instead of A)
    "M":   "1110000",
    "!M":  "1110001",
    "-M":  "1110011",
    "M+1": "1110111",
    "M-1": "1110010",
    "D+M": "1000010",
    "M+D": "1000010",
    "D-M": "1010011",
    "M-D": "1000111",
    "D&M": "1000000",
    "M&D": "1000000",
    "D|M": "1010101",
    "M|D": "1010101",
}

# Destination bit patterns (d1 d2 d3)
DEST_TABLE = {
    None:  "000",
    "":    "000",
    "M":   "001",
    "D":   "010",
    "MD":  "011",
    "DM":  "011",
    "A":   "100",
    "AM":  "101",
    "AD":  "110",
    "AMD": "111",
    "ADM": "111"
}

# Jump bit patterns (j1 j2 j3)
JUMP_TABLE = {
    None:  "000",
    "":    "000",
    "JGT": "001",
    "JEQ": "010",
    "JGE": "011",
    "JLT": "100",
    "JNE": "101",
    "JLE": "110",
    "JMP": "111"
}


def clean_line(line):
    """Strip whitespace and comments from an assembly line."""
    # Remove inline comments starting with //
    idx = line.find('//')
    if idx != -1:
        line = line[:idx]
    return line.strip()


def assemble(asm_filepath, hack_filepath=None, symbols_filepath=None):
    """
    Two-pass Hack Assembler.
    Pass 1: Build symbol table with labels and predefined symbols.
    Pass 2: Resolve variables and translate instructions into 16-bit binary.
    Extra feature (K mod 3 == 0): Export user labels and variables to symbols.txt.
    """
    if not os.path.exists(asm_filepath):
        print(f"Error: File not found: {asm_filepath}", file=sys.stderr)
        sys.exit(1)

    if hack_filepath is None:
        base, _ = os.path.splitext(asm_filepath)
        hack_filepath = base + ".hack"

    if symbols_filepath is None:
        symbols_filepath = os.path.join(os.path.dirname(hack_filepath) or ".", "symbols.txt")

    with open(asm_filepath, 'r') as f:
        raw_lines = f.readlines()

    # Symbol table initialized with predefined symbols
    symbol_table = dict(PREDEFINED_SYMBOLS)
    labels_dict = {}     # Keep track of user-defined labels -> ROM address
    variables_dict = {}  # Keep track of user-defined variables -> RAM address

    # -------------------------------------------------------------
    # Pass 1: Handle labels (L_COMMAND) and count ROM instruction addresses
    # -------------------------------------------------------------
    instructions = []
    rom_address = 0

    for line_num, raw_line in enumerate(raw_lines, start=1):
        line = clean_line(raw_line)
        if not line:
            continue

        if line.startswith('(') and line.endswith(')'):
            label = line[1:-1].strip()
            if not label:
                print(f"Line {line_num}: Empty label declaration", file=sys.stderr)
                sys.exit(1)
            # Record label at current ROM address
            symbol_table[label] = rom_address
            labels_dict[label] = rom_address
        else:
            # Regular instruction (A-instruction or C-instruction)
            instructions.append((line_num, line))
            rom_address += 1

    # -------------------------------------------------------------
    # Pass 2: Translate instructions to binary, allocate variables
    # -------------------------------------------------------------
    next_var_address = 16
    binary_lines = []

    for line_num, line in instructions:
        if line.startswith('@'):
            # A-instruction: @value or @symbol
            symbol_or_val = line[1:].strip()

            if symbol_or_val.isdigit():
                address = int(symbol_or_val)
            else:
                # Symbol lookup
                if symbol_or_val in symbol_table:
                    address = symbol_table[symbol_or_val]
                else:
                    # Allocate new variable in RAM starting at 16
                    address = next_var_address
                    symbol_table[symbol_or_val] = address
                    variables_dict[symbol_or_val] = address
                    next_var_address += 1

            # Format as 16-bit binary with leading 0
            binary_line = f"{address:016b}"
            binary_lines.append(binary_line)

        else:
            # C-instruction: dest=comp;jump
            dest_str = None
            comp_str = None
            jump_str = None

            temp = line
            if '=' in temp:
                dest_str, temp = temp.split('=', 1)
                dest_str = dest_str.strip()

            if ';' in temp:
                comp_str, jump_str = temp.split(';', 1)
                comp_str = comp_str.strip()
                jump_str = jump_str.strip()
            else:
                comp_str = temp.strip()

            if comp_str not in COMP_TABLE:
                print(f"Line {line_num}: Invalid comp expression '{comp_str}' in '{line}'", file=sys.stderr)
                sys.exit(1)
            if dest_str not in DEST_TABLE:
                print(f"Line {line_num}: Invalid dest expression '{dest_str}' in '{line}'", file=sys.stderr)
                sys.exit(1)
            if jump_str not in JUMP_TABLE:
                print(f"Line {line_num}: Invalid jump expression '{jump_str}' in '{line}'", file=sys.stderr)
                sys.exit(1)

            c_bits = COMP_TABLE[comp_str]
            d_bits = DEST_TABLE[dest_str]
            j_bits = JUMP_TABLE[jump_str]

            binary_line = "111" + c_bits + d_bits + j_bits
            binary_lines.append(binary_line)

    # Write output .hack file
    with open(hack_filepath, 'w') as f:
        for b in binary_lines:
            f.write(b + '\n')

    # -------------------------------------------------------------
    # Extra Feature (K mod 3 == 0): Save all labels and variables
    # with their addresses in symbols.txt
    # -------------------------------------------------------------
    with open(symbols_filepath, 'w') as f:
        f.write(f"// Symbol Table for {os.path.basename(asm_filepath)}\n")
        f.write(f"// Student: Kartavya | Roll No: 2501010099 | K = 99 (K mod 3 = 0)\n\n")

        f.write("=== LABELS (ROM Addresses) ===\n")
        f.write(f"{'Label':<24} {'ROM Address (Dec)':<18} {'ROM Address (Hex)':<18}\n")
        f.write("-" * 60 + "\n")
        for label, addr in sorted(labels_dict.items(), key=lambda x: x[1]):
            f.write(f"{label:<24} {addr:<18} 0x{addr:04X}\n")

        f.write("\n=== VARIABLES (RAM Addresses starting at 16) ===\n")
        f.write(f"{'Variable':<24} {'RAM Address (Dec)':<18} {'RAM Address (Hex)':<18}\n")
        f.write("-" * 60 + "\n")
        for var, addr in sorted(variables_dict.items(), key=lambda x: x[1]):
            f.write(f"{var:<24} {addr:<18} 0x{addr:04X}\n")

    print(f"Successfully assembled {asm_filepath} -> {hack_filepath}")
    print(f"Extra feature: Symbol table saved to {symbols_filepath}")
    return binary_lines


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python assembler.py <input.asm> [output.hack]")
        sys.exit(1)

    asm_file = sys.argv[1]
    hack_file = sys.argv[2] if len(sys.argv) > 2 else None
    assemble(asm_file, hack_file)
