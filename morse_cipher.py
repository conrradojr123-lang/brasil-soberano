# morse_cipher.py
# Cifra Morse com mapeamento completo PT-BR
# Criado em 18/12/2026

MORSE = {
    'A': '.-',    'B': '-...',  'C': '-.-.',  'D': '-..',   'E': '.',
    'F': '..-.',  'G': '--.',   'H': '....',  'I': '..',    'J': '.---',
    'K': '-.-',   'L': '.-..',  'M': '--',    'N': '-.',    'O': '---',
    'P': '.--.',  'Q': '--.-',  'R': '.-.',   'S': '...',   'T': '-',
    'U': '..-',   'V': '...-',  'W': '.--',   'X': '-..-',  'Y': '-.--',
    'Z': '--..',  '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
    '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.',
    '.': '.-.-.-', ',': '--..--', '?': '..--..', "'": '.----.',
    '!': '-.-.--', '/': '-..-.',  '(': '-.--.',  ')': '-.--.-',
    '&': '.-...',  ':': '---...', ';': '-.-.-.', '=': '-...-',
    '+': '.-.-.',  '-': '-....-', '_': '..--.-', '"': '.-..-.',
    '$': '...-..-', '@': '.--.-.',
    # Acentos brasileiros
    'Á': '.--.-',  'É': '..-..',  'Í': '..',    'Ó': '---',   'Ú': '..--',   'Ã': '--.-',   'Õ': '---.',   'Ç': '-.-..',   'Â': '.-.-',   'Ê': '.-.-.',  'Ô': '---.',
}

INV = {v: k for k, v in MORSE.items()}

def encrypt(text: str) -> str:
    """Converte texto em código Morse (espaços separam letras, barras separam palavras)."""
    words = []
    for word in text.upper().split():
        words.append(' '.join(MORSE.get(c, '') for c in word if c in MORSE))
    return ' / '.join(words)

def decrypt(morse: str) -> str:
    """Decodifica Morse de volta para texto."""
    words = []
    for word in morse.split(' / '):
        words.append(''.join(INV.get(c, '?') for c in word.split() if c))
    return ' '.join(words)

# --- Pictografia de exemplo ---
PICTOGRAMA = '-.. . -.-. --- -.. .   .--. .. -.-. - --- --. .-. .- ..-. .. .-'

if __name__ == '__main__':
    print("PICTOGRAMA:", PICTOGRAMA)
    print("DECODIFICADO:", decrypt(PICTOGRAMA))
    print()
    teste = "TEIA COSMOS"
    print("TESTE:", teste, "->", encrypt(teste))
    print("VOLTA:", decrypt(encrypt(teste)))
    print(f"\nMapeamento: {len(MORSE)} símbolos (letras, números, pontuação, acentos PT-BR)")
