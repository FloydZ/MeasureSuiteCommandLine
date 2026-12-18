.intel_syntax noprefix
.text
.globl add_two_numbers
add_two_numbers:
    mov rax, [rsi]
    add rax, [rdx]
    mov [rdi], rax
    ret
.section .note.GNU-stack,"",@progbits
