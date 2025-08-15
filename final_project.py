"""
    Course     : CMPSC 131, Summer 2025
    File       : final_project.py 

    Name       : Jonathan Reese
    GitHub User:   ifinitysystem
    Collaboration Statement: N/A
"""

def intro() -> None:
    """
        Displays the header of the game
    """
    info="""     
         +---+
         O   |     CMPSC131 HANGMAN
        /|\  |     Summer 2025
        / \  |             
            ==="""
    print(info)

# ==== YOUR CODE STARTS HERE (TODO)

def to_lower(s: str) -> str:
    """
        Converts ASCII letters in s to lowercase without using str.lower().
    """
    assert type(s) is str
    out: list[str] = []
    i = 0
    while i < len(s):
        ch = s[i]
        code = ord(ch)
        if code >= 65 and code <= 90:
            out.append(chr(code + 32))
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def is_letter(ch: str) -> bool:
    """
        Returns True if ch is an ASCII alphabetic letter.
    """
    assert type(ch) is str and len(ch) == 1
    code = ord(ch)
    if (code >= 65 and code <= 90) or (code >= 97 and code <= 122):
        return True
    return False


def count_underscores(pattern: str) -> int:
    """
        Counts underscores in a pattern.
    """
    assert type(pattern) is str
    i = 0
    cnt = 0
    while i < len(pattern):
        if pattern[i] == "_":
            cnt += 1
        i += 1
    return cnt


def print_status(pattern: str, missed: list[str], attempts_left: int) -> None:
    """
        Shows current pattern and missed letters line.
    """
    assert type(pattern) is str
    assert type(missed) is list
    assert type(attempts_left) is int and attempts_left >= 0

    print("")
    print(pattern)
    if len(missed) == 0:
        print("Missed letters:  (" + str(attempts_left) + " chances left)")
    else:
        letters_str = " ".join(missed)
        print("Missed letters: " + letters_str + " (" + str(attempts_left) + " chances left)")


def read_words(basename: str) -> list[str]:
    """
        Reads '<basename>.txt', tokenizes by non-letters, lowercases (ASCII), and returns words.
    """
    assert type(basename) is str and len(basename) > 0

    path = basename
    if len(path) < 4 or path[len(path)-4:] != ".txt":
        path = path + ".txt"

    f = open(path, "r")
    try:
        data = f.read()
    finally:
        f.close()

    data = to_lower(data)

    words: list[str] = []
    token_chars: list[str] = []
    i = 0
    while i < len(data):
        ch = data[i]
        if is_letter(ch):
            token_chars.append(ch)
        else:
            if len(token_chars) > 0:
                words.append("".join(token_chars))
                token_chars = []
        i += 1
    if len(token_chars) > 0:
        words.append("".join(token_chars))

    return words


def filter_by_length(words: list[str], n: int) -> list[str]:
    """
        Keeps only words of length n.
    """
    assert type(words) is list
    assert type(n) is int and n > 0

    result: list[str] = []
    i = 0
    while i < len(words):
        w = words[i]
        if type(w) is str and len(w) == n:
            result.append(w)
        i += 1
    return result


def initial_pattern(n: int) -> str:
    """
        Returns n underscores.
    """
    assert type(n) is int and n > 0
    chars: list[str] = []
    i = 0
    while i < n:
        chars.append("_")
        i += 1
    return "".join(chars)


def build_pattern(word: str, guess: str, current: str) -> str:
    """
        Applies 'guess' to 'word' on top of 'current' pattern and returns new pattern.
    """
    assert type(word) is str and len(word) == len(current)
    assert type(guess) is str and len(guess) == 1

    chars: list[str] = []
    i = 0
    while i < len(current):
        chars.append(current[i])
        i += 1

    i = 0
    while i < len(word):
        if word[i] == guess:
            chars[i] = guess
        i += 1
    return "".join(chars)


def partition_by_pattern(candidates: list[str], guess: str, current: str) -> dict[str, list[str]]:
    """
        Groups candidates into families keyed by the resulting pattern for this guess.
    """
    assert type(candidates) is list
    assert type(guess) is str and len(guess) == 1
    assert type(current) is str

    families: dict[str, list[str]] = {}
    i = 0
    while i < len(candidates):
        w = candidates[i]
        pat = build_pattern(w, guess, current)
        lst = families.get(pat)
        if lst is None:
            lst = []
            families[pat] = lst
        lst.append(w)
        i += 1
    return families


def compare_pairs(a: tuple[str, list[str]], b: tuple[str, list[str]]) -> int:
    """
        Comparator for (pattern, words_list) pairs:
        1) shorter list first
        2) fewer underscores first
        3) alphabetical pattern
    """
    pa = a[0]
    pb = b[0]
    la = a[1]
    lb = b[1]

    if len(la) < len(lb):
        return -1
    if len(la) > len(lb):
        return 1

    ua = count_underscores(pa)
    ub = count_underscores(pb)
    if ua < ub:
        return -1
    if ua > ub:
        return 1

    i = 0
    min_len = len(pa)
    if len(pb) < min_len:
        min_len = len(pb)
    while i < min_len:
        ca = pa[i]
        cb = pb[i]
        if ca != cb:
            if ord(ca) < ord(cb):
                return -1
            else:
                return 1
        i += 1
    if len(pa) < len(pb):
        return -1
    if len(pa) > len(pb):
        return 1
    return 0


def selection_sort_pairs(pairs: list[tuple[str, list[str]]]) -> None:
    """
        Selection sort using compare_pairs (ascending).
    """
    n = len(pairs)
    i = 0
    while i < n:
        min_idx = i
        j = i + 1
        while j < n:
            if compare_pairs(pairs[j], pairs[min_idx]) < 0:
                min_idx = j
            j += 1
        if min_idx != i:
            tmp = pairs[i]
            pairs[i] = pairs[min_idx]
            pairs[min_idx] = tmp
        i += 1


def choose_family(families: dict[str, list[str]]) -> tuple[str, list[str]]:
    """
        Chooses the best family (most words; tie → most underscores; tie → alphabetical).
    """
    assert type(families) is dict

    pairs: list[tuple[str, list[str]]] = []
    for key in families:
        pairs.append((key, families[key]))

    selection_sort_pairs(pairs)
    return pairs[len(pairs) - 1]


def is_win(pattern: str) -> bool:
    """
        True if pattern has no underscores.
    """
    return count_underscores(pattern) == 0


def get_valid_guess(used: list[str]) -> str:
    """
        Prompts until a single new alphabetic letter is entered (case-insensitive).
        Returns lowercase.
    """
    done = False
    guess = ""
    while not done:
        raw = input("Enter your guess: ")
        raw = raw.strip()
        if len(raw) == 1 and is_letter(raw):
            g = to_lower(raw)
            exists = False
            i = 0
            while i < len(used):
                if used[i] == g:
                    exists = True
                i += 1
            if not exists:
                guess = g
                done = True
    return guess


def update_after_guess(old_pattern: str, new_pattern: str, guess: str, missed: list[str], attempts_left: int) -> int:
    """
        Updates attempts and missed letters if guess revealed nothing.
    """
    assert type(old_pattern) is str and type(new_pattern) is str
    assert type(guess) is str and len(guess) == 1
    assert type(missed) is list
    assert type(attempts_left) is int

    if new_pattern == old_pattern:
        missed.append(guess)
        attempts_left = attempts_left - 1
    return attempts_left


def choose_revealed_word(candidates: list[str], pattern: str) -> str:
    """
        When fully revealed, returns a consistent word from candidates.
    """
    assert type(candidates) is list
    assert type(pattern) is str
    i = 0
    while i < len(candidates):
        w = candidates[i]
        if w == pattern:
            return w
        i += 1
    if len(candidates) > 0:
        return candidates[0]
    return pattern


def run_game() -> None:
    """
        Runs one full CMPSC131 Hangman session with dynamic pattern selection.
    """
    print("===================================================")
    print("     ")
    intro()
    print("===================================================")
    print("")

    filename = input("Enter the name of the txt file to read: ").strip()
    length_str = input("Enter the word length: ").strip()
    attempts_str = input("Enter number of attempts: ").strip()

    assert len(filename) > 0
    word_len = int(length_str)
    attempts_left = int(attempts_str)
    assert word_len > 0
    assert attempts_left > 0

    print("Let's play!")
    print("")

    words_all = read_words(filename)
    candidates = filter_by_length(words_all, word_len)
    assert len(candidates) > 0

    pattern = initial_pattern(word_len)
    missed: list[str] = []
    guessed: list[str] = []

    print_status(pattern, missed, attempts_left)

    won = False
    while (not won) and (attempts_left > 0):
        guess = get_valid_guess(guessed)
        guessed.append(guess)

        families = partition_by_pattern(candidates, guess, pattern)
        chosen_pattern, chosen_words = choose_family(families)

        attempts_left = update_after_guess(pattern, chosen_pattern, guess, missed, attempts_left)

        pattern = chosen_pattern
        candidates = chosen_words

        if is_win(pattern):
            final_word = choose_revealed_word(candidates, pattern)
            print("")
            print("You guessed the word: " + final_word)
            won = True
        else:
            print_status(pattern, missed, attempts_left)

    if (not won) and attempts_left == 0:
        wrong = len(missed)
        print("")
        print("You lost after " + str(wrong) + " wrong guesses.")


def main():
    run_game()


if __name__ == "__main__":
    main()
