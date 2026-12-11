ADDR_DIP_SWITCH_7_0         EQU     0x60000200
ADDR_DIP_SWITCH_15_8        EQU     0x60000201
ADDR_DIP_SWITCH_31_24       EQU     0x60000203
ADDR_LED_7_0                EQU     0x60000100
ADDR_LED_15_8               EQU     0x60000101
ADDR_LED_23_16              EQU     0x60000102
ADDR_LED_31_24              EQU     0x60000103
ADDR_BUTTONS                EQU     0x60000210

BITMASK_KEY_T0              EQU     0x01
BITMASK_LOWER_NIBBLE        EQU     0x0F

; ------------------------------------------------------------------
; Variables
; ------------------------------------------------------------------
        AREA MyAsmVar, DATA, READWRITE

byte_array SPACE 16

        ALIGN

        AREA myCode, CODE, READONLY

main    PROC
        EXPORT main

readInput
        BL      waitForKey                 ; Wait for key press and release

        ; Read DIP switches 8-15 and display their value on the LEDs
        LDR     R0, =ADDR_DIP_SWITCH_15_8
        LDRB    R0, [R0]
        LDR     R4, =ADDR_LED_15_8
        STRB    R0, [R4]

        ; Read DIP switches 0-7 and display their value on the LEDs
        LDR     R1, =ADDR_DIP_SWITCH_7_0
        LDRB    R1, [R1]
        LDR     R5, =ADDR_LED_7_0
        STRB    R1, [R5]

        ; Mask the value of DIP switches 8-15 to extract the lower nibble
        LDR     R2, =BITMASK_LOWER_NIBBLE
        ANDS    R0, R0, R2

        ; Load the base address of byte_array into R3
        LDR     R3, =byte_array

        ; Store the DIP switch value at the specified array offset
        STRB    R1, [R3, R0]

        ; Read DIP switches 24-31 and extract the lower nibble
        LDR     R6, =ADDR_DIP_SWITCH_31_24
        LDRB    R6, [R6]
        ANDS    R6, R6, R2

        ; Display the masked value of DIP switches 24-31 on the LEDs
        LDR     R7, =ADDR_LED_31_24
        STRB    R6, [R7]

        ; Read the array element at the index selected by the DIP switches
        ; and display its value on LEDs 16-23
        LDR     R2, =ADDR_LED_23_16
        LDRB    R0, [R3, R6]
        STRB    R0, [R2]

        ; END: To be programmed

        B       readInput
        ALIGN

; ------------------------------------------------------------------
; Subroutines
; ------------------------------------------------------------------

; Wait for key T0 to be pressed and released
waitForKey
        PUSH    {R0, R1, R2}
        LDR     R1, =ADDR_BUTTONS           ; Load base address of buttons
        LDR     R2, =BITMASK_KEY_T0         ; Load bitmask for key T0

waitForPress
        LDRB    R0, [R1]                   ; Read button states
        TST     R0, R2                     ; Check whether key T0 is pressed
        BEQ     waitForPress

waitForRelease
        LDRB    R0, [R1]                   ; Read button states
        TST     R0, R2                     ; Check whether key T0 is released
        BNE     waitForRelease

        POP     {R0, R1, R2}
        BX      LR
        ALIGN

; ------------------------------------------------------------------
; End of code
; ------------------------------------------------------------------
        ENDP
        END