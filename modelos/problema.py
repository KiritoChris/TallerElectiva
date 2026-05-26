"""
Clase que representa un modelo de Programación Lineal.
Almacena función objetivo, restricciones, tipo de optimización y signos.
"""

class ProblemaPL:
    def __init__(self):
        self.tipo = None          # 'max' o 'min'
        self.num_vars = 0
        self.coef_fo = []         # Coeficientes de la función objetivo
        self.restricciones = []   # Lista de tuplas (coeficientes, signo, lado_derecho)
        self.num_restr = 0

    def configurar_maximizar(self, coef_fo):
        """Configura el problema como maximización"""
        self.tipo = 'max'
        self.coef_fo = coef_fo
        self.num_vars = len(coef_fo)

    def configurar_minimizar(self, coef_fo):
        """Configura el problema como minimización"""
        self.tipo = 'min'
        self.coef_fo = coef_fo
        self.num_vars = len(coef_fo)

    def agregar_restriccion(self, coeficientes, signo, lado_derecho):
        """
        Agrega una restricción al modelo.
        coeficientes: lista de coeficientes de las variables
        signo: '<=' , '>=' , '='
        lado_derecho: valor del lado derecho (float)
        """
        self.restricciones.append((coeficientes, signo, float(lado_derecho)))
        self.num_restr = len(self.restricciones)

    def mostrar_modelo(self):
        """Devuelve una representación del modelo como string"""
        if not self.coef_fo or not self.restricciones:
            return "Modelo incompleto. Falta función objetivo o restricciones."

        tipo_str = "Maximizar" if self.tipo == 'max' else "Minimizar"
        vars_str = [f"x{i+1}" for i in range(self.num_vars)]

        # Función objetivo
        fo_terms = []
        for i, c in enumerate(self.coef_fo):
            signo = "+" if c >= 0 and i > 0 else ""
            fo_terms.append(f"{signo}{c}{vars_str[i]}")
        fo_str = " ".join(fo_terms)

        modelo = f"=== MODELO DE PROGRAMACIÓN LINEAL ===\n"
        modelo += f"Tipo: {tipo_str}\n\n"
        modelo += f"F.O.: Z = {fo_str}\n\n"
        modelo += "Sujeto a:\n"

        for coefs, signo, ld in self.restricciones:
            terms = []
            for i, c in enumerate(coefs):
                s = "+" if c >= 0 and i > 0 else ""
                if c == 0 and i > 0:
                    continue
                terms.append(f"{s}{c}{vars_str[i]}")
            restr_str = " ".join(terms)
            modelo += f"  {restr_str} {signo} {ld}\n"

        modelo += f"\nVariables: {', '.join(vars_str)} >= 0"
        return modelo

    def evaluar_en_punto(self, punto):
        """Evalúa la función objetivo en un punto dado"""
        return sum(c * punto[i] for i, c in enumerate(self.coef_fo))

    def es_factible(self, punto, tolerancia=1e-10):
        """Verifica si un punto satisface todas las restricciones"""
        for coefs, signo, ld in self.restricciones:
            valor = sum(coefs[i] * punto[i] for i in range(len(coefs)))
            if signo == '<=' and valor > ld + tolerancia:
                return False
            elif signo == '>=' and valor < ld - tolerancia:
                return False
            elif signo == '=' and abs(valor - ld) > tolerancia:
                return False
        return all(p >= -tolerancia for p in punto)