"""Proyecto Backtracking - Técnicas de Programación (Universidad de Caldas).

Cinco ejercicios resueltos con backtracking puro (sin itertools ni filtrado final).
Usa Ctrl+F con estas etiquetas durante la sustentación:
  [SUSTENTACIÓN - RESUMEN]   [SUSTENTACIÓN - CASO BASE]   [SUSTENTACIÓN - DESCARTAR]
  [SUSTENTACIÓN - ELEGIR]    [SUSTENTACIÓN - EXPLORAR]    [SUSTENTACIÓN - DESHACER]
  [SUSTENTACIÓN - CLAVE]
"""

import random  # Solo para generar el tablero inicial aleatorio del Sudoku (Ejercicio 4).
from pathlib import Path  # Permite ubicar 'sopa.txt' junto al .py desde cualquier carpeta.


class ProyectoBacktracking:
    """Configuración, validaciones de consola y los cinco ejercicios de backtracking."""

    # Atributos fijos en SCREAMING_SNAKE_CASE
    ANCHO_MENU = 50
    MIN_CADENA = 1
    MAX_CADENA = 15
    MIN_COMBINACION = 1
    MAX_COMBINACION = 12
    MIN_PARENTESIS = 1
    MAX_PARENTESIS = 8
    TAMANO_SUDOKU = 4
    TAMANO_BLOQUE_SUDOKU = 2
    MIN_CASILLAS_SUDOKU = 4
    MAX_CASILLAS_SUDOKU = 10
    TAMANO_SOPA = 10
    NOMBRE_ARCHIVO_SOPA = "sopa.txt"
    # [SUSTENTACIÓN - CLAVE]: solo 4 vecinos ortogonales (abajo, izq, der, arriba) -> prohíbe diagonales.
    DIRECCIONES_SOPA = ((1, 0), (0, -1), (0, 1), (-1, 0))

    # ------------------------------------------------------------------
    # Validaciones seguras (evitan que el programa se cierre por errores de entrada)
    # ------------------------------------------------------------------

    def pedirEntero(self, mensaje, minimo, maximo):
        """Solicita un entero en [minimo, maximo] repitiendo ante entradas inválidas."""
        while True:
            try:
                numero = int(input(mensaje).strip())
            except ValueError:
                print("Entrada inválida: debe ingresar un número entero.")
                continue

            if minimo <= numero <= maximo:
                return numero
            print(f"Valor fuera de rango: debe ingresar un entero entre {minimo} y {maximo}.")

    def pedirConfirmacion(self, mensaje):
        """Solicita 's' o 'n' por consola y retorna True para 's' o False para 'n'."""
        while True:
            respuesta = input(mensaje).strip().lower()
            if respuesta in ("s", "n"):
                return respuesta == "s"
            print("Entrada inválida: escriba 's' para sí o 'n' para no.")

    def pedirPalabra(self, mensaje):
        """Solicita una palabra no vacía compuesta únicamente por letras."""
        while True:
            palabra = input(mensaje).strip()
            if not palabra:
                print("Entrada inválida: la palabra no puede estar vacía.")
            elif not palabra.isalpha():
                print("Entrada inválida: ingrese solo letras, sin espacios ni números.")
            else:
                return palabra.upper()

    # ==================================================================
    # EJERCICIO 1: CADENAS BINARIAS SIN DOS 1 SEGUIDOS
    # [SUSTENTACIÓN - RESUMEN]: estado = 'cadena_actual' (lista mutable para append/pop);
    # orden lexicográfico al probar "0" antes que "1"; total soluciones = Fibonacci F(n+2).
    # ==================================================================

    def ejecutarCadenasBinarias(self):
        """Pide n, muestra cómo inicia y genera las cadenas binarias sin '11'."""
        print("\n--- Cadenas binarias sin dos 1 seguidos ---")
        largo_objetivo = self.pedirEntero(
            f"Ingrese n ({self.MIN_CADENA} a {self.MAX_CADENA}): ", self.MIN_CADENA, self.MAX_CADENA
        )
        print(f"Empiezo con la cadena vacía y voy agregando 0 o 1 hasta tener {largo_objetivo} caracteres.")

        lista_cadenas = []
        self.buscarCadenasSinUnosSeguidos(largo_objetivo, [], lista_cadenas)

        print(f"\nCadenas válidas ({len(lista_cadenas)}):")
        print(" ".join(lista_cadenas))

    def buscarCadenasSinUnosSeguidos(self, largo_objetivo, cadena_actual, lista_cadenas):
        """Construye cadenas binarias de largo n podando apenas aparece '11'."""
        # [SUSTENTACIÓN - CASO BASE]: guarda la cadena al completar largo n.
        # Si se quita: nunca para en largo n, no guarda nada y cae en RecursionError.
        if len(cadena_actual) == largo_objetivo:
            lista_cadenas.append("".join(cadena_actual))
            return

        for digito in ("0", "1"):
            # [SUSTENTACIÓN - DESCARTAR]: poda '1' si el carácter anterior ya fue '1'.
            # Si se quita: genera las 2^n cadenas completas incluyendo inválidas con '11' (ej. 0110).
            if digito == "1" and cadena_actual and cadena_actual[-1] == "1":
                continue

            # [SUSTENTACIÓN - ELEGIR]: agrega el dígito actual.
            # Si se quita: cadena_actual sigue vacía (len == 0) y provoca RecursionError.
            cadena_actual.append(digito)

            # [SUSTENTACIÓN - EXPLORAR]: avanza recursivamente a la siguiente posición.
            # Si se quita: solo mete y saca en posición 0; lista_cadenas queda vacía.
            self.buscarCadenasSinUnosSeguidos(largo_objetivo, cadena_actual, lista_cadenas)

            # [SUSTENTACIÓN - DESHACER]: retira el último dígito al volver.
            # Si se quita: tras "0000" el '0' queda pegado, pasa a largo 5 (> n) y cae en RecursionError.
            cadena_actual.pop()

    # ==================================================================
    # EJERCICIO 2: COMBINACIONES (ELEGIR k DE n)
    # [SUSTENTACIÓN - RESUMEN]: estado = 'grupo_actual'.
    # [SUSTENTACIÓN - CLAVE]: contador_llamadas = [0] usa lista porque int es inmutable;
    # para n=5, k=3 da 26 llamadas = C(5,0)+C(5,1)+C(5,2)+C(5,3) = 1+5+10+10.
    # ==================================================================

    def ejecutarCombinaciones(self):
        """Pide n y k (con k <= n), muestra disponibles y genera combinaciones."""
        print("\n--- Combinaciones: elegir k de n ---")
        total_numeros = self.pedirEntero("Ingrese n: ", self.MIN_COMBINACION, self.MAX_COMBINACION)
        cantidad_elegir = self.pedirEntero("Ingrese k: ", self.MIN_COMBINACION, total_numeros)

        numeros_disponibles = list(range(1, total_numeros + 1))
        print(f"Números disponibles: {numeros_disponibles}. Empiezo con un grupo vacío y elijo {cantidad_elegir}.")

        lista_grupos = []
        contador_llamadas = [0]
        self.buscarCombinaciones(1, total_numeros, cantidad_elegir, [], lista_grupos, contador_llamadas)

        print(f"\nGrupos ({len(lista_grupos)}):")
        for indice in range(0, len(lista_grupos), 5):
            print("  ".join(str(grupo) for grupo in lista_grupos[indice : indice + 5]))
        print(f"Llamadas a la función recursiva: {contador_llamadas[0]}")

    def buscarCombinaciones(self, inicio, total_numeros, cantidad_elegir, grupo_actual, lista_grupos, contador_llamadas):
        """Genera combinaciones en orden creciente sin repetir elementos ni permutaciones."""
        contador_llamadas[0] += 1

        # [SUSTENTACIÓN - CASO BASE]: al tener k números guarda una COPIA con list(grupo_actual).
        # [SUSTENTACIÓN - CLAVE]: sin list(...), todas apuntan a la misma lista y al final imprime [[], ...].
        if len(grupo_actual) == cantidad_elegir:
            lista_grupos.append(list(grupo_actual))
            return

        # [SUSTENTACIÓN - DESCARTAR]: arrancar en 'inicio' descarta números menores o ya usados.
        # Si empezara en 1: repetiría números ([1,1,1]) y duplicaría grupos en otro orden ([2,1,3]).
        for numero in range(inicio, total_numeros + 1):
            # [SUSTENTACIÓN - ELEGIR]: incluye el candidato en el grupo.
            # Si se quita: el grupo nunca llega a tamaño k y retorna 0 grupos.
            grupo_actual.append(numero)

            # [SUSTENTACIÓN - EXPLORAR]: busca el resto forzando números >= numero + 1.
            # Si se quita: nunca elige el 2.º..k-ésimo elemento (0 grupos si k > 1).
            self.buscarCombinaciones(
                numero + 1, total_numeros, cantidad_elegir, grupo_actual, lista_grupos, contador_llamadas
            )

            # [SUSTENTACIÓN - DESHACER]: saca el número recién probado.
            # Si se quita: los números se acumulan (largo > k), saltándose el caso base y perdiendo grupos.
            grupo_actual.pop()

    # ==================================================================
    # EJERCICIO 3: PARÉNTESIS BALANCEADOS
    # [SUSTENTACIÓN - RESUMEN]: estado = 'cadena_actual', 'abiertos', 'cerrados'.
    # Invariante: 0 <= cerrados <= abiertos <= cantidad_pares (números de Catalan).
    # ==================================================================

    def ejecutarParentesis(self):
        """Pide n, muestra el estado inicial y genera las secuencias balanceadas."""
        print("\n--- Paréntesis balanceados ---")
        cantidad_pares = self.pedirEntero(
            f"Ingrese n ({self.MIN_PARENTESIS} a {self.MAX_PARENTESIS}): ",
            self.MIN_PARENTESIS,
            self.MAX_PARENTESIS,
        )
        print(f'Empiezo con la cadena vacía. Tengo {cantidad_pares} paréntesis "(" y {cantidad_pares} paréntesis ")" para ubicar.')

        lista_cadenas = []
        self.buscarParentesisBalanceados(cantidad_pares, 0, 0, [], lista_cadenas)

        print(f"\nCadenas balanceadas ({len(lista_cadenas)}):")
        print(" ".join(lista_cadenas))

    def buscarParentesisBalanceados(self, cantidad_pares, abiertos, cerrados, cadena_actual, lista_cadenas):
        """Construye cadenas válidas de 2*n paréntesis con dos podas activas."""
        # [SUSTENTACIÓN - CASO BASE]: guarda cuando se ubicaron los 2*n paréntesis.
        # Si se quita: nunca guarda en lista_cadenas y devuelve 0 cadenas.
        if len(cadena_actual) == cantidad_pares * 2:
            lista_cadenas.append("".join(cadena_actual))
            return

        # [SUSTENTACIÓN - DESCARTAR 1]: impide abrir más de n paréntesis '('.
        # Si se quita: llenaría con '(' de más y guardaría cadenas inválidas como "((((((".
        if abiertos < cantidad_pares:
            # [SUSTENTACIÓN - ELEGIR 1]: agrega '('. (Si se quita: nunca llega a len == 2*n).
            cadena_actual.append("(")
            # [SUSTENTACIÓN - EXPLORAR 1]: avanza sumando 1 a abiertos. (Si se quita: no avanza).
            self.buscarParentesisBalanceados(cantidad_pares, abiertos + 1, cerrados, cadena_actual, lista_cadenas)
            # [SUSTENTACIÓN - DESHACER 1]: quita '(' al volver. (Si se quita: acumula caracteres y daña ramas).
            cadena_actual.pop()

        # [SUSTENTACIÓN - DESCARTAR 2]: impide cerrar ')' si no hay un '(' abierto sin pareja.
        # Si se quita: permitiría más ')' que '(' generando cadenas inválidas como ")()(" o "())(()".
        if cerrados < abiertos:
            # [SUSTENTACIÓN - ELEGIR 2]: agrega ')'. (Si se quita: nunca llega a len == 2*n).
            cadena_actual.append(")")
            # [SUSTENTACIÓN - EXPLORAR 2]: avanza sumando 1 a cerrados. (Si se quita: corta la cadena tras ')').
            self.buscarParentesisBalanceados(cantidad_pares, abiertos, cerrados + 1, cadena_actual, lista_cadenas)
            # [SUSTENTACIÓN - DESHACER 2]: quita ')' al volver. (Si se quita: desincroniza la lista y pierde ramas).
            cadena_actual.pop()

    # ==================================================================
    # EJERCICIO 4: SUDOKU 4 x 4 CON TABLERO ALEATORIO
    # [SUSTENTACIÓN - RESUMEN]: estado = matriz 'tablero_sudoku' (0 = vacía).
    # [SUSTENTACIÓN - CLAVE]: pistas iniciales nunca cambian porque solo se buscan celdas == 0;
    # esquina del bloque 2x2 se halla con (fila // 2) * 2 y (columna // 2) * 2.
    # ==================================================================

    def ejecutarSudoku(self):
        """Genera un tablero 4x4 aleatorio válido e intenta resolverlo."""
        print("\n--- Sudoku 4 x 4 ---")
        cantidad_inicial = self.pedirEntero(
            f"¿Cuántas casillas llenas al inicio ({self.MIN_CASILLAS_SUDOKU} a {self.MAX_CASILLAS_SUDOKU})? ",
            self.MIN_CASILLAS_SUDOKU,
            self.MAX_CASILLAS_SUDOKU,
        )

        while True:
            tablero_sudoku = self.generarTableroSudoku(cantidad_inicial)
            print("\nTablero inicial (generado al azar):")
            self.imprimirTableroSudoku(tablero_sudoku)
            print("Resolviendo...")

            contador_pruebas = [0]
            if self.buscarSolucionSudoku(tablero_sudoku, contador_pruebas):
                print(f"Tablero resuelto. Valores probados: {contador_pruebas[0]}")
                self.imprimirTableroSudoku(tablero_sudoku)
                break

            print(f"Este tablero respeta las reglas, pero\nno tiene solución. Valores probados: {contador_pruebas[0]}")
            if not self.pedirConfirmacion("¿Generar otro tablero? (s/n): "):
                break

    def esNumeroValidoSudoku(self, tablero_sudoku, fila, columna, numero):
        """Verifica que 'numero' no se repita en fila, columna ni bloque 2x2."""
        if numero in tablero_sudoku[fila]:
            return False

        if any(tablero_sudoku[indice_fila][columna] == numero for indice_fila in range(self.TAMANO_SUDOKU)):
            return False

        inicio_fila = (fila // self.TAMANO_BLOQUE_SUDOKU) * self.TAMANO_BLOQUE_SUDOKU
        inicio_columna = (columna // self.TAMANO_BLOQUE_SUDOKU) * self.TAMANO_BLOQUE_SUDOKU
        for fila_bloque in range(inicio_fila, inicio_fila + self.TAMANO_BLOQUE_SUDOKU):
            for columna_bloque in range(inicio_columna, inicio_columna + self.TAMANO_BLOQUE_SUDOKU):
                if tablero_sudoku[fila_bloque][columna_bloque] == numero:
                    return False
        return True

    def generarTableroSudoku(self, cantidad_inicial):
        """Genera un tablero 4x4 al azar con 'cantidad_inicial' pistas válidas."""
        todas_posiciones = [
            (fila, columna) for fila in range(self.TAMANO_SUDOKU) for columna in range(self.TAMANO_SUDOKU)
        ]

        # Reintenta si el azar bloquea una casilla dejándola sin ningún candidato válido 1..4.
        while True:
            tablero_sudoku = [[0] * self.TAMANO_SUDOKU for indice_fila in range(self.TAMANO_SUDOKU)]
            generacion_exitosa = True

            for fila, columna in random.sample(todas_posiciones, cantidad_inicial):
                candidatos = [
                    numero
                    for numero in range(1, self.TAMANO_SUDOKU + 1)
                    if self.esNumeroValidoSudoku(tablero_sudoku, fila, columna, numero)
                ]
                if not candidatos:
                    generacion_exitosa = False
                    break
                tablero_sudoku[fila][columna] = random.choice(candidatos)

            if generacion_exitosa:
                return tablero_sudoku

    def buscarSiguienteCasillaVacia(self, tablero_sudoku):
        """Retorna (fila, columna) de la primera celda en 0, o None si ya está lleno."""
        for fila in range(self.TAMANO_SUDOKU):
            for columna in range(self.TAMANO_SUDOKU):
                if tablero_sudoku[fila][columna] == 0:
                    return fila, columna
        return None

    def buscarSolucionSudoku(self, tablero_sudoku, contador_pruebas):
        """Resuelve el Sudoku 4x4 por backtracking conservando las pistas iniciales."""
        casilla_vacia = self.buscarSiguienteCasillaVacia(tablero_sudoku)

        # [SUSTENTACIÓN - CASO BASE]: sin celdas en 0, el tablero quedó resuelto.
        # Si se quita: intenta desempaquetar None en 'fila, columna' lanzando TypeError.
        if casilla_vacia is None:
            return True

        fila, columna = casilla_vacia

        for numero in range(1, self.TAMANO_SUDOKU + 1):
            contador_pruebas[0] += 1

            # [SUSTENTACIÓN - DESCARTAR]: omite números que violen fila, columna o bloque 2x2.
            # Si se quita: llena todas las casillas vacías con 1 rompiendo las reglas del Sudoku.
            if not self.esNumeroValidoSudoku(tablero_sudoku, fila, columna, numero):
                continue

            # [SUSTENTACIÓN - ELEGIR]: escribe tentativamente el número en la celda.
            # Si se quita: la celda sigue en 0 y vuelve a elegirse en bucle hasta RecursionError.
            tablero_sudoku[fila][columna] = numero

            # [SUSTENTACIÓN - EXPLORAR]: resuelve el resto del tablero; si halla solución, retorna sin deshacer.
            # Si se quita: solo prueba en la primera celda vacía, la borra y retorna False siempre.
            if self.buscarSolucionSudoku(tablero_sudoku, contador_pruebas):
                return True

            # [SUSTENTACIÓN - DESHACER]: restaura la celda a 0 cuando el camino no tuvo solución.
            # Si se quita: la celda queda ocupada con un valor erróneo y bloquea hallar la solución real.
            tablero_sudoku[fila][columna] = 0

        return False

    def imprimirTableroSudoku(self, tablero_sudoku):
        """Muestra el tablero 4x4 con bloques 2x2 y '.' en las casillas vacías."""
        linea_horizontal = "+-----+-----+"
        for fila in range(self.TAMANO_SUDOKU):
            if fila % self.TAMANO_BLOQUE_SUDOKU == 0:
                print(linea_horizontal)
            valores_fila = [str(valor) if valor else "." for valor in tablero_sudoku[fila]]
            print(f"| {valores_fila[0]} {valores_fila[1]} | {valores_fila[2]} {valores_fila[3]} |")
        print(linea_horizontal)

    # ==================================================================
    # EJERCICIO 5: SOPA DE LETRAS CON RECORRIDO
    # [SUSTENTACIÓN - RESUMEN]: estado = 'camino' (lista) y 'visitadas' (set).
    # [SUSTENTACIÓN - CLAVE]: 'cuadricula' jamás se modifica porque usamos 'visitadas' aparte;
    # el laberinto solo une pares consecutivos (camino[i], camino[i+1]) para evitar uniones falsas.
    # ==================================================================

    def ejecutarSopaLetras(self):
        """Carga sopa.txt, muestra la matriz numerada y busca palabras con su recorrido."""
        print("\n--- Sopa de letras ---")
        cuadricula = self.cargarSopaDesdeArchivo()
        if cuadricula is None:
            return

        print(f"Cuadrícula cargada desde {self.NOMBRE_ARCHIVO_SOPA} ({self.TAMANO_SOPA} x {self.TAMANO_SOPA})")
        self.imprimirCuadriculaSopa(cuadricula)

        while True:
            palabra = self.pedirPalabra("\nPalabra a buscar: ")
            print(f'Busco "{palabra}" ({len(palabra)} letras).')

            encontrada, camino, pasos = self.buscarPalabraEnSopa(cuadricula, palabra)
            for linea_paso in pasos:
                print(linea_paso)

            if encontrada:
                fila_inicio, columna_inicio = camino[0]
                fila_fin, columna_fin = camino[-1]
                print(f"\n¡Encontrada en {len(pasos)} pasos!")
                print(f"Inicio: ({fila_inicio + 1},{columna_inicio + 1})  Fin: ({fila_fin + 1},{columna_fin + 1})")
                self.imprimirRecorridoSopa(cuadricula, palabra, camino)
            else:
                print(f'\n"{palabra}" no se puede formar en esta sopa.')

            if not self.pedirConfirmacion("\n¿Buscar otra palabra? (s/n): "):
                break

    def cargarSopaDesdeArchivo(self):
        """Lee sopa.txt junto al script y valida dimensiones 10x10."""
        ruta_archivo = Path(__file__).resolve().parent / self.NOMBRE_ARCHIVO_SOPA
        if not ruta_archivo.exists():
            print(f"Error: no se encontró el archivo '{self.NOMBRE_ARCHIVO_SOPA}'.")
            return None

        cuadricula = []
        with ruta_archivo.open("r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea_limpia = linea.strip()
                if not linea_limpia:
                    continue
                letras = linea_limpia.split()
                if len(letras) == 1 and len(letras[0]) == self.TAMANO_SOPA:
                    letras = list(letras[0])
                cuadricula.append([letra.upper() for letra in letras])

        if len(cuadricula) != self.TAMANO_SOPA or any(len(fila) != self.TAMANO_SOPA for fila in cuadricula):
            print(f"Error: '{self.NOMBRE_ARCHIVO_SOPA}' debe tener {self.TAMANO_SOPA}x{self.TAMANO_SOPA} letras.")
            return None
        return cuadricula

    def imprimirCuadriculaSopa(self, cuadricula):
        """Imprime la sopa de letras numerando filas y columnas del 1 al 10."""
        print("    " + " ".join(f"{columna:>2}" for columna in range(1, self.TAMANO_SOPA + 1)))
        linea_borde = "   +" + "-" * 31 + "+"
        print(linea_borde)
        for indice_fila in range(self.TAMANO_SOPA):
            fila_texto = " ".join(f" {letra}" for letra in cuadricula[indice_fila])
            print(f"{indice_fila + 1:>2} |{fila_texto} |")
        print(linea_borde)

    def buscarPalabraEnSopa(self, cuadricula, palabra):
        """Prueba cada casilla con la letra inicial y lanza la búsqueda recursiva."""
        pasos = []

        for fila in range(self.TAMANO_SOPA):
            for columna in range(self.TAMANO_SOPA):
                # [SUSTENTACIÓN - DESCARTAR INICIO]: ignora celdas que no tengan palabra[0].
                # Si se quita: intentaría empezar en las 100 celdas aceptando primera letra falsa.
                if cuadricula[fila][columna] != palabra[0]:
                    continue

                pasos.append(f"Paso {len(pasos) + 1}: empiezo en ({fila + 1},{columna + 1}) con '{palabra[0]}'")

                # [SUSTENTACIÓN - ELEGIR INICIO]: fija celda inicial en camino y visitadas.
                # Si falta en visitadas: una letra posterior podría reutilizar esta casilla inicial.
                camino = [(fila, columna)]
                visitadas = {(fila, columna)}

                # [SUSTENTACIÓN - EXPLORAR INICIO]: busca desde indice_letra = 1. (Si se quita: no busca el resto).
                if self.explorarDesdeCelda(cuadricula, palabra, 1, fila, columna, camino, visitadas, pasos):
                    return True, camino, pasos

                # [SUSTENTACIÓN - DESHACER INICIO]: descarta este inicio; el siguiente ciclo crea listas limpias.
                pasos.append(f"Paso {len(pasos) + 1}: ({fila + 1},{columna + 1}) no sirve como inicio")

        return False, [], pasos

    def explorarDesdeCelda(self, cuadricula, palabra, indice_letra, fila, columna, camino, visitadas, pasos):
        """Explora vecinos ortogonales sin repetir casillas en la misma palabra."""
        # [SUSTENTACIÓN - CASO BASE]: ya se ubicaron todas las letras de la palabra.
        # Si se quita: intenta leer palabra[len(palabra)] causando IndexError.
        if indice_letra == len(palabra):
            return True

        letra_buscada = palabra[indice_letra]

        for delta_fila, delta_columna in self.DIRECCIONES_SOPA:
            nueva_fila = fila + delta_fila
            nueva_columna = columna + delta_columna

            # [SUSTENTACIÓN - DESCARTAR 1]: fuera de límites 0..9.
            # Si se quita: >=10 lanza IndexError y -1 lee el borde opuesto de la matriz en Python.
            if not (0 <= nueva_fila < self.TAMANO_SOPA and 0 <= nueva_columna < self.TAMANO_SOPA):
                continue

            # [SUSTENTACIÓN - DESCARTAR 2]: casilla ya usada en la palabra actual.
            # Si se quita: permite devolverse pisando dos veces la misma casilla (ej. "ABA" en 2 celdas).
            if (nueva_fila, nueva_columna) in visitadas:
                continue

            # [SUSTENTACIÓN - DESCARTAR 3]: la letra vecina no coincide con la buscada.
            # Si se quita: avanza por letras incorrectas encontrando palabras inexistentes.
            if cuadricula[nueva_fila][nueva_columna] != letra_buscada:
                continue

            # [SUSTENTACIÓN - ELEGIR]: marca visitada y agrega al camino.
            # Si falta visitadas.add: repite celdas; si falta camino.append: no guarda la ruta a dibujar.
            visitadas.add((nueva_fila, nueva_columna))
            camino.append((nueva_fila, nueva_columna))
            pasos.append(
                f"Paso {len(pasos) + 1}: '{letra_buscada}' en ({nueva_fila + 1},{nueva_columna + 1})  camino: {palabra[: indice_letra + 1]}"
            )

            # [SUSTENTACIÓN - EXPLORAR]: busca indice_letra + 1 desde la nueva celda.
            # Si se quita: nunca pasa de la segunda letra.
            if self.explorarDesdeCelda(
                cuadricula, palabra, indice_letra + 1, nueva_fila, nueva_columna, camino, visitadas, pasos
            ):
                return True

            # [SUSTENTACIÓN - DESHACER]: registra retroceso y desmarca en camino y visitadas.
            # [SUSTENTACIÓN - CLAVE]: palabra[indice_letra + 1] nunca da IndexError porque la última letra
            # siempre entra al caso base arriba y retorna True antes de llegar aquí.
            # Si falta camino.pop: ensucia el dibujo; si falta visitadas.remove: bloquea otras rutas válidas.
            pasos.append(
                f"Paso {len(pasos) + 1}: retrocedo, ({nueva_fila + 1},{nueva_columna + 1}) no lleva a '{palabra[indice_letra + 1]}'"
            )
            camino.pop()
            visitadas.remove((nueva_fila, nueva_columna))

        return False

    def imprimirRecorridoSopa(self, cuadricula, palabra, camino):
        """Dibuja solo las letras del camino ganador conectadas con '-' y '|'."""
        casillas_camino = set(camino)
        enlaces_horizontales = set()
        enlaces_verticales = set()

        for indice in range(len(camino) - 1):
            fila_actual, columna_actual = camino[indice]
            fila_siguiente, columna_siguiente = camino[indice + 1]
            if fila_actual == fila_siguiente:
                enlaces_horizontales.add((fila_actual, min(columna_actual, columna_siguiente)))
            else:
                enlaces_verticales.add((min(fila_actual, fila_siguiente), columna_actual))

        print(f"\nRecorrido de {palabra}:")
        print("     " + "   ".join(str(col) for col in range(1, self.TAMANO_SOPA)) + f"  {self.TAMANO_SOPA}")
        linea_borde = "   +" + "-" * 39 + "+"
        print(linea_borde)

        for fila in range(self.TAMANO_SOPA):
            partes_fila = []
            for columna in range(self.TAMANO_SOPA):
                partes_fila.append(cuadricula[fila][columna] if (fila, columna) in casillas_camino else ".")
                if columna < self.TAMANO_SOPA - 1:
                    partes_fila.append(" - " if (fila, columna) in enlaces_horizontales else "   ")
            print(f"{fila + 1:>2} | {''.join(partes_fila)} |")

            if fila < self.TAMANO_SOPA - 1:
                fila_barras = "   ".join(
                    "|" if (fila, columna) in enlaces_verticales else " " for columna in range(self.TAMANO_SOPA)
                )
                print(f"   | {fila_barras} |")

        print(linea_borde)

    # ------------------------------------------------------------------
    # Menú principal
    # ------------------------------------------------------------------

    def mostrarMenu(self):
        """Imprime el menú principal del proyecto."""
        linea_borde = "=" * self.ANCHO_MENU
        print(f"\n{linea_borde}\nPROYECTO BACKTRACKING · Técnicas de Programación\n{linea_borde}")
        print("1. Cadenas binarias sin dos 1 seguidos")
        print("2. Combinaciones: elegir k de n")
        print("3. Paréntesis balanceados")
        print("4. Sudoku 4 x 4")
        print("5. Sopa de letras")
        print("0. Salir")

    def iniciarPrograma(self):
        """Ejecuta el ciclo principal del menú hasta que el usuario elija 0 (Salir)."""
        acciones = {
            1: self.ejecutarCadenasBinarias,
            2: self.ejecutarCombinaciones,
            3: self.ejecutarParentesis,
            4: self.ejecutarSudoku,
            5: self.ejecutarSopaLetras,
        }
        while True:
            self.mostrarMenu()
            opcion = self.pedirEntero("Elija una opción: ", 0, 5)
            if opcion == 0:
                print("Programa finalizado.")
                break
            acciones[opcion]()


if __name__ == "__main__":
    ProyectoBacktracking().iniciarPrograma()
