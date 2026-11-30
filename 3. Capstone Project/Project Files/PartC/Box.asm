// Box.asm - Capstone Project: Make the Computer Draw a Box
// Nand to Tetris - I (ETCCNT301)
// Student: Kartavya
// Roll Number: 2501010099
// Personal number K = 99
//
// Box Specifications for K = 99:
// - Start row: K = 99
// - Height: 20 rows (rows 99 to 118 inclusive)
// - Width: 16 * ((K mod 4) + 1) = 16 * (3 + 1) = 64 pixels from the left edge
//   Since 1 word = 16 pixels, 64 pixels = 4 words per row.
// - Start address = SCREEN + 32 * K = 16384 + 32 * 99 = 19552.
//
// Behavior:
// While any key is pressed (KBD != 0), the box appears (drawn in black, -1).
// When the key is released (KBD == 0), the box disappears (cleared to white, 0).

(MAIN_LOOP)
    // 1. Check keyboard status
    @KBD
    D=M
    @KEY_PRESSED
    D;JNE

    // No key pressed -> set color to white (0)
    @color
    M=0
    @DRAW_BOX
    0;JMP

(KEY_PRESSED)
    // Key pressed -> set color to black (-1 / 0xFFFF)
    @color
    M=-1

(DRAW_BOX)
    // Initialize row start address:
    // Row 99 begins at SCREEN + 32 * 99 = 16384 + 3168 = 19552
    @19552
    D=A
    @row_ptr
    M=D

    // Number of rows to draw (height = 20 rows)
    @20
    D=A
    @rows_left
    M=D

(ROW_LOOP)
    // Set current word pointer to the start of this row
    @row_ptr
    D=M
    @word_ptr
    M=D

    // Number of words per row:
    // Width = 64 pixels = 4 words per row (words 0, 1, 2, 3)
    @4
    D=A
    @cols_left
    M=D

(COL_LOOP)
    // Write color to RAM[word_ptr]
    @color
    D=M
    @word_ptr
    A=M
    M=D

    // Move to next word in the same row
    @word_ptr
    M=M+1

    // Decrement column counter
    @cols_left
    M=M-1
    D=M
    @COL_LOOP
    D;JGT

    // Advance row pointer to the next row (1 row = 32 words)
    @32
    D=A
    @row_ptr
    M=D+M

    // Decrement row counter
    @rows_left
    M=M-1
    D=M
    @ROW_LOOP
    D;JGT

    // Repeat main loop continuously
    @MAIN_LOOP
    0;JMP
