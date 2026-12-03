// Box.asm — Draw a black box while any key is pressed
// Student: Farhan Hussain | Roll No: 2501730002 | K = 02
// Box spec for K = 2:
//   - Starts at row K = 2  -> SCREEN + 32*2 = 16384 + 64 = 16448
//   - Height = 20 rows (rows 2 to 21)
//   - Width  = 16 * ((K mod 4) + 1) = 16 * (2 + 1) = 48 pixels (3 words per row)

(LOOP)
    // Read keyboard register; if != 0, set color to -1 (black), else 0 (white)
    @KBD
    D=M
    @SET_BLACK
    D;JNE

    @color
    M=0
    @DRAW
    0;JMP

(SET_BLACK)
    @color
    M=-1

(DRAW)
    // Start address: SCREEN + 32 * 2 = 16448
    @16448
    D=A
    @addr
    M=D

    // 20 rows tall
    @20
    D=A
    @rows
    M=D

(ROW_LOOP)
    @rows
    D=M
    @LOOP
    D;JEQ       // Done drawing 20 rows -> return to keyboard poll

    // Write 3 words (48 pixels) for the current row
    // Word 0 (pixels 0..15)
    @color
    D=M
    @addr
    A=M
    M=D

    // Word 1 (pixels 16..31)
    @color
    D=M
    @addr
    A=M+1
    M=D

    // Word 2 (pixels 32..47)
    @color
    D=M
    @addr
    A=M+1
    A=A+1
    M=D

    // Move to next row: addr = addr + 32
    @32
    D=A
    @addr
    M=D+M

    // Decrement row counter
    @rows
    M=M-1

    @ROW_LOOP
    0;JMP
