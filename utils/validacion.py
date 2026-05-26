"""
Funciones de validación de entrada del usuario.
"""

def validar_numero(texto):
    """Intenta convertir texto a float. Retorna (True, valor) o (False, mensaje_error)"""
    texto = texto.strip().replace(',', '.')
    try:
        valor = float(texto)
        return True, valor
    except ValueError:
        return False, f"'{texto}' no es un número válido."

def validar_entero_positivo(texto):
    """Intenta convertir texto a entero positivo. Retorna (True, valor) o (False, mensaje_error)"""
    texto = texto.strip()
    try:
        valor = int(texto)
        if valor <= 0:
            return False, "Debe ingresar un número entero positivo."
        return True, valor
    except ValueError:
        return False, f"'{texto}' no es un entero válido."

def validar_signo(texto):
    """Valida que el signo sea <=, >= o ="""
    texto = texto.strip()
    if texto in ('<=', '>=', '='):
        return True, texto
    return False, "Signo inválido. Use: <=, >= o ="

def validar_tipo(texto):
    """Valida que el tipo sea max o min"""
    texto = texto.strip().lower()
    if texto in ('max', 'min', 'maximizar', 'minimizar', '1', '2'):
        return True, texto
    return False, "Tipo inválido. Use 'max' o 'min'."

def parsear_coeficientes(texto, esperados):
    """
    Parsea una línea con coeficientes separados por espacios.
    Retorna (True, [coeficientes]) o (False, mensaje_error)
    """
    partes = texto.strip().split()
    if len(partes) != esperados:
        return False, f"Se esperaban {esperados} coeficientes, pero se ingresaron {len(partes)}."
    coefs = []
    for p in partes:
        ok, val = validar_numero(p)
        if not ok:
            return False, f"Coeficiente '{p}' no es válido."
        coefs.append(val)
    return True, coefs