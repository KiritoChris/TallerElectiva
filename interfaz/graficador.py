"""
Módulo para graficar la región factible y la solución óptima
de un problema de PL con 2 variables usando matplotlib.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches

# Intentar usar backend que no bloquee
import matplotlib
matplotlib.use('TkAgg')


def graficar(problema, resultado):
    """
    Genera la gráfica del problema de PL con 2 variables.
    Muestra: región factible, vértices, rectas de restricciones,
    solución óptima y curva de nivel de la FO.
    """
    if problema.num_vars != 2:
        print("No se puede graficar: se requieren exactamente 2 variables.")
        return

    restricciones = problema.restricciones.copy()

    # Agregar no negatividad si no están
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

    # Determinar límites del gráfico
    # Buscar el máximo RHS entre restricciones <= para acotar
    max_rhs = 0
    for _, signo, ld in restricciones:
        if signo == '<=' and ld > max_rhs:
            max_rhs = ld

    # Si hay vértices factibles, usarlos para dimensionar
    vertices = resultado.get('vertices', [])
    if vertices:
        x_max = max(max(v[0] for v in vertices), 1) * 1.3
        y_max = max(max(v[1] for v in vertices), 1) * 1.3
    else:
        x_max = max(max_rhs * 1.5, 10)
        y_max = max(max_rhs * 1.5, 10)

    # Limitar a un máximo razonable para visualización
    x_max = min(x_max, 100)
    y_max = min(y_max, 100)

    # Crear la malla
    delta = max(x_max, y_max) / 200
    x_vals = np.arange(0, x_max + delta, delta)
    y_vals = np.arange(0, y_max + delta, delta)
    X, Y = np.meshgrid(x_vals, y_vals)

    # Configurar la figura
    plt.figure(figsize=(10, 8))
    ax = plt.gca()

    # Determinar la región factible como una máscara
    mascara = np.ones_like(X, dtype=bool)
    for coefs, signo, ld in restricciones:
        valor_izq = coefs[0] * X + coefs[1] * Y
        if signo == '<=':
            mascara = mascara & (valor_izq <= ld + 1e-6)
        elif signo == '>=':
            mascara = mascara & (valor_izq >= ld - 1e-6)
        else:  # '='
            mascara = mascara & (np.abs(valor_izq - ld) < delta * 2)

    # Pintar la región factible
    if np.any(mascara):
        ax.imshow(mascara, extent=(0, x_max, 0, y_max),
                  origin='lower', cmap='Greens', alpha=0.3,
                  aspect='auto')

    # Dibujar cada restricción como línea
    colores = plt.cm.Set1(np.linspace(0, 1, len(restricciones)))
    for i, (coefs, signo, ld) in enumerate(restricciones):
        a, b = coefs
        x_line = np.array([0, x_max])

        if abs(b) > 1e-10:
            y_line = (ld - a * x_line) / b
        elif abs(a) > 1e-10:
            # Recta vertical
            x_line = np.array([ld / a, ld / a])
            y_line = np.array([0, y_max])
        else:
            continue

        # Recortar al rango visible
        mask = (y_line >= -1e-6) & (y_line <= y_max + 1e-6)
        if np.any(mask):
            # Determinar estilo según signo
            if signo == '<=':
                estilo = '--'
            elif signo == '>=':
                estilo = '-.'
            else:
                estilo = '-'

            ax.plot(x_line[mask], y_line[mask], estilo,
                    color=colores[i], linewidth=1.5,
                    label=f"${a}x₁ + {b}x₂ {signo} {ld}$")

    # Marcar los vértices factibles
    if vertices:
        xs = [v[0] for v in vertices]
        ys = [v[1] for v in vertices]
        ax.scatter(xs, ys, color='blue', s=50, zorder=5,
                   label='Vértices factibles')

    # Marcar la solución óptima
    sol = resultado.get('solucion')
    if sol:
        ax.scatter(sol[0], sol[1], color='red', s=150,
                   marker='*', zorder=10, label='Solución óptima')

        # Dibujar curva de nivel de la FO en el punto óptimo
        z_opt = resultado.get('valor_fo', 0)
        if abs(z_opt) > 1e-10:
            a_fo, b_fo = problema.coef_fo
            x_line = np.array([0, x_max])
            if abs(b_fo) > 1e-10:
                y_line = (z_opt - a_fo * x_line) / b_fo
                mask = (y_line >= -1e-6) & (y_line <= y_max + 1e-6)
                if np.any(mask):
                    ax.plot(x_line[mask], y_line[mask], 'k-.',
                            linewidth=1, alpha=0.7,
                            label=f'Z = {z_opt:.2f}')

    # Configurar ejes
    ax.set_xlim(0, x_max)
    ax.set_ylim(0, y_max)
    ax.set_xlabel('$x_1$', fontsize=12)
    ax.set_ylabel('$x_2$', fontsize=12)
    ax.set_title('Método Gráfico - Programación Lineal', fontsize=14)
    ax.grid(True, alpha=0.3)
    ax.axhline(0, color='black', linewidth=0.5)
    ax.axvline(0, color='black', linewidth=0.5)

    # Leyenda
    ax.legend(loc='upper right', fontsize=8)

    # Mostrar resultado en el título
    tipo_sol = resultado.get('tipo_solucion', '')
    if tipo_sol == 'optimo_unico':
        ax.set_title(f'Solución Óptima: x₁={sol[0]:.2f}, x₂={sol[1]:.2f}, Z={resultado["valor_fo"]:.2f}',
                     fontsize=12)
    elif tipo_sol == 'infactible':
        ax.set_title('Problema Infactible - No hay región factible', fontsize=12, color='red')
    elif tipo_sol == 'no_acotado':
        ax.set_title('Problema No Acotado', fontsize=12, color='red')

    plt.tight_layout()
    plt.show()


def graficar_desde_consola(problema, resultado):
    """Wrapper para graficar desde la consola"""
    try:
        graficar(problema, resultado)
    except Exception as e:
        print(f"Error al generar la gráfica: {e}")
        print("Asegúrate de tener matplotlib instalado.")