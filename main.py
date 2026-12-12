import random
import sys
import termios
import time
import tty
from content import generate_sentence

letters = list('abcdefghijklmnopqrstuvwxyz')

def get_jumbled_keyboard():
    jumbled_letters = letters[:]
    random.shuffle(jumbled_letters)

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

def clear_screen():
    sys.stdout.write("\033[2J\033[H")
    sys.stdout.flush()
    
def render_state(target, user_input, completed_words, mappings):
    clear_screen()
    typed = "".join(user_input)
    
    print("=== JUMBLED TYPING GAME (Ctrl+C to quit) ===", end="\r\n\r\n")
    print("Target:    ", target, end="\r\n")
    print("Typed:     ", typed, end="\r\n")
    print("Completed: ", completed_words, end="\r\n\r\n")

    print("Key Mappings (pressed -> typed):", end="\r\n")
    print_jumbled_keyboard(mappings)
    sys.stdout.flush()
    
def play():
    mappings = get_jumbled_keyboard()
    
    target = generate_sentence()
    target_words = target.split(" ")

    user_input = []
    completed_words = []
    locked_index = 0
    current_word_idx = 0

    render_state(target, user_input, completed_words, mappings)
    start_time = time.perf_counter()

    try:
        while True:
            key = get_keystroke()
            
            # Handle Ctrl-C
            if key == '\x03': 
                print("\r\nExiting...", end="\r\n")
                break

            # Handle backspace for Windows and delete for MacOS
            if key in ("\x7f", "\x08"):
                if len(user_input) > locked_index:
                    user_input.pop()
                render_state(target, user_input, completed_words, mappings)
                continue
        
            lower_key = key.lower()
            mapped_char = mappings.get(lower_key, key)
            
            user_input.append(mapped_char)
            typed_str = "".join(user_input)
            
            # Check if a word was just completed
            if current_word_idx < len(target_words):
                expected_word = target_words[current_word_idx]
            
                word_start = 0
                for w in target_words[:current_word_idx]:
                    word_start += (len(w) + 1)
                
                word_end = word_start + len(expected_word)

                # Lock non-final word if followed by a matching space
                if current_word_idx < len(target_words) - 1:
                    if (
                        len(typed_str) == word_end + 1
                        and typed_str[word_start:word_end] == expected_word
                        and typed_str[word_end] == " "
                    ):
                        completed_words.append(expected_word)
                        current_word_idx += 1
                        locked_index = word_end + 1

                # Lock final word once the full word matches
                else:
                    if (
                        len(typed_str) == word_end
                        and typed_str[word_start:word_end] == expected_word
                    ):
                        completed_words.append(expected_word)
                        current_word_idx += 1
                        locked_index = word_end

            render_state(target, user_input, completed_words, mappings)

            # Win condition when all words are completed
            if len(completed_words) == len(target_words):
                print("\r\nSentence complete! Great job.", end="\r\n")
                print(f"\r\nTime taken for this round: {time.perf_counter() - start_time: .2f}s")
                break    
            
    except KeyboardInterrupt:
        print("\r\nExiting...", end="\r\n")
        
if __name__ == '__main__':
    play()
    