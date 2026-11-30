# Capstone Project: Make the Computer Draw a Box
**Course**: Nand to Tetris – I (ETCCNT301)  
**School**: School of Engineering & Technology, K.R. Mangalam University  
**Marks**: 10 | **Individual Work** | **COs**: CO1–CO4  

---

### Student Information
- **Student Name**: Kartavya
- **Roll Number**: `2501010099`
- **Personal Number $K$**: `99` (Last two digits of Roll No: `2501010099` $\implies K = 99$)

---

## 1. Parameter Derivations Based on $K = 99$

### 1.1 Part B – Assembler Extra Feature
$$\text{Extra Feature Selector} = K \bmod 3 = 99 \bmod 3 = 0$$
- **Assigned Feature**: **Save all labels and variables with their addresses in `symbols.txt`**.
- Implemented in `assembler.py`: During assembly, all user-declared labels (`(LABEL)`) with their resolved ROM addresses and all variables (`@var`) allocated to RAM (starting at RAM address 16) are formatted and exported into `symbols.txt`.

### 1.2 Part C – Box Geometry & Address Specifications
$$\text{Start Row} = K = 99$$
$$\text{Box Height} = 20\text{ rows (Rows 99 through 118 inclusive)}$$
$$\text{Box Width in Pixels} = 16 \times ((K \bmod 4) + 1) = 16 \times ((99 \bmod 4) + 1) = 16 \times (3 + 1) = 64\text{ pixels}$$
$$\text{Box Width in 16-bit Words} = \frac{64\text{ pixels}}{16\text{ pixels/word}} = 4\text{ words per row}$$

- **Screen Memory Map Base Address**: $\text{SCREEN} = 16384$ (`0x4000`)
- **Row Size**: $32\text{ words per row}$ ($32 \times 16 = 512\text{ pixels wide}$)
- **Row 99 Start Address**:
  $$\text{Address}_{\text{row 99}} = 16384 + (32 \times 99) = 16384 + 3168 = 19552\text{ (`0x4C60`)}$$
- **Words affected per row**: Words `0, 1, 2, 3` of each row (from left edge: pixels 0 to 63).
- **Row 118 (Last Row) Address Range**: $19552 + (32 \times 19) = 20160$ to $20163$.

---

## 2. Part A – Build the Computer

The complete Hack general-purpose computer was constructed hierarchically by combining elementary and combinational chips into `Memory.hdl`, `CPU.hdl`, and `Computer.hdl`.

### 2.1 Memory Architecture (`Memory.hdl`)
The Hack memory space spans $32\text{K}$ addresses (`0x0000` to `0x7FFF`), divided into:
1. **Data RAM (`RAM16K`)**: Addresses `0x0000` – `0x3FFF` ($16,384\text{ words}$). Accessed when `address[14] == 0`.
2. **Screen Memory Map (`Screen`)**: Addresses `0x4000` – `0x5FFF` ($8,192\text{ words}$). Accessed when `address[14..13] == 10`.
3. **Keyboard Register (`Keyboard`)**: Address `0x6000` ($24576\text{ in decimal}$). Accessed when `address[14..13] == 11`.

**HDL Implementation Highlights**:
- `DMux4Way(in=load, sel=address[13..14], a=loadRAM1, b=loadRAM2, c=loadScreen, d=loadKbd)` routes the load bit.
- `Or(a=loadRAM1, b=loadRAM2, out=loadRAM)` drives `RAM16K`.
- Output routing is multiplexed using `Mux4Way16` keyed to `address[13..14]`.

### 2.2 CPU Design (`CPU.hdl`)
The CPU implements the 16-bit Hack instruction set architecture, executing A-instructions (`@value`, MSB=0) and C-instructions (`dest=comp;jump`, MSB=1).
- **A-Register Logic**: Loaded if instruction is an A-instruction (`instruction[15] == 0`) or if a C-instruction specifies destination bit $d_1$ (`instruction[5] == 1`).
- **D-Register Logic**: Loaded on C-instructions when destination bit $d_2$ (`instruction[4] == 1`).
- **ALU Interface**: The $x$-input receives the D-register output. The $y$-input is selected between A-register and data memory (`inM`) by bit $a$ (`instruction[12]`). Control bits $c_1..c_6$ feed the ALU control lines.
- **Program Counter (PC) Jump Logic**: Jump condition is evaluated against ALU flags `zr` (zero) and `ng` (negative):
  $$\text{pos} = \overline{\text{zr} \lor \text{ng}}$$
  $$\text{jump} = \text{isC} \land \big((j_1 \land \text{ng}) \lor (j_2 \land \text{zr}) \lor (j_3 \land \text{pos})\big)$$
  When $\text{jump} = 1$, `PC` loads the target address from the A-register; otherwise, it increments (`inc = true`).

### 2.3 Top-Level Computer (`Computer.hdl`)
The top-level chip connects `ROM32K`, `CPU`, and `Memory`:
- `ROM32K(address=pc, out=instruction)` feeds fetched instructions into `CPU`.
- `CPU` drives `addressM`, `outM`, and `writeM` into `Memory`, and receives `inM`.
- System reset resets the `PC` to 0.

### 2.4 Part A Verification Results
All chips were tested using the official Nand to Tetris test scripts and comparison files:
| Test File | Target Chip | Test Criteria | Result |
| :--- | :--- | :--- | :--- |
| `CPU.tst` | `CPU.hdl` | A/C instruction execution, register loading, ALU computations, branch/jump conditions | **PASSED (Comparison ended successfully)** |
| `Memory.tst` | `Memory.hdl` | Boundary writes across RAM16K, Screen boundary `0x4000`, and Keyboard access `0x6000` | **PASSED (Comparison ended successfully)** |
| `ComputerAdd.tst` | `Computer.hdl` | Execution of `Add.hack` calculating $2 + 3 = 5$ stored in `RAM[0]` | **PASSED (Comparison ended successfully)** |
| `ComputerMax.tst` | `Computer.hdl` | Execution of `Max.hack` computing $\max(R0, R1)$ stored in `RAM[2]` | **PASSED (Comparison ended successfully)** |
| `ComputerRect.tst`| `Computer.hdl` | Execution of `Rect.hack` drawing a 16-pixel rectangle in screen memory | **PASSED (Comparison ended successfully)** |

![Hardware Simulator Test Results](file:///C:/Users/Kartavya/.gemini/antigravity/brain/5b7bc33d-57b9-4ad9-8558-0e9cd022cac9/hardware_tests_screenshot.png)

---

## 3. Part B – Hack Assembler in Python (`assembler.py`)

A standalone, two-pass assembler was created in Python (`assembler.py`) complying with the Hack machine language specification.

### 3.1 Two-Pass Translation Architecture
1. **Predefined Symbol Table**:
   - Virtual registers: `R0`–`R15` $\implies 0..15$
   - Pointers: `SP` (0), `LCL` (1), `ARG` (2), `THIS` (3), `THAT` (4)
   - I/O base addresses: `SCREEN` (16384), `KBD` (24576)
2. **First Pass (Symbol Collection)**:
   - Strips comments (`//...`) and trailing/leading whitespace. Skips empty lines.
   - Detects pseudo-instructions `(LABEL)`. Associates the label name with the current `rom_address` (the ROM index of the next real instruction).
   - Real instructions increment `rom_address` by 1.
3. **Second Pass (Code Generation & Variable Allocation)**:
   - For A-instructions (`@symbol` or `@number`):
     - Numeric constants are converted directly to 15-bit binary integers.
     - Known symbols (labels or predefined) are resolved from the symbol table.
     - Novel variable symbols are dynamically allocated consecutive RAM slots starting from address $16$ ($16, 17, 18, \dots$).
     - The output line is formatted as `0` followed by 15 address bits: `0vvvvvvvvvvvvvvv`.
   - For C-instructions (`dest=comp;jump`):
     - Parsed into `dest`, `comp`, and `jump` mnemonics.
     - Looked up in binary tables to produce `111` + $7\text{ comp bits}$ + $3\text{ dest bits}$ + $3\text{ jump bits}$.

### 3.2 Extra Feature Implementation ($K \bmod 3 = 0$)
Since $99 \bmod 3 = 0$, the assembler writes `symbols.txt` containing all user-defined labels and variables with their decimal and hexadecimal addresses:
```text
// Symbol Table for Box.asm
// Student: Kartavya | Roll No: 2501010099 | K = 99 (K mod 3 = 0)

=== LABELS (ROM Addresses) ===
Label                    ROM Address (Dec)  ROM Address (Hex) 
------------------------------------------------------------
MAIN_LOOP                0                  0x0000
KEY_PRESSED              8                  0x0008
DRAW_BOX                 10                 0x000A
ROW_LOOP                 18                 0x0012
COL_LOOP                 26                 0x001A

=== VARIABLES (RAM Addresses starting at 16) ===
Variable                 RAM Address (Dec)  RAM Address (Hex) 
------------------------------------------------------------
color                    16                 0x0010
row_ptr                  17                 0x0011
rows_left                18                 0x0012
word_ptr                 19                 0x0013
cols_left                20                 0x0014
```

### 3.3 Assembler Test & Validation
The assembler was tested against standard Hack benchmarks:
- `Add.asm` $\rightarrow$ `Add.hack` (**100% exact match** with official assembler binary output)
- `Max.asm` $\rightarrow$ `Max.hack` (**100% exact match** with official assembler binary output)
- `Rect.asm` $\rightarrow$ `Rect.hack` (**100% exact match** with official assembler binary output)
- `Pong.asm` $\rightarrow$ `Pong.hack` (**100% exact match** with official assembler binary output)

---

## 4. Part C – The Box Program (`Box.asm`)

### 4.1 Program Design & Logic Flow
The program continuously monitors keyboard register `KBD` (`RAM[24576]`):
- **Key Pressed (`KBD != 0`)**: The draw color variable is set to $-1$ (`0xFFFF`, binary `1111111111111111`), illuminating all 16 pixels of each word black.
- **Key Released (`KBD == 0`)**: The draw color variable is set to $0$ (`0x0000`, binary `0000000000000000`), clearing all 16 pixels of each word white.

### 4.2 Nested Drawing Loops
1. **Outer Row Loop (`ROW_LOOP`)**:
   - Initialized with `row_ptr = 19552` (start address of row 99) and `rows_left = 20`.
   - After each row is drawn, `row_ptr` is advanced by $32$ (`row_ptr = row_ptr + 32`), and `rows_left` decrements until 0.
2. **Inner Column Loop (`COL_LOOP`)**:
   - For the current row, `word_ptr` is initialized to `row_ptr`, and `cols_left = 4` (since 64 pixels $= 4$ consecutive 16-bit words).
   - Writes `color` to `RAM[word_ptr]`, increments `word_ptr = word_ptr + 1`, and repeats 4 times.

```mermaid
flowchart TD
    Start(["Start Program"]) --> CheckKBD["Read RAM[24576] (KBD)"]
    CheckKBD -->|Key Pressed| SetBlack["color = -1 (Black)"]
    CheckKBD -->|No Key| SetWhite["color = 0 (White)"]
    SetBlack --> InitDraw["row_ptr = 19552 (Row 99)<br/>rows_left = 20"]
    SetWhite --> InitDraw
    InitDraw --> RowLoop["word_ptr = row_ptr<br/>cols_left = 4"]
    RowLoop --> ColLoop["RAM[word_ptr] = color<br/>word_ptr++<br/>cols_left--"]
    ColLoop -->|cols_left > 0| ColLoop
    ColLoop -->|cols_left == 0| NextRow["row_ptr += 32<br/>rows_left--"]
    NextRow -->|rows_left > 0| RowLoop
    NextRow -->|rows_left == 0| CheckKBD
```

### 4.3 Simulation Verification & Visual Output
The assembled machine binary `Box.hack` was executed through an automated cycle-accurate CPU simulator:
- **With Key Pressed (`KBD = 65`)**: Exactly $80\text{ words}$ (Rows 99 through 118, Columns 0 through 3) were written with value `0xFFFF` (black). Zero other memory locations were modified.
- **With Key Released (`KBD = 0`)**: All 80 words were reverted to `0x0000` (white).

The rendered Hack screen display during key press:

![Hack Screen Box Output](file:///C:/Users/Kartavya/.gemini/antigravity/brain/5b7bc33d-57b9-4ad9-8558-0e9cd022cac9/cpu_emulator_box_screenshot.png)

---

## 5. One Mistake Fixed

> **Bug Diagnosis & Fix**:  
> During initial assembly of `Box.asm`, the assembler encountered a computation syntax error on line 87: `Invalid comp expression 'M+D' in 'M=M+D'`. In the Hack computer architecture, the hardware ALU has two asymmetric physical input buses: input bus $x$ is wired strictly to the internal D-register, while input bus $y$ is driven by the output of the A/M multiplexer. As a consequence, the canonical Hack hardware micro-operation for addition is defined strictly as `D+M` (`c-bits: 1000010`). While addition is mathematically commutative, the assembler lookup table originally lacked an entry for `M+D`. To fix this robustly, two corrections were made:
> 1. `assembler.py` was enhanced to support commutative ALU expressions (`M+D`, `A+D`, `M&D`, `A&D`, `M|D`, `A|D`) by mapping them to their hardware equivalents (`D+M`, `D+A`, etc.).
> 2. `Box.asm` was revised to use the canonical instruction `M=D+M` on line 83 (`@32; D=A; @row_ptr; M=D+M;`), ensuring 100% strict compliance with both official Hack hardware simulators and custom assemblers.

---

## 6. Viva Defense Guide (5-Minute On-The-Spot Modifications)

During the viva, the examiner will ask to explain the design and make an on-the-spot change. Here is the reference guide:

| Requested Change | Exact Lines in `Box.asm` to Modify | Explanation |
| :--- | :--- | :--- |
| **Move the box DOWN by $N$ rows** | Change `@19552` to `@(19552 + 32 * N)` | Row base address is $\text{SCREEN} + 32 \times \text{row}$. Adding $32 \times N$ moves the start down by $N$ rows. |
| **Move the box UP by $N$ rows** | Change `@19552` to `@(19552 - 32 * N)` | Subtracting $32 \times N$ shifts the start row upward. |
| **Move the box RIGHT by $C$ words (16 pixels per word)** | Change `@row_ptr; D=M; @word_ptr; M=D` to add offset $C$ | e.g. `@row_ptr; D=M; @1; D=D+A; @word_ptr; M=D` starts drawing 1 word (16 pixels) away from the left edge. |
| **Change Box Height (e.g. from 20 to $H$ rows)** | Change `@20` to `@H` | Line 38: `@20; D=A; @rows_left; M=D`. Modifying this changes the row iteration count. |
| **Change Box Width (e.g. from 4 to $W$ words)** | Change `@4` to `@W` | Line 50: `@4; D=A; @cols_left; M=D`. Modifying this changes the columns drawn per row. |
| **Invert Key Behavior (Box when key NOT pressed)** | Change `D;JNE` at line 14 to `D;JEQ` | Causes the box to appear by default and clear when a key is held down. |
