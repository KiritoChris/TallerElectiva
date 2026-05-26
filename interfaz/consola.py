"""
Interfaz de consola para ingresar modelos de Programación Lineal.
Permite entrada manual o mediante un ejemplo predefinido.
"""

from modelos.problema import ProblemaPL
from utils.validacion import (
    validar_numero, validar_entero_positivo, validar_signo,
    validar_tipo, parsear_coeficientes
)
from metodos.grafico import resolver_grafico
from metodos.simplex import resolver_simplex, mostrar_tabla
from interfaz.graficador import graficar_desde_consola


def mostrar_bienvenida():
    """Muestra el mensaje de bienvenida"""
    print("\n" + "=" * 60)
    print("  PROGRAMA BÁSICO PARA RESOLVER MODELOS DE PROGRAMACIÓN LINEAL")
    print("  Métodos: Gráfico (2 variables) y Simplex (N variables)")
    print("=" * 60)
    print()


def seleccionar_metodo():
    """Menú para seleccionar método de solución"""
    print("\n--- SELECCIÓN DEL MÉTODO DE SOLUCIÓN ---")
    print("1. Método Gráfico (requiere 2 variables)")
    print("2. Método Simplex (N variables, hasta 4 restricciones)")
    print("3. Ambos métodos (si es posible)")
    while True:
        opcion = input("\nSeleccione una opción (1/2/3): ").strip()
        if opcion in ('1', '2', '3'):
            return int(opcion)
        print("Opción inválida. Intente de nuevo.")


def ingresar_problema():
    """
    Guía al usuario para ingresar un modelo de PL paso a paso.
    Retorna un objeto ProblemaPL.
    """
    p = ProblemaPL()

    print("\n--- INGRESO DEL MODELO ---")

    # Tipo de optimización
    while True:
        tipo = input("Tipo de problema (max/min): ").strip().lower()
        if tipo in ('max', 'maximizar', '1'):
            p.tipo = 'max'
            break
        elif tipo in ('min', 'minimizar', '2'):
            p.tipo = 'min'
            break
        print("Ingrese 'max' para maximizar o 'min' para minimizar.")

    # Número de variables
    while True:
        resp = input("Número de variables (2 para gráfico, hasta 4 para simplex): ").strip()
        ok, val = validar_entero_positivo(resp)
        if ok:
            if 2 <= val <= 4:
                p.num_vars = val
                break
            else:
                print("El programa acepta entre 2 y 4 variables.")
        else:
            print(val)

    # Función objetivo
    print(f"\nIngrese los {p.num_vars} coeficientes de la FUNCIÓN OBJETIVO separados por espacio.")
    print(f"Ejemplo: 3 2  (para Z = 3x₁ + 2x₂)")

    while True:
        texto = input("Coeficientes FO: ").strip()
        ok, coefs = parsear_coeficientes(texto, p.num_vars)
        if ok:
            p.coef_fo = coefs
            break
        print(coefs)

    # Número de restricciones
    while True:
        resp = input(f"\nNúmero de restricciones (1-4): ").strip()
        ok, val = validar_entero_positivo(resp)
        if ok and 1 <= val <= 4:
            num_restr = val
            break
        print("Debe ingresar entre 1 y 4 restricciones.")

    # Cada restricción
    print(f"\nIngrese cada restricción. Formato: coeficientes | signo | RHS")
    print(f"Ejemplo: 1 2 <= 8  (para: 1x₁ + 2x₂ <= 8)")
    print(f"Signos válidos: <=, >=, =")

    for i in range(num_restr):
        print(f"\n--- Restricción {i + 1} ---")
        while True:
            coefs_ok = False
            while not coefs_ok:
                texto_coef = input(f"  Coeficientes ({p.num_vars} valores): ").strip()
                coefs_ok, coefs = parsear_coeficientes(texto_coef, p.num_vars)
                if not coefs_ok:
                    print(f"  {coefs}")

            signo_ok = False
            while not signo_ok:
                texto_signo = input("  Signo (<= / >= / =): ").strip()
                signo_ok, signo = validar_signo(texto_signo)
                if not signo_ok:
                    print(f"  {signo}")

            rhs_ok = False
            while not rhs_ok:
                texto_rhs = input("  RHS (lado derecho): ").strip()
                rhs_ok, rhs = validar_numero(texto_rhs)
                if not rhs_ok:
                    print(f"  {rhs}")

            p.agregar_restriccion(coefs, signo, rhs)
            break

    return p


def mostrar_resultados(problema, resultado, metodo_usado):
    """Muestra los resultados de la solución"""
    print("\n" + "=" * 60)
    print("  RESULTADOS")
    print("=" * 60)
    print()

    # Mostrar modelo
    print(problema.mostrar_modelo())
    print()

    # Mostrar solución
    print("--- SOLUCIÓN ---")
    print(resultado['mensaje'])
    print()

    # Mostrar tablas del simplex (si aplica)
    if metodo_usado == 'simplex' or metodo_usado == 'ambos':
        tablas = resultado.get('tablas')
        if tablas:
            print("--- ITERACIONES DEL SIMPLEX ---")
            # Contar variables auxiliares
            num_holgura = sum(1 for _, s, _ in problema.restricciones if s == '<=')
            num_exceso = sum(1 for _, s, _ in problema.restricciones if s == '>=')
            num_artificial = sum(1 for _, s, _ in problema.restricciones if s in ('>=', '='))

            for idx, t in enumerate(tablas):
                print(f"\nIteración {idx} (tabla):")
                print(mostrar_tabla(t, problema.num_vars, num_holgura,
                                    num_exceso, num_artificial))
            print()

    # Conclusión final
    print("--- CONCLUSIÓN ---")
    tipo = resultado['tipo_solucion']
    if tipo == 'optimo_unico':
        sol = resultado['solucion']
        if sol:
            vars_str = ", ".join(f"x{i+1} = {sol[i]:.4f}" for i in range(len(sol)))
            print(f"✅ El problema tiene una solución óptima única:")
            print(f"   {vars_str}")
            print(f"   Valor óptimo de Z = {resultado['valor_fo']:.4f}")
    elif tipo == 'infactible':
        print("❌ El problema es INFACTIBLE. No existe solución que cumpla todas las restricciones.")
    elif tipo == 'no_acotado':
        print("⚠️  El problema es NO ACOTADO. La función objetivo puede tomar valores infinitos.")
    elif tipo == 'multiples_soluciones':
        sol = resultado['solucion']
        if sol:
            vars_str = ", ".join(f"x{i+1} = {sol[i]:.4f}" for i in range(len(sol)))
            print(f"⚠️  El problema tiene MÚLTIPLES soluciones óptimas:")
            print(f"   Una de ellas: {vars_str}")
            print(f"   Valor óptimo de Z = {resultado['valor_fo']:.4f}")
    print()


def mostrar_menu_grafico():
    """Pregunta si se desea ver la gráfica"""
    while True:
        resp = input("¿Desea ver la gráfica del problema? (s/n): ").strip().lower()
        if resp in ('s', 'si', 'sí', 'y', 'yes'):
            return True
        elif resp in ('n', 'no', 'not'):
            return False
        print("Responda 's' o 'n'.")


def elegir_ejemplo():
    """Ofrece usar un ejemplo predefinido"""
    while True:
        resp = input("\n¿Desea usar un ejemplo predefinido? (s/n): ").strip().lower()
        if resp in ('s', 'si', 'sí', 'y', 'yes'):
            return True
        elif resp in ('n', 'no', 'not'):
            return False
        print("Responda 's' o 'n'.")


def cargar_ejemplo(num_ejemplo=1):
    """
    Carga un problema de ejemplo.
    Retorna un ProblemaPL y el método recomendado.
    """
    if num_ejemplo == 1:
        # Ejemplo 1: Maximización (2 variables, método gráfico)
        p = ProblemaPL()
        p.configurar_maximizar([3, 2])
        p.agregar_restriccion([2, 1], '<=', 8)
        p.agregar_restriccion([1, 2], '<=', 7)
        p.agregar_restriccion([0, 1], '<=', 3)
        return p, "Ejemplo 1: Max Z = 3x₁ + 2x₂ (con 3 restricciones ≤)"

    elif num_ejemplo == 2:
        # Ejemplo 2: Minimización (2 variables)
        p = ProblemaPL()
        p.configurar_minimizar([4, 1])
        p.agregar_restriccion([3, 1], '>=', 6)
        p.agregar_restriccion([1, 2], '>=', 4)
        p.agregar_restriccion([1, 1], '<=', 8)
        return p, "Ejemplo 2: Min Z = 4x₁ + x₂ (restricciones mixtas)"

    elif num_ejemplo == 3:
        # Ejemplo 3: Maximización con simplex (3 variables)
        p = ProblemaPL()
        p.configurar_maximizar([5, 4, 3])
        p.agregar_restriccion([2, 3, 1], '<=', 12)
        p.agregar_restriccion([4, 1, 2], '<=', 10)
        p.agregar_restriccion([3, 4, 2], '<=', 24)
        return p, "Ejemplo 3: Max Z = 5x₁ + 4x₂ + 3x₃ (simplex)"

    elif num_ejemplo == 4:
        # Ejemplo 4: Infactible
        p = ProblemaPL()
        p.configurar_maximizar([3, 2])
        p.agregar_restriccion([1, 1], '<=', 5)
        p.agregar_restriccion([1, 1], '>=', 10)
        return p, "Ejemplo 4: Problema IN FACTIBLE (restricciones contradictorias)"

    elif num_ejemplo == 5:
        # Ejemplo 5: Múltiples soluciones
        p = ProblemaPL()
        p.configurar_maximizar([2, 1])
        p.agregar_restriccion([1, 2], '<=', 8)
        p.agregar_restriccion([2, 1], '<=', 10)
        p.agregar_restriccion([0, 1], '<=', 4)
        return p, "Ejemplo 5: Max Z = 2x₁ + x₂ (múltiples soluciones óptimas)"

    else:
        return None, ""


def seleccionar_ejemplo():
    """Muestra los ejemplos disponibles y permite seleccionar uno"""
    print("\n--- EJEMPLOS PREDEFINIDOS ---")
    print("1. Max Z = 3x₁ + 2x₂  (3 restricciones ≤) - solución única")
    print("2. Min Z = 4x₁ + x₂  (restricciones mixtas)")
    print("3. Max Z = 5x₁ + 4x₂ + 3x₃  (simplex)")
    print("4. Problema INFACTIBLE")
    print("5. Múltiples soluciones óptimas")

    while True:
        resp = input("\nSeleccione ejemplo (1-5): ").strip()
        if resp in ('1', '2', '3', '4', '5'):
            return int(resp)
        print("Opción inválida.")


def ejecutar():
    """Función principal de la interfaz de consola"""
    mostrar_bienvenida()

    # Elegir entre ejemplo o ingreso manual
    if elegir_ejemplo():
        num_ej = seleccionar_ejemplo()
        problema, desc = cargar_ejemplo(num_ej)
        print(f"\n📋 {desc}")
        print(problema.mostrar_modelo())
        print()

        # Determinar método según ejemplo
        if num_ej in (1, 2, 4, 5):
            metodo = 1  # gráfico
        elif num_ej == 3:
            metodo = 2  # simplex
        else:
            metodo = 1
    else:
        problema = ingresar_problema()
        metodo = seleccionar_metodo()

    # Resolver según método
    print("\n--- RESOLVIENDO... ---")

    resultado_grafico = None
    resultado_simplex = None

    if metodo in (1, 3) and problema.num_vars == 2:
        print("Aplicando método GRÁFICO...")
        resultado_grafico = resolver_grafico(problema)
        mostrar_resultados(problema, resultado_grafico, 'grafico')

        if resultado_grafico['tipo_solucion'] not in ('error',):
            if mostrar_menu_grafico():
                graficar_desde_consola(problema, resultado_grafico)

    if metodo in (2, 3):
        print("Aplicando método SIMPLEX...")
        resultado_simplex = resolver_simplex(problema)
        mostrar_resultados(problema, resultado_simplex, 'simplex')

    if metodo == 3 and problema.num_vars != 2:
        print("\n⚠️  Método gráfico no disponible (se requieren 2 variables).")
        print("   Ejecutando solo método simplex.\n")
        resultado_simplex = resolver_simplex(problema)
        mostrar_resultados(problema, resultado_simplex, 'simplex')

    # Preguntar si desea resolver otro problema
    print("\n" + "-" * 40)
    while True:
        try:
            resp = input("¿Desea resolver otro problema? (s/n): ").strip().lower()
        except EOFError:
            resp = "no"
        if resp in ('s', 'si', 'sí', 'y', 'yes'):
            ejecutar()
            return
        elif resp in ('n', 'no', 'not', ''):
            print("\n¡Gracias por usar el programa!")
            print("Programación Lineal - Trabajo Final\n")
            return
        print("Responda 's' o 'n'.")
