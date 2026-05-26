"""
Método gráfico para resolver problemas de PL con 2 variables.
Encuentra los vértices de la región factible y evalúa la FO en cada uno.
"""

import math
import itertools


def _interseccion(r1, r2):
    """
    Calcula la intersección de dos rectas.
    Cada recta: coefs[0]*x + coefs[1]*y = ld
    Retorna (x, y) o None si son paralelas/coincidentes.
    """
    (a1, b1), _, d1 = r1
    (a2, b2), _, d2 = r2

    det = a1 * b2 - a2 * b1
    if abs(det) < 1e-12:
        return None  # Paralelas o coincidentes

    x = (d1 * b2 - d2 * b1) / det
    y = (a1 * d2 - a2 * d1) / det
    return (x, y)


def _punto_en_recta(punto, r):
    """Verifica si un punto está exactamente sobre la recta de la restricción"""
    (a, b), _, d = r
    return abs(a * punto[0] + b * punto[1] - d) < 1e-10


def resolver_grafico(problema):
    """
    Resuelve un problema de PL de 2 variables por método gráfico.
    Retorna un dict con:
      - 'solucion': (x, y) óptimo
      - 'valor_fo': valor óptimo de FO
      - 'vertices': lista de vértices factibles
      - 'tipo_solucion': tipo de solución encontrada
      - 'mensaje': descripción textual
    """
    if problema.num_vars != 2:
        return {
            'solucion': None,
            'valor_fo': None,
            'vertices': [],
            'tipo_solucion': 'error',
            'mensaje': "El método gráfico solo funciona con 2 variables."
        }

    # Restricciones de no negatividad: x >= 0, y >= 0
    # Las modelamos como x >= 0 (1*x + 0*y >= 0) y y >= 0 (0*x + 1*y >= 0)
    restricciones = problema.restricciones.copy()

    # Si no se incluyeron explícitamente, agregamos x>=0, y>=0
    tiene_x0 = any(
        abs(r[0][0] - 1) < 1e-12 and abs(r[0][1]) < 1e-12 and r[1] == '>='
        for r in restricciones
    )
    tiene_y0 = any(
        abs(r[0][0]) < 1e-12 and abs(r[0][1] - 1) < 1e-12 and r[1] == '>='
        for r in restricciones
    )
    if not tiene_x0:
        restricciones.append(([1, 0], '>=', 0))
    if not tiene_y0:
        restricciones.append(([0, 1], '>=', 0))

    # Convertir cada restricción a forma de igualdad para encontrar intersecciones
    rectas = []
    for coefs, signo, ld in restricciones:
        rectas.append((coefs, signo, ld))

    # Encontrar todos los puntos de intersección entre pares de rectas
    vertices_candidatos = []
    for r1, r2 in itertools.combinations(rectas, 2):
        pto = _interseccion(r1, r2)
        if pto is not None:
            vertices_candidatos.append(pto)

    # También considerar intersecciones con cada recta y los ejes
    # (los ejes ya están en restricciones como x>=0 e y>=0)

    # Filtrar puntos duplicados
    vertices_unicos = []
    tol = 1e-8
    for p in vertices_candidatos:
        if not any(abs(p[0] - u[0]) < tol and abs(p[1] - u[1]) < tol for u in vertices_unicos):
            vertices_unicos.append(p)

    # Verificar cuáles satisfacen TODAS las restricciones (factibles)
    vertices_factibles = []
    for v in vertices_unicos:
        factible = True
        for coefs, signo, ld in restricciones:
            valor = coefs[0] * v[0] + coefs[1] * v[1]
            if signo == '<=' and valor > ld + tol:
                factible = False
                break
            elif signo == '>=' and valor < ld - tol:
                factible = False
                break
            elif signo == '=' and abs(valor - ld) > tol:
                factible = False
                break
        if factible:
            vertices_factibles.append(v)

    # Detectar no acotamiento: si hay vértices factibles, la región podría ser acotada
    # También podríamos tener región vacía (infactible)
    if not vertices_factibles:
        return {
            'solucion': None,
            'valor_fo': None,
            'vertices': [],
            'tipo_solucion': 'infactible',
            'mensaje': "El problema es infactible. No existe región factible."
        }

    # Evaluar FO en cada vértice factible
    valores = []
    for v in vertices_factibles:
        z = problema.evaluar_en_punto(v)
        valores.append((v, z))

    # Determinar óptimo según tipo (max o min)
    if problema.tipo == 'max':
        mejor = max(valores, key=lambda x: x[1])
        tipo_sol = 'optimo_unico' if len([v for v in valores if abs(v[1] - mejor[1]) < 1e-10]) == 1 else 'multiples_soluciones'
    else:
        mejor = min(valores, key=lambda x: x[1])
        tipo_sol = 'optimo_unico' if len([v for v in valores if abs(v[1] - mejor[1]) < 1e-10]) == 1 else 'multiples_soluciones'

    # Verificar no acotamiento (región abierta donde FO puede crecer/decrecer sin límite)
    # Detectamos si hay una arista que se extiende al infinito en dirección favorable
    if _detectar_no_acotamiento(problema, restricciones, vertices_factibles):
        return {
            'solucion': mejor[0],
            'valor_fo': mejor[1],
            'vertices': vertices_factibles,
            'tipo_solucion': 'no_acotado',
            'mensaje': "El problema es no acotado. La función objetivo puede tomar valores "
                       f"{'mayores' if problema.tipo == 'max' else 'menores'} sin límite."
        }

    mensaje = (
        f"Solución óptima encontrada.\n"
        f"Variables: x₁ = {mejor[0][0]:.4f}, x₂ = {mejor[0][1]:.4f}\n"
        f"Valor óptimo de Z = {mejor[1]:.4f}\n"
    )

    if tipo_sol == 'multiples_soluciones':
        mensaje += "\n⚠️  El problema tiene múltiples soluciones óptimas (una arista completa es óptima)."

    return {
        'solucion': mejor[0],
        'valor_fo': mejor[1],
        'vertices': vertices_factibles,
        'tipo_solucion': tipo_sol,
        'mensaje': mensaje
    }


def _detectar_no_acotamiento(problema, restricciones, vertices):
    """
    Detecta si el problema es no acotado.
    Si hay al menos un vértice factible pero la región se abre en dirección de mejora,
    el problema podría ser no acotado. Para simplificar, si la región tiene vertices
    que están en rectas de tipo '>=', es posible que sea no acotada.
    """
    # Método simple: si solo hay restricciones '>=' (además de no negatividad)
    # y no hay '<=', la región es abierta y probablemente no acotada
    tiene_acotacion = any(s == '<=' for _, s, _ in restricciones)

    # También detectamos si algún vértice tiene coordenadas muy grandes
    coord_max = max(max(abs(v[0]), abs(v[1])) for v in vertices) if vertices else 0
    if coord_max > 1e6:
        return True

    return not tiene_acotacion