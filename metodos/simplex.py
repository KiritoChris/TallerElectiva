"""
Método simplex para resolver problemas de PL.
Implementación básica con tablas simplex y detección de casos especiales.
Soporta: maximización, minimización, ≤, ≥, = restricciones.
Usa el método de la gran M para restricciones ≥ y =.
"""

import numpy as np


def resolver_simplex(problema):
    """
    Resuelve un problema de PL usando el método simplex.
    Retorna un dict con:
      - 'solucion': lista con valores óptimos de variables
      - 'valor_fo': valor óptimo de la FO
      - 'tablas': lista de tablas (cada iteración)
      - 'tipo_solucion': tipo de solución
      - 'mensaje': descripción textual
    """
    m = problema.num_restr
    n = problema.num_vars

    # Construir la tabla inicial
    # Formato: variables de decisión + holgura + exceso + artificial + Z + RHS
    coef_fo = problema.coef_fo.copy()

    # Paso 1: Convertir todas las restricciones a forma de igualdad
    # Contamos holguras, excesos y artificiales necesarias
    num_holgura = 0
    num_exceso = 0
    num_artificial = 0

    for _, signo, _ in problema.restricciones:
        if signo == '<=':
            num_holgura += 1
        elif signo == '>=':
            num_exceso += 1
            num_artificial += 1
        else:  # '='
            num_artificial += 1

    total_vars = n + num_holgura + num_exceso + num_artificial
    M = 1e6  # Penalización gran M

    # Construir matriz de coeficientes
    A = np.zeros((m, total_vars))
    rhs = np.zeros(m)
    holgura_idx = 0
    exceso_idx = 0
    artificial_idx = 0

    for i, (coefs, signo, ld) in enumerate(problema.restricciones):
        for j in range(n):
            A[i, j] = coefs[j]

        if signo == '<=':
            A[i, n + holgura_idx] = 1
            holgura_idx += 1
        elif signo == '>=':
            A[i, n + num_holgura + exceso_idx] = -1  # exceso
            A[i, n + num_holgura + num_exceso + artificial_idx] = 1  # artificial
            artificial_idx += 1
            exceso_idx += 1
        else:  # '='
            A[i, n + num_holgura + num_exceso + artificial_idx] = 1  # artificial
            artificial_idx += 1

        rhs[i] = ld

    # Construir fila Z (coeficientes de la FO)
    # Para max: Z - Σ(cj * xj) = 0
    # Para min: convertimos a max negando FO
    if problema.tipo == 'min':
        coef_fo = [-c for c in coef_fo]

    costo_reducido = np.zeros(total_vars)
    for j in range(n):
        costo_reducido[j] = -coef_fo[j]

    # Variables artificiales tienen penalización -M en max (gran M)
    for j in range(num_artificial):
        costo_reducido[n + num_holgura + num_exceso + j] = -M if problema.tipo == 'max' else M

    # Eliminar M de la fila Z para variables artificiales básicas
    # Las variables artificiales deben ser básicas inicialmente
    base_indices = []
    holgura_idx = 0
    exceso_idx = 0
    artificial_idx = 0

    for i, (_, signo, _) in enumerate(problema.restricciones):
        if signo == '<=':
            base_indices.append(n + holgura_idx)
            holgura_idx += 1
        elif signo == '>=':
            base_indices.append(n + num_holgura + num_exceso + artificial_idx)
            artificial_idx += 1
            exceso_idx += 1
        else:  # '='
            base_indices.append(n + num_holgura + num_exceso + artificial_idx)
            artificial_idx += 1

    # Hacer que los costos reducidos de las básicas sean cero
    # usando operaciones de fila
    tabla = np.vstack([np.hstack([costo_reducido.reshape(1, -1), np.array([[0]])]),
                       np.hstack([A, rhs.reshape(-1, 1)])])

    # Para cada variable artificial en la base, eliminar M de la fila Z
    for idx in base_indices:
        if idx >= n + num_holgura + num_exceso:
            # Es una variable artificial
            col = idx
            # Encontrar la fila donde esta variable es básica (tiene 1)
            for fila in range(1, m + 1):
                if abs(tabla[fila, col] - 1) < 1e-10:
                    # Multiplicar por M y sumar a fila Z
                    factor = M if problema.tipo == 'max' else -M
                    tabla[0, :] += factor * tabla[fila, :]
                    break

    tablas = [tabla.copy()]

    # Almacenar info de columnas básicas para cada iteración
    sol_actual = _obtener_solucion_base(tabla, n, total_vars)

    # Iteraciones del simplex
    max_iter = 100
    for it in range(max_iter):
        # Encontrar variable entrante (más negativa en fila Z para max)
        fila_z = tabla[0, :-1]

        # Si minimización original, necesitamos el negativo de FO convertida
        col_entrante = np.argmin(fila_z)

        # Criterio de optimalidad
        if fila_z[col_entrante] >= -1e-10:
            # Óptimo encontrado
            break

        # Prueba del cociente mínimo
        col_rhs = tabla[1:, -1]
        col_pivot = tabla[1:, col_entrante]

        cocientes = []
        for i in range(m):
            if col_pivot[i] > 1e-10:
                cocientes.append(col_rhs[i] / col_pivot[i])
            else:
                cocientes.append(np.inf)

        # Verificar no acotamiento
        if all(c == np.inf for c in cocientes):
            return {
                'solucion': None,
                'valor_fo': None,
                'tablas': tablas,
                'tipo_solucion': 'no_acotado',
                'mensaje': "El problema es no acotado. La función objetivo puede aumentar sin límite."
            }

        fila_saliente = np.argmin(cocientes)

        # Pivoteo
        pivote = tabla[fila_saliente + 1, col_entrante]
        tabla[fila_saliente + 1, :] /= pivote

        for i in range(m + 1):
            if i != fila_saliente + 1:
                factor = tabla[i, col_entrante]
                tabla[i, :] -= factor * tabla[fila_saliente + 1, :]

        tablas.append(tabla.copy())
        sol_actual = _obtener_solucion_base(tabla, n, total_vars)

    # Extraer solución
    sol_vars = np.zeros(n)
    for j in range(n):
        # Encontrar si la variable está en la base
        col = tabla[1:, j]
        if np.sum(np.abs(col - 1) < 1e-10) == 1 and np.sum(np.abs(col) > 1e-10) == 1:
            fila_base = np.where(np.abs(col - 1) < 1e-10)[0][0]
            sol_vars[j] = tabla[fila_base + 1, -1]
        else:
            sol_vars[j] = 0

    # Valor de la FO (en la tabla está el negativo para max)
    valor_fo = tabla[0, -1]
    if problema.tipo == 'min':
        valor_fo = -valor_fo

    # Verificar si hay variables artificiales en la base con valor > 0 (infactibilidad)
    for j in range(num_artificial):
        col_idx = n + num_holgura + num_exceso + j
        col = tabla[1:, col_idx]
        if np.sum(np.abs(col - 1) < 1e-10) == 1:
            fila_base = np.where(np.abs(col - 1) < 1e-10)[0][0]
            if abs(tabla[fila_base + 1, -1]) > 1e-6:
                return {
                    'solucion': None,
                    'valor_fo': None,
                    'tablas': tablas,
                    'tipo_solucion': 'infactible',
                    'mensaje': "El problema es infactible. Variables artificiales no pudieron salir de la base."
                }

    # Verificar múltiples soluciones (costos reducidos cero para variables no básicas)
    tiene_multiples = False
    for j in range(total_vars):
        if abs(tabla[0, j]) < 1e-10:
            col = tabla[1:, j]
            if not (np.sum(np.abs(col - 1) < 1e-10) == 1 and np.sum(np.abs(col) > 1e-10) == 1):
                tiene_multiples = True
                break

    mensaje = (
        f"Solución óptima encontrada en {len(tablas) - 1} iteraciones.\n"
        f"Variables:\n"
    )
    for i in range(n):
        mensaje += f"  x{i + 1} = {sol_vars[i]:.4f}\n"
    mensaje += f"Valor óptimo de Z = {valor_fo:.4f}\n"

    tipo_sol = 'optimo_unico'
    if tiene_multiples:
        tipo_sol = 'multiples_soluciones'
        mensaje += "\n⚠️  El problema tiene múltiples soluciones óptimas."

    return {
        'solucion': sol_vars.tolist(),
        'valor_fo': valor_fo,
        'tablas': tablas,
        'tipo_solucion': tipo_sol,
        'mensaje': mensaje
    }


def _obtener_solucion_base(tabla, n, total_vars):
    """Obtiene la solución básica actual"""
    m = tabla.shape[0] - 1
    sol = np.zeros(total_vars)
    for j in range(total_vars):
        col = tabla[1:, j]
        if np.sum(np.abs(col - 1) < 1e-10) == 1 and np.sum(np.abs(col) > 1e-10) == 1:
            fila_base = np.where(np.abs(col - 1) < 1e-10)[0][0]
            sol[j] = tabla[fila_base + 1, -1]
    return sol


def mostrar_tabla(tabla, n, num_holgura, num_exceso, num_artificial):
    """Convierte una tabla simplex a string para visualización"""
    total_vars = n + num_holgura + num_exceso + num_artificial

    headers = []
    for i in range(n):
        headers.append(f"x{i + 1}")
    for i in range(num_holgura):
        headers.append(f"h{i + 1}")
    for i in range(num_exceso):
        headers.append(f"e{i + 1}")
    for i in range(num_artificial):
        headers.append(f"a{i + 1}")
    headers.append("RHS")

    # Formatear tabla
    lines = []
    # Cabecera
    header_line = " │ ".join(f"{h:>8}" for h in headers)
    lines.append(header_line)
    lines.append("-" * len(header_line))

    # Fila Z
    z_line = " │ ".join(f"{tabla[0, j]:>8.2f}" for j in range(total_vars + 1))
    lines.append(f"Z │ {z_line}")

    # Filas de restricciones
    for i in range(1, tabla.shape[0]):
        r_line = " │ ".join(f"{tabla[i, j]:>8.2f}" for j in range(total_vars + 1))
        lines.append(f"  │ {r_line}")

    return "\n".join(lines)