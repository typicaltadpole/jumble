import random, sys, termios, tty

letters = list('abcdefghijklmnopqrstuvwxyz')

sentence_list = ['Lazy brown fox jumped over the fat dog']

def get_jumbled_keyboard():
    jumbled_letters = letters[:]
    random.shuffle(jumbled_letters)
    print(jumbled_letters)

    mappings = {}
    for i in range(26):
        mappings[letters[i]] = jumbled_letters[i]

    return mappings

def get_inverse_mappings(mappings):
    inverse_mappings = {}
    for k, v in mappings.items():
        inverse_mappings[v] = k
    return inverse_mappings

def print_keyboard():
    rows = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']
    for row in rows:
        print(row)

def print_jumbled_keyboard(mappings):
    rows = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']
    jumbled_rows = []
    for row in rows:
        jumbled_row = []
        for ch in row:
            jumbled_row.append(mappings[ch])
        jumbled_rows.append("".join(jumbled_row))

    for jumbled_row in jumbled_rows:
        print(jumbled_row)

def get_keystroke():
    fd = sys.stdin.fileno()
    snapshot = termios.tcgetattr(fd)

    try:
        tty.setcbreak(fd) 
        while True:
            return sys.stdin.read(1)
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, snapshot)

mappings = get_jumbled_keyboard()
inverse_mappings = get_inverse_mappings(mappings)

