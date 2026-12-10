"""Proyecto Backtracking - Técnicas de Programación (Universidad de Caldas).

Programa de consola con cinco ejercicios resueltos mediante backtracking puro
(elegir, descartar, explorar y deshacer), validación de entradas y menú interactivo.
"""

# random: se usa únicamente en el Ejercicio 4 para elegir casillas y números al azar.
import random

# Path: permite ubicar 'sopa.txt' junto a este archivo .py sin importar desde qué carpeta se ejecute.
from pathlib import Path


class ProyectoBacktracking:
    """Contiene la configuración, validaciones y los cinco ejercicios de backtracking."""

    # ------------------------------------------------------------------
    # Atributos fijos (constantes de configuración del programa)
    # ------------------------------------------------------------------
    ANCHO_MENU = 50               # Cantidad de signos '=' en la cabecera del menú principal.
    MIN_CADENA = 1                # Longitud mínima permitida para n en el Ejercicio 1.
    MAX_CADENA = 15               # Longitud máxima permitida para n en el Ejercicio 1.
    MIN_COMBINACION = 1           # Mínimo permitido para n y k en el Ejercicio 2.
    MAX_COMBINACION = 12          # Máximo permitido para n en el Ejercicio 2.
    MIN_PARENTESIS = 1            # Cantidad mínima de pares de paréntesis en el Ejercicio 3.
    MAX_PARENTESIS = 8            # Cantidad máxima de pares de paréntesis en el Ejercicio 3.
    TAMANO_SUDOKU = 4             # Dimensión del tablero de Sudoku (4 filas x 4 columnas).
    TAMANO_BLOQUE_SUDOKU = 2      # Dimensión de cada subcuadro/bloque del Sudoku (2 x 2).
    MIN_CASILLAS_SUDOKU = 4       # Mínimo de pistas iniciales en el Sudoku.
    MAX_CASILLAS_SUDOKU = 10      # Máximo de pistas iniciales en el Sudoku.
    TAMANO_SOPA = 10              # Dimensión de la sopa de letras (10 filas x 10 columnas).
    NOMBRE_ARCHIVO_SOPA = "sopa.txt"  # Nombre del archivo de texto con la cuadrícula.

    # Desplazamientos ortogonales (delta_fila, delta_columna) para moverse en la sopa:
    # (1, 0) = abajo, (0, -1) = izquierda, (0, 1) = derecha, (-1, 0) = arriba.
    # No incluye diagonales, cumpliendo la regla del enunciado.
    DIRECCIONES_SOPA = ((1, 0), (0, -1), (0, 1), (-1, 0))

    # ------------------------------------------------------------------
    # Utilidades de entrada y validación segura
    # ------------------------------------------------------------------

    def pedirEntero(self, mensaje, minimo, maximo):
        """Solicita un entero en [minimo, maximo] repitiendo ante entradas inválidas."""
        # Bucle infinito controlado: solo termina cuando el usuario escribe un entero válido.
        while True:
            # input() lee texto desde teclado; .strip() elimina espacios al inicio y al final.
            texto_ingresado = input(mensaje).strip()

            # Intentamos convertir el texto a entero. Si el usuario escribió letras, símbolos o vacío,
            # int() lanza ValueError y el bloque except evita que el programa se cierre.
            try:
                numero = int(texto_ingresado)
            except ValueError:
                print("Entrada inválida: debe ingresar un número entero.")
                continue  # Vuelve al inicio del while para pedir el dato otra vez.

            # Validamos que el número esté dentro del rango permitido para ese parámetro.
            if numero < minimo or numero > maximo:
                print(
                    f"Valor fuera de rango: debe ingresar un entero entre {minimo} y {maximo}."
                )
                continue

            # Si pasó ambas validaciones, devolvemos el entero seguro.
            return numero

    def pedirConfirmacion(self, mensaje):
        """Solicita 's' o 'n' por consola y retorna True para 's' o False para 'n'."""
        while True:
            # Normalizamos a minúsculas y quitamos espacios para aceptar tanto 'S'/'N' como 's'/'n'.
            respuesta = input(mensaje).strip().lower()
            if respuesta == "s":
                return True
            if respuesta == "n":
                return False
            # Cualquier otro texto se rechaza con mensaje claro y se vuelve a pedir.
            print("Entrada inválida: escriba 's' para sí o 'n' para no.")

    def pedirPalabra(self, mensaje):
        """Solicita una palabra no vacía compuesta únicamente por letras."""
        while True:
            palabra = input(mensaje).strip()
            # Verificamos que el usuario no haya presionado Enter sin escribir nada.
            if not palabra:
                print("Entrada inválida: la palabra no puede estar vacía.")
                continue
            # .isalpha() devuelve True solo si todos los caracteres son letras (sin números ni espacios).
            if not palabra.isalpha():
                print("Entrada inválida: ingrese solo letras, sin espacios ni números.")
                continue
            # Convertimos a mayúsculas para comparar sin importar cómo la escribió el usuario.
            return palabra.upper()

    # ------------------------------------------------------------------
    # Ejercicio 1: Cadenas binarias sin dos 1 seguidos
    # ------------------------------------------------------------------

    def ejecutarCadenasBinarias(self):
        """Pide el parámetro n, muestra el estado inicial y resuelve el ejercicio 1."""
        print("\n--- Cadenas binarias sin dos 1 seguidos ---")
        # Pedimos n validado entre 1 y 15.
        largo_objetivo = self.pedirEntero(
            f"Ingrese n ({self.MIN_CADENA} a {self.MAX_CADENA}): ",
            self.MIN_CADENA,
            self.MAX_CADENA,
        )
        # Requisito del proyecto: mostrar cómo empieza antes de imprimir los resultados.
        print(
            f"Empiezo con la cadena vacía y voy agregando 0 o 1 hasta tener {largo_objetivo} caracteres."
        )

        # Lista acumuladora donde se guardarán todas las cadenas válidas encontradas.
        lista_cadenas = []
        # Iniciamos el backtracking con una lista vacía [] que representa la cadena en construcción.
        self.buscarCadenasSinUnosSeguidos(largo_objetivo, [], lista_cadenas)

        # Imprimimos el total de cadenas encontradas y cada cadena separada por espacio.
        print(f"\nCadenas válidas ({len(lista_cadenas)}):")
        print(" ".join(lista_cadenas))

    def buscarCadenasSinUnosSeguidos(self, largo_objetivo, cadena_actual, lista_cadenas):
        """Construye cadenas binarias de largo n evitando dos '1' consecutivos."""
        # CASO BASE: cuando la lista temporal ya tiene n caracteres, la unimos en un string
        # y la guardamos. Al retornar, Python vuelve a la llamada anterior para seguir probando.
        if len(cadena_actual) == largo_objetivo:
            lista_cadenas.append("".join(cadena_actual))
            return

        # Probamos primero '0' y luego '1' para que las soluciones salgan en orden lexicográfico.
        for digito in ("0", "1"):
            # DESCARTAR (poda): si queremos poner '1', pero el último carácter ya agregado es '1',
            # saltamos esta opción sin seguir construyendo la rama (evita generar '11').
            # ¿Qué pasa si se quita? El programa construiría cadenas inválidas con '11' seguidos.
            if digito == "1" and cadena_actual and cadena_actual[-1] == "1":
                continue

            # ELEGIR: agregamos el dígito candidato al final de la cadena en construcción.
            # ¿Qué pasa si se quita? La cadena nunca crecería y habría recursión infinita hasta desbordarse.
            cadena_actual.append(digito)

            # EXPLORAR: llamamos recursivamente para decidir el siguiente carácter.
            # ¿Qué pasa si se quita? No avanzaría a las siguientes posiciones y no se completaría ninguna cadena.
            self.buscarCadenasSinUnosSeguidos(
                largo_objetivo, cadena_actual, lista_cadenas
            )

            # DESHACER: quitamos el último dígito agregado al volver de la recursión para dejar
            # la lista como estaba antes de probar el otro dígito de este nivel.
            # ¿Qué pasa si se quita? Los dígitos de una rama se mezclarían con la siguiente y nunca
            # bajaría de tamaño (o generaría longitudes erróneas).
            cadena_actual.pop()

    # ------------------------------------------------------------------
    # Ejercicio 2: Combinaciones (elegir k de n)
    # ------------------------------------------------------------------

    def ejecutarCombinaciones(self):
        """Pide n y k, muestra los disponibles y genera todas las combinaciones."""
        print("\n--- Combinaciones: elegir k de n ---")
        # n debe estar entre 1 y 12.
        total_numeros = self.pedirEntero(
            "Ingrese n: ", self.MIN_COMBINACION, self.MAX_COMBINACION
        )
        # k debe ser al menos 1 y como máximo n (nunca mayor que n).
        cantidad_elegir = self.pedirEntero(
            "Ingrese k: ", self.MIN_COMBINACION, total_numeros
        )

        # Creamos la lista de candidatos [1, 2, ..., n] para mostrar el estado inicial.
        numeros_disponibles = list(range(1, total_numeros + 1))
        print(
            f"Números disponibles: {numeros_disponibles}. Empiezo con un grupo vacío y elijo {cantidad_elegir}."
        )

        lista_grupos = []
        # Usamos una lista de un elemento [0] como contador mutable compartido entre llamadas recursivas.
        contador_llamadas = [0]
        # Arrancamos desde inicio = 1, grupo vacío [], guardando en lista_grupos.
        self.buscarCombinaciones(
            1, total_numeros, cantidad_elegir, [], lista_grupos, contador_llamadas
        )

        # Imprimimos los grupos de 5 en 5 por línea para mantener la salida ordenada como en el ejemplo.
        print(f"\nGrupos ({len(lista_grupos)}):")
        for indice in range(0, len(lista_grupos), 5):
            fila_grupos = lista_grupos[indice : indice + 5]
            print("  ".join(str(grupo) for grupo in fila_grupos))
        print(f"Llamadas a la función recursiva: {contador_llamadas[0]}")

    def buscarCombinaciones(
        self,
        inicio,
        total_numeros,
        cantidad_elegir,
        grupo_actual,
        lista_grupos,
        contador_llamadas,
    ):
        """Genera combinaciones de tamaño k sin repetir números ni orden distinto."""
        # Cada vez que entra a la función recursiva sumamos 1 al contador de llamadas.
        contador_llamadas[0] += 1

        # CASO BASE: si el grupo ya tiene k números, guardamos una COPIA (list(grupo_actual)).
        # Es crucial hacer una copia porque grupo_actual seguirá cambiando con append/pop.
        if len(grupo_actual) == cantidad_elegir:
            lista_grupos.append(list(grupo_actual))
            return

        # DESCARTAR: empezar el ciclo en 'inicio' descarta automáticamente todos los números menores
        # o iguales al último elegido. Así garantizamos orden ascendente (sin repetir ni generar {2,1}).
        # ¿Qué pasa si se quita (si empezara en 1)? Repetiría números como [1, 1, 1] y combinaciones duplicadas.
        for numero in range(inicio, total_numeros + 1):
            # ELEGIR: incluimos el candidato actual dentro del grupo.
            # ¿Qué pasa si se quita? El grupo quedaría vacío y nunca alcanzaría el tamaño k.
            grupo_actual.append(numero)

            # EXPLORAR: avanzamos pasando 'numero + 1' como nuevo inicio para el siguiente nivel.
            # ¿Qué pasa si se quita? No se buscarían los demás integrantes del grupo.
            self.buscarCombinaciones(
                numero + 1,
                total_numeros,
                cantidad_elegir,
                grupo_actual,
                lista_grupos,
                contador_llamadas,
            )

            # DESHACER: sacamos el número recién probado para dejar libre el espacio al siguiente del ciclo.
            # ¿Qué pasa si se quita? Se quedarían pegados todos los números anteriores dentro de grupo_actual.
            grupo_actual.pop()

    # ------------------------------------------------------------------
    # Ejercicio 3: Paréntesis balanceados
    # ------------------------------------------------------------------

    def ejecutarParentesis(self):
        """Pide n, muestra el estado inicial y genera las cadenas balanceadas."""
        print("\n--- Paréntesis balanceados ---")
        # Pedimos n entre 1 y 8.
        cantidad_pares = self.pedirEntero(
            f"Ingrese n ({self.MIN_PARENTESIS} a {self.MAX_PARENTESIS}): ",
            self.MIN_PARENTESIS,
            self.MAX_PARENTESIS,
        )
        # Mostramos la información inicial requerida antes del resultado.
        print(
            f'Empiezo con la cadena vacía. Tengo {cantidad_pares} paréntesis "(" y {cantidad_pares} paréntesis ")" para ubicar.'
        )

        lista_cadenas = []
        # Iniciamos con 0 paréntesis abiertos, 0 cerrados y cadena vacía [].
        self.buscarParentesisBalanceados(cantidad_pares, 0, 0, [], lista_cadenas)

        print(f"\nCadenas balanceadas ({len(lista_cadenas)}):")
        print(" ".join(lista_cadenas))

    def buscarParentesisBalanceados(
        self, cantidad_pares, abiertos, cerrados, cadena_actual, lista_cadenas
    ):
        """Construye combinaciones válidas de n paréntesis que abren y n que cierran."""
        # CASO BASE: la cadena tiene longitud 2*n (n aperturas + n cierres).
        # Como siempre podamos ramas inválidas antes de entrar, toda cadena que llega aquí es balanceada.
        if len(cadena_actual) == cantidad_pares * 2:
            lista_cadenas.append("".join(cadena_actual))
            return

        # DESCARTAR (poda 1): solo podemos agregar '(' si aún no hemos usado los n disponibles.
        # ¿Qué pasa si se quita? Generaría infinitos '(' hasta provocar error de recursión máxima.
        if abiertos < cantidad_pares:
            # ELEGIR: agregamos '(' a la cadena.
            cadena_actual.append("(")
            # EXPLORAR: avanzamos incrementando el conteo de abiertos en 1.
            self.buscarParentesisBalanceados(
                cantidad_pares, abiertos + 1, cerrados, cadena_actual, lista_cadenas
            )
            # DESHACER: quitamos '(' para probar la alternativa de cerrar ')' en este mismo punto.
            cadena_actual.pop()

        # DESCARTAR (poda 2): solo podemos agregar ')' si hay más abiertos que cerrados actualmente.
        # Si cerrados == abiertos, poner ')' rompería el balanceo y esa rama se abandona de inmediato.
        # ¿Qué pasa si se quita? Permitiría cadenas inválidas como '())(' o ')()('.
        if cerrados < abiertos:
            # ELEGIR: agregamos ')' a la cadena.
            cadena_actual.append(")")
            # EXPLORAR: avanzamos incrementando el conteo de cerrados en 1.
            self.buscarParentesisBalanceados(
                cantidad_pares, abiertos, cerrados + 1, cadena_actual, lista_cadenas
            )
            # DESHACER: quitamos ')' al regresar de la llamada recursiva.
            cadena_actual.pop()

    # ------------------------------------------------------------------
    # Ejercicio 4: Sudoku 4 x 4 con tablero aleatorio
    # ------------------------------------------------------------------

    def ejecutarSudoku(self):
        """Genera un tablero aleatorio 4x4 válido e intenta resolverlo con backtracking."""
        print("\n--- Sudoku 4 x 4 ---")
        # Pedimos cuántas casillas llenas iniciales desea el usuario (entre 4 y 10).
        cantidad_inicial = self.pedirEntero(
            f"¿Cuántas casillas llenas al inicio ({self.MIN_CASILLAS_SUDOKU} a {self.MAX_CASILLAS_SUDOKU})? ",
            self.MIN_CASILLAS_SUDOKU,
            self.MAX_CASILLAS_SUDOKU,
        )

        # Bucle para poder generar otro tablero si el aleatorio resulta sin solución.
        while True:
            # Creamos un tablero aleatorio que respeta fila, columna y bloque 2x2.
            tablero_sudoku = self.generarTableroSudoku(cantidad_inicial)
            print("\nTablero inicial (generado al azar):")
            self.imprimirTableroSudoku(tablero_sudoku)
            print("Resolviendo...")

            # Contador de cuántos valores (1..4) prueba el algoritmo en total.
            contador_pruebas = [0]
            tiene_solucion = self.buscarSolucionSudoku(tablero_sudoku, contador_pruebas)

            if tiene_solucion:
                print(f"Tablero resuelto. Valores probados: {contador_pruebas[0]}")
                self.imprimirTableroSudoku(tablero_sudoku)
                break

            # Un tablero puede cumplir las reglas en sus pistas iniciales y aun así no tener solución.
            print("Este tablero respeta las reglas, pero")
            print(f"no tiene solución. Valores probados: {contador_pruebas[0]}")
            if not self.pedirConfirmacion("¿Generar otro tablero? (s/n): "):
                break

    def esNumeroValidoSudoku(self, tablero_sudoku, fila, columna, numero):
        """Verifica si 'numero' puede colocarse en (fila, columna) sin romper reglas."""
        # 1) Regla de fila: si 'numero' ya está en esa fila, no es válido.
        if numero in tablero_sudoku[fila]:
            return False

        # 2) Regla de columna: revisamos todas las filas en esa misma columna.
        for indice_fila in range(self.TAMANO_SUDOKU):
            if tablero_sudoku[indice_fila][columna] == numero:
                return False

        # 3) Regla de bloque 2x2: calculamos la esquina superior izquierda del bloque al que
        # pertenece (fila, columna) usando división entera (// 2) * 2 -> solo da 0 o 2.
        inicio_fila = (fila // self.TAMANO_BLOQUE_SUDOKU) * self.TAMANO_BLOQUE_SUDOKU
        inicio_columna = (
            columna // self.TAMANO_BLOQUE_SUDOKU
        ) * self.TAMANO_BLOQUE_SUDOKU

        # Recorremos las 4 casillas de ese bloque 2x2 verificando que no exista 'numero'.
        for fila_bloque in range(inicio_fila, inicio_fila + self.TAMANO_BLOQUE_SUDOKU):
            for columna_bloque in range(
                inicio_columna, inicio_columna + self.TAMANO_BLOQUE_SUDOKU
            ):
                if tablero_sudoku[fila_bloque][columna_bloque] == numero:
                    return False

        return True

    def generarTableroSudoku(self, cantidad_inicial):
        """Genera un tablero 4x4 al azar con 'cantidad_inicial' pistas válidas."""
        # Lista de las 16 coordenadas posibles (fila, columna) del tablero 4x4.
        todas_posiciones = [
            (fila, columna)
            for fila in range(self.TAMANO_SUDOKU)
            for columna in range(self.TAMANO_SUDOKU)
        ]

        # Reintentamos si alguna combinación aleatoria de posiciones deja una casilla sin candidatos.
        while True:
            # Creamos matriz 4x4 llena de ceros (0 representa casilla vacía).
            tablero_sudoku = [
                [0] * self.TAMANO_SUDOKU for indice_fila in range(self.TAMANO_SUDOKU)
            ]
            # Elegimos al azar 'cantidad_inicial' casillas distintas sin repetir.
            posiciones_elegidas = random.sample(todas_posiciones, cantidad_inicial)
            generacion_exitosa = True

            for fila, columna in posiciones_elegidas:
                # Mezclamos los números 1..4 al azar para elegir uno válido en esta casilla.
                candidatos = list(range(1, self.TAMANO_SUDOKU + 1))
                random.shuffle(candidatos)
                numero_colocado = False

                for numero in candidatos:
                    if self.esNumeroValidoSudoku(tablero_sudoku, fila, columna, numero):
                        tablero_sudoku[fila][columna] = numero
                        numero_colocado = True
                        break

                # Si ninguno de los 4 números fue válido aquí, descartamos este intento y reiniciamos.
                if not numero_colocado:
                    generacion_exitosa = False
                    break

            if generacion_exitosa:
                return tablero_sudoku

    def buscarSiguienteCasillaVacia(self, tablero_sudoku):
        """Retorna (fila, columna) de la primera casilla vacía (0) o None si está lleno."""
        # Al buscar solo casillas con 0, las pistas iniciales (distintas de 0) jamás se modifican.
        for fila in range(self.TAMANO_SUDOKU):
            for columna in range(self.TAMANO_SUDOKU):
                if tablero_sudoku[fila][columna] == 0:
                    return fila, columna
        return None

    def buscarSolucionSudoku(self, tablero_sudoku, contador_pruebas):
        """Resuelve el Sudoku 4x4 por backtracking sin alterar las casillas iniciales."""
        casilla_vacia = self.buscarSiguienteCasillaVacia(tablero_sudoku)

        # CASO BASE: si no queda ninguna casilla en 0, todas las casillas fueron llenadas válidamente.
        if casilla_vacia is None:
            return True

        fila, columna = casilla_vacia

        # Probamos los valores del 1 al 4 en orden en la casilla vacía encontrada.
        for numero in range(1, self.TAMANO_SUDOKU + 1):
            # Registramos cada intento de valor realizado por el algoritmo.
            contador_pruebas[0] += 1

            # DESCARTAR (poda): si 'numero' rompe fila, columna o bloque 2x2, lo saltamos de inmediato.
            # ¿Qué pasa si se quita? Colocaría números repetidos violando las reglas del Sudoku.
            if not self.esNumeroValidoSudoku(tablero_sudoku, fila, columna, numero):
                continue

            # ELEGIR: colocamos temporalmente el número válido en la casilla.
            # ¿Qué pasa si se quita? La casilla seguiría en 0 y el algoritmo volvería a elegirla en bucle.
            tablero_sudoku[fila][columna] = numero

            # EXPLORAR: intentamos resolver el resto del tablero con esta elección hecha.
            # Si retorna True, propagamos el éxito hacia arriba sin deshacer.
            # ¿Qué pasa si se quita? No avanzaría a las demás casillas vacías.
            if self.buscarSolucionSudoku(tablero_sudoku, contador_pruebas):
                return True

            # DESHACER: si ningún camino siguiente funcionó, devolvemos la casilla a 0
            # para poder probar el siguiente número del ciclo (o retroceder más atrás).
            # ¿Qué pasa si se quita? La casilla quedaría bloqueada con un número erróneo y no sería buscada de nuevo.
            tablero_sudoku[fila][columna] = 0

        # Si los 4 números fallaron en esta casilla, retornamos False para activar backtracking atrás.
        return False

    def imprimirTableroSudoku(self, tablero_sudoku):
        """Muestra el tablero 4x4 con bordes de bloques 2x2 y '.' en casillas vacías."""
        linea_horizontal = "+-----+-----+"
        for fila in range(self.TAMANO_SUDOKU):
            # Antes de la fila 0 y de la fila 2 imprimimos la línea separadora de bloques 2x2.
            if fila % self.TAMANO_BLOQUE_SUDOKU == 0:
                print(linea_horizontal)
            # Reemplazamos los ceros internos por puntos '.' para la visualización pedida.
            valores_fila = [
                "." if valor == 0 else str(valor) for valor in tablero_sudoku[fila]
            ]
            print(
                f"| {valores_fila[0]} {valores_fila[1]} | {valores_fila[2]} {valores_fila[3]} |"
            )
        print(linea_horizontal)

    # ------------------------------------------------------------------
    # Ejercicio 5: Sopa de letras con recorrido
    # ------------------------------------------------------------------

    def ejecutarSopaLetras(self):
        """Carga la sopa desde sopa.txt, la muestra y busca palabras paso a paso."""
        print("\n--- Sopa de letras ---")
        # Cargamos la matriz 10x10 desde el archivo sopa.txt. Si falla, regresamos al menú.
        cuadricula = self.cargarSopaDesdeArchivo()
        if cuadricula is None:
            return

        # Requisito: mostrar primero la cuadrícula cargada con sus números de fila y columna.
        print(
            f"Cuadrícula cargada desde {self.NOMBRE_ARCHIVO_SOPA} ({self.TAMANO_SOPA} x {self.TAMANO_SOPA})"
        )
        self.imprimirCuadriculaSopa(cuadricula)

        # Bucle para buscar tantas palabras como el usuario desee.
        while True:
            # pedirPalabra() valida que no sea vacía ni tenga números/símbolos y la pasa a mayúsculas.
            palabra = self.pedirPalabra("\nPalabra a buscar: ")
            print(f'Busco "{palabra}" ({len(palabra)} letras).')

            # Ejecutamos la búsqueda por backtracking obteniendo éxito, coordenadas y bitácora de pasos.
            encontrada, camino, pasos = self.buscarPalabraEnSopa(cuadricula, palabra)

            # Imprimimos cada paso numerado (inicios, letras agregadas y retrocesos).
            for linea_paso in pasos:
                print(linea_paso)

            if encontrada:
                # Pasamos coordenadas internas (0..9) a base 1 (1..10) para mostrar al usuario.
                fila_inicio, columna_inicio = camino[0]
                fila_fin, columna_fin = camino[-1]
                print(f"\n¡Encontrada en {len(pasos)} pasos!")
                print(
                    f"Inicio: ({fila_inicio + 1},{columna_inicio + 1})  Fin: ({fila_fin + 1},{columna_fin + 1})"
                )
                # Dibujamos el laberinto con el camino unido por '-' y '|'.
                self.imprimirRecorridoSopa(cuadricula, palabra, camino)
            else:
                print(f'\n"{palabra}" no se puede formar en esta sopa.')

            if not self.pedirConfirmacion("\n¿Buscar otra palabra? (s/n): "):
                break

    def cargarSopaDesdeArchivo(self):
        """Lee sopa.txt ubicado junto al script y valida que sea una matriz 10x10."""
        # Construimos la ruta absoluta de sopa.txt usando la carpeta donde vive este archivo .py.
        ruta_archivo = Path(__file__).resolve().parent / self.NOMBRE_ARCHIVO_SOPA
        if not ruta_archivo.exists():
            print(f"Error: no se encontró el archivo '{self.NOMBRE_ARCHIVO_SOPA}'.")
            return None

        cuadricula = []
        with ruta_archivo.open("r", encoding="utf-8") as archivo:
            for linea in archivo:
                linea_limpia = linea.strip()
                if not linea_limpia:
                    continue  # Ignoramos posibles líneas en blanco al final del archivo.
                letras = linea_limpia.split()
                # Permite leer tanto letras separadas por espacios como una fila continua de 10 letras.
                if len(letras) == 1 and len(letras[0]) == self.TAMANO_SOPA:
                    letras = list(letras[0])
                cuadricula.append([letra.upper() for letra in letras])

        # Verificamos que exactamente existan 10 filas y 10 columnas en cada fila.
        if len(cuadricula) != self.TAMANO_SOPA or any(
            len(fila) != self.TAMANO_SOPA for fila in cuadricula
        ):
            print(
                f"Error: '{self.NOMBRE_ARCHIVO_SOPA}' debe tener exactamente {self.TAMANO_SOPA} filas de {self.TAMANO_SOPA} letras."
            )
            return None

        return cuadricula

    def imprimirCuadriculaSopa(self, cuadricula):
        """Imprime la sopa de letras con sus números de fila y columna (1 a 10)."""
        # Encabezado alineado: cada columna ocupa 2 caracteres + 1 espacio separador (3 por columna).
        encabezado = "    " + " ".join(
            f"{columna:>2}" for columna in range(1, self.TAMANO_SOPA + 1)
        )
        linea_borde = "   +" + "-" * 31 + "+"
        print(encabezado)
        print(linea_borde)
        for indice_fila in range(self.TAMANO_SOPA):
            fila_texto = " ".join(f" {letra}" for letra in cuadricula[indice_fila])
            print(f"{indice_fila + 1:>2} |{fila_texto} |")
        print(linea_borde)

    def buscarPalabraEnSopa(self, cuadricula, palabra):
        """Recorre la sopa buscando cada posible inicio de la palabra y registra los pasos."""
        pasos = []

        # Recorremos toda la cuadrícula de izquierda a derecha y de arriba a abajo.
        for fila in range(self.TAMANO_SOPA):
            for columna in range(self.TAMANO_SOPA):
                # DESCARTAR: si la casilla no tiene la primera letra de la palabra, no puede ser inicio.
                if cuadricula[fila][columna] != palabra[0]:
                    continue

                # Registramos el intento desde esta casilla candidata.
                pasos.append(
                    f"Paso {len(pasos) + 1}: empiezo en ({fila + 1},{columna + 1}) con '{palabra[0]}'"
                )

                # ELEGIR: iniciamos el camino con esta coordenada y la agregamos al conjunto de visitadas.
                # Usamos 'visitadas' en lugar de alterar 'cuadricula' para que la sopa nunca se modifique.
                camino = [(fila, columna)]
                visitadas = {(fila, columna)}

                # EXPLORAR: intentamos formar el resto de la palabra desde indice 1 (segunda letra).
                if self.explorarDesdeCelda(
                    cuadricula, palabra, 1, fila, columna, camino, visitadas, pasos
                ):
                    return True, camino, pasos

                # DESHACER / cierre de intento: si todo el árbol desde esta casilla falló,
                # informamos que no sirvió como inicio y el ciclo probará la siguiente coincidencia.
                pasos.append(
                    f"Paso {len(pasos) + 1}: ({fila + 1},{columna + 1}) no sirve como inicio"
                )

        return False, [], pasos

    def explorarDesdeCelda(
        self,
        cuadricula,
        palabra,
        indice_letra,
        fila,
        columna,
        camino,
        visitadas,
        pasos,
    ):
        """Explora recursivamente vecinos ortogonales (sin diagonales ni repetir casilla)."""
        # CASO BASE: cuando indice_letra alcanza la longitud de la palabra, ya ubicamos todas las letras.
        if indice_letra == len(palabra):
            return True

        letra_buscada = palabra[indice_letra]

        # Probamos únicamente los 4 vecinos permitidos: abajo, izquierda, derecha y arriba.
        for delta_fila, delta_columna in self.DIRECCIONES_SOPA:
            nueva_fila = fila + delta_fila
            nueva_columna = columna + delta_columna

            # DESCARTAR (poda 1): ignorar coordenadas que se salen de los límites 0..9.
            # ¿Qué pasa si se quita? Se produciría IndexError o índices negativos envolventes en listas.
            if not (
                0 <= nueva_fila < self.TAMANO_SOPA
                and 0 <= nueva_columna < self.TAMANO_SOPA
            ):
                continue

            # DESCARTAR (poda 2): no se puede pasar dos veces por la misma casilla en una palabra.
            # ¿Qué pasa si se quita? El camino podría devolverse sobre sí mismo creando ciclos o reutilizando letras.
            if (nueva_fila, nueva_columna) in visitadas:
                continue

            # DESCARTAR (poda 3): si la casilla vecina no contiene la siguiente letra, no seguimos esa rama.
            # ¿Qué pasa si se quita? Formaría palabras incorrectas ignorando las letras de la cuadrícula.
            if cuadricula[nueva_fila][nueva_columna] != letra_buscada:
                continue

            # ELEGIR: marcamos la casilla como visitada, la añadimos al camino y registramos el avance.
            visitadas.add((nueva_fila, nueva_columna))
            camino.append((nueva_fila, nueva_columna))
            prefijo = "".join(
                cuadricula[fila_camino][columna_camino]
                for fila_camino, columna_camino in camino
            )
            pasos.append(
                f"Paso {len(pasos) + 1}: '{letra_buscada}' en ({nueva_fila + 1},{nueva_columna + 1})  camino: {prefijo}"
            )

            # EXPLORAR: seguimos buscando la letra indice_letra + 1 desde la nueva casilla.
            if self.explorarDesdeCelda(
                cuadricula,
                palabra,
                indice_letra + 1,
                nueva_fila,
                nueva_columna,
                camino,
                visitadas,
                pasos,
            ):
                return True

            # DESHACER: si esa vecina no llevó a completar la palabra, registramos el retroceso
            # y quitamos la casilla tanto de 'camino' como de 'visitadas' para que pueda usarse en otra ruta.
            # ¿Qué pasa si se quita visitadas.remove(...)? Casillas exploradas en caminos fallidos
            # quedarían bloqueadas permanentemente, impidiendo encontrar rutas válidas que las necesiten.
            pasos.append(
                f"Paso {len(pasos) + 1}: retrocedo, ({nueva_fila + 1},{nueva_columna + 1}) no lleva a '{palabra[indice_letra + 1]}'"
            )
            camino.pop()
            visitadas.remove((nueva_fila, nueva_columna))

        return False

    def imprimirRecorridoSopa(self, cuadricula, palabra, camino):
        """Dibuja el recorrido encontrado sobre la cuadrícula usando '-' y '|'."""
        # Conjunto de coordenadas del camino ganador para decidir rápidamente si va letra o '.'.
        casillas_camino = set(camino)
        # Guardan solo conexiones entre pasos CONSECUTIVOS del camino (no uniones falsas entre adyacentes).
        enlaces_horizontales = set()
        enlaces_verticales = set()

        # Recorremos cada par consecutivo (paso i -> paso i+1) para saber si se movió horizontal o vertical.
        for indice in range(len(camino) - 1):
            fila_actual, columna_actual = camino[indice]
            fila_siguiente, columna_siguiente = camino[indice + 1]
            if fila_actual == fila_siguiente:
                # Guardamos (fila, columna_izquierda) para dibujar '-' entre columna_izquierda y +1.
                enlaces_horizontales.add(
                    (fila_actual, min(columna_actual, columna_siguiente))
                )
            else:
                # Guardamos (fila_superior, columna) para dibujar '|' debajo de fila_superior.
                enlaces_verticales.add(
                    (min(fila_actual, fila_siguiente), columna_actual)
                )

        # Cada columna deja 3 espacios entre letras para que quepa ' - '.
        encabezado = (
            "     "
            + "   ".join(str(columna) for columna in range(1, self.TAMANO_SOPA))
            + f"  {self.TAMANO_SOPA}"
        )
        linea_borde = "   +" + "-" * 39 + "+"

        print(f"\nRecorrido de {palabra}:")
        print(encabezado)
        print(linea_borde)

        for fila in range(self.TAMANO_SOPA):
            # Construimos la línea de letras/puntos con '-' donde haya enlace horizontal.
            partes_fila = []
            for columna in range(self.TAMANO_SOPA):
                simbolo = (
                    cuadricula[fila][columna]
                    if (fila, columna) in casillas_camino
                    else "."
                )
                partes_fila.append(simbolo)
                if columna < self.TAMANO_SOPA - 1:
                    conector = (
                        " - " if (fila, columna) in enlaces_horizontales else "   "
                    )
                    partes_fila.append(conector)
            print(f"{fila + 1:>2} | {''.join(partes_fila)} |")

            # Entre fila 'fila' y 'fila + 1' imprimimos una fila intermedia solo con '|' donde haya enlace vertical.
            if fila < self.TAMANO_SOPA - 1:
                partes_espacio = []
                for columna in range(self.TAMANO_SOPA):
                    barra = "|" if (fila, columna) in enlaces_verticales else " "
                    partes_espacio.append(barra)
                    if columna < self.TAMANO_SOPA - 1:
                        partes_espacio.append("   ")
                print(f"   | {''.join(partes_espacio)} |")

        print(linea_borde)

    # ------------------------------------------------------------------
    # Menú principal
    # ------------------------------------------------------------------

    def mostrarMenu(self):
        """Imprime el menú principal del proyecto."""
        linea_borde = "=" * self.ANCHO_MENU
        print(f"\n{linea_borde}")
        print("PROYECTO BACKTRACKING · Técnicas de Programación")
        print(linea_borde)
        print("1. Cadenas binarias sin dos 1 seguidos")
        print("2. Combinaciones: elegir k de n")
        print("3. Paréntesis balanceados")
        print("4. Sudoku 4 x 4")
        print("5. Sopa de letras")
        print("0. Salir")

    def iniciarPrograma(self):
        """Ejecuta el ciclo principal del menú hasta que el usuario elija salir."""
        # El menú permanece activo después de cada ejercicio hasta que se elija 0 (Salir).
        while True:
            self.mostrarMenu()
            opcion = self.pedirEntero("Elija una opción: ", 0, 5)

            if opcion == 0:
                print("Programa finalizado.")
                break
            elif opcion == 1:
                self.ejecutarCadenasBinarias()
            elif opcion == 2:
                self.ejecutarCombinaciones()
            elif opcion == 3:
                self.ejecutarParentesis()
            elif opcion == 4:
                self.ejecutarSudoku()
            elif opcion == 5:
                self.ejecutarSopaLetras()


# Punto de entrada cuando se ejecuta este archivo directamente desde la consola.
if __name__ == "__main__":
    ProyectoBacktracking().iniciarPrograma()
