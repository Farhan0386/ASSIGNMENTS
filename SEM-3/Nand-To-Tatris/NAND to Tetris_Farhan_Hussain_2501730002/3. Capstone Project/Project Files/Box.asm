// Box.asm - Draws a 48x20 pixel box at screen row 2 with keyboard interaction
// Roll No: 2501730002, K = 2
// K mod 4 = 2, so width = 16 * (2 + 1) = 48 pixels = 3 words per row
// Box position: starts at row 2 (SCREEN + 32*2 = 16448), spans 20 rows (rows 2-21)
// Keyboard: @KBD (24576) - pressed != 0 draws black box (-1), released == 0 clears box (0)

// Initialize box base address (row 2: SCREEN + 32*2 = 16384 + 64 = 16448)
@16448
D=A
@BOX_BASE
M=D

// Main infinite loop: check keyboard and draw/clear accordingly
(MAIN_LOOP)
    @KBD
    D=M
    @DRAW_BOX
    D;JNE      // If KBD != 0 (key pressed), jump to DRAW_BOX

    @CLEAR_BOX
    0;JMP      // If KBD == 0 (key released), jump to CLEAR_BOX

// ==================== DRAW_BOX: Fill 20 rows x 3 words with -1 (black) ====================
(DRAW_BOX)
    @BOX_BASE
    D=M
    @current_addr
    M=D

    @20
    D=A
    @rows_left
    M=D       // rows_left = 20

(DRAW_ROW_LOOP)
    // Word 0 of current row (current_addr + 0)
    @current_addr
    A=M
    M=-1      // Set word 0 to -1 (all 16 pixels black)

    // Word 1 of current row (current_addr + 1)
    @current_addr
    D=M
    @1
    A=D+A
    M=-1      // Set word 1 to -1 (all 16 pixels black)

    // Word 2 of current row (current_addr + 2)
    @current_addr
    D=M
    @2
    A=D+A
    M=-1      // Set word 2 to -1 (all 16 pixels black)

    // Move to next row: current_addr += 32
    @32
    D=A
    @current_addr
    M=D+M

    // Decrement rows_left and loop if > 0
    @rows_left
    MD=M-1
    @DRAW_ROW_LOOP
    D;JGT

    @MAIN_LOOP
    0;JMP

// ==================== CLEAR_BOX: Fill 20 rows x 3 words with 0 (white) ====================
(CLEAR_BOX)
    @BOX_BASE
    D=M
    @current_addr
    M=D

    @20
    D=A
    @rows_left
    M=D       // rows_left = 20

(CLEAR_ROW_LOOP)
    // Word 0 of current row (current_addr + 0)
    @current_addr
    A=M
    M=0       // Set word 0 to 0 (all 16 pixels white)

    // Word 1 of current row (current_addr + 1)
    @current_addr
    D=M
    @1
    A=D+A
    M=0       // Set word 1 to 0 (all 16 pixels white)

    // Word 2 of current row (current_addr + 2)
    @current_addr
    D=M
    @2
    A=D+A
    M=0       // Set word 2 to 0 (all 16 pixels white)

    // Move to next row: current_addr += 32
    @32
    D=A
    @current_addr
    M=D+M

    // Decrement rows_left and loop if > 0
    @rows_left
    MD=M-1
    @CLEAR_ROW_LOOP
    D;JGT

    @MAIN_LOOP
    0;JMP
