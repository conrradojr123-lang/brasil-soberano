# morse_cipher.py
# Cifra Morse com mapeamento completo PT-BR
# Criado em 18/12/2026

MORSE = {
    'A': '.-',    'B': '-...',  'C': '-.-.',  'D': '-..',   'E': '.',
    'F': '..-.',  'G': '--.',   'H': '....',  'I': '..',    'J': '.---',
    'K': '-.-',   'L': '.-..',  'M': '--',    'N': '-.',    'O': '---',
    'P': '.--.',  'Q': '--.-',  'R': '.-.',   'S': '...',   'T': '-',
    'U': '..-',   'V': '...-',  'W': '.--',   'X': '-..-',  'Y': '-.--",
    'Z': '--..',  '0': '-----', '1': '.----', '2': '..---', '3': '...--', '4': '....-',
    '5': '.....', '6': '-....', '7': '--...', '8': '---..', '9': '----.',
    '.': '.-.-.-', ',': '--..--', '?': '..--..', "'": '.----.',
    '!': '-.-.--', '/': '-..-.',  '(': '-.--.',  ')': '-.--.-",
    '&': '.-...',  ':': '---...', ';': '-.-.-.', '=': '-...-',
    '+': '.-.-.',  '-': '-....-', '_': '..--.-', '"': '.-..-.',
    '$': '...-..-', '@': '.--.-.',
    # Acentos brasileiros
    'Á': '.--.-',  'É': '..-..',  'Í': '..',    'Ó': '---',   'Ú': '..--',   'Ã': '--.-',   'Õ': '---.',   'Ç': '-.-..',   'Â': '.-.-',   'Ê': '.-.-.',  'Ô': '---.',
}

INV = {v: k for k, v in MORSE.items()}

# Pictografia: cada símbolo Morse vira um glifo único
PICTO = {
    '.': '●', '-': '■', ' ': '·', '/': '◆'
}
PICTO_INV = {v: k for k, v in PICTO.items()}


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


def pictografar(morse: str) -> str:
    """Converte código Morse em pictograma (glifos)."""
    out = []
    for ch in morse:
        out.append(PICTO.get(ch, ch))
    return ''.join(out)


def adesignar(pictograma: str) -> str:
    """Converte pictograma de volta para código Morse."""
    out = []
    for ch in pictograma:
        out.append(PICTO_INV.get(ch, ch))
    return ''.join(out)


# --- Pictografia de exemplo ---
PICTOGRAMA = pictografar(encrypt('DECÓDEPÍCTÓGRAFÍA'))

if __name__ == '__main__':
    print("PICTOGRAMA:", PICTOGRAMA)
    print("ADESPITOGRAFADO:", adesignar(PICTOGRAMA))
    print("DECODIFICADO:", decrypt(adesignar(PICTOGRAMA)))
    print()
    teste = "TEIA COSMOS"
    m = encrypt(teste)
    p = pictografar(m)
    print("TESTE:", teste, "->", m)
    print("PICTO:", p)
    print("VOLTA MORSE:", adesignar(p))
    print("VOLTA TEXTO:", decrypt(adesignar(p)))
    print(f"\nMapeamento: {len(MORSE)} símbolos Morse, {len(PICTO)} glifos pictográficos")
