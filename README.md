# Proyecto #2 — Maze Solver (BFS/DFS/Greedy/A*)

## Formato de entrada

Archivo `.txt` rectangular (idealmente `128x128`) donde:

- `0` = celda transitable
- `1` = pared
- `2` = inicio (puede haber múltiples)
- `3` = salida/meta (puede haber múltiples)

Se aceptan líneas:

- **Sin separadores** (ej. `010203...`)
- **Con espacios** (ej. `0 1 0 2 0 3 ...`)

## Ejecución

Caso base (usa el **primer** `2` encontrado como inicio) y corre todos los algoritmos:

```bash
python main.py --maze test_maze.txt
```

Simulaciones con inicios aleatorios (en celdas transitables `0` o `2`), usando semilla fija:

```bash
python main.py --maze test_maze.txt --simulations 30 --seed 123 --csv results.csv
```

## Interfaz gráfica (puntos extra)

Interfaz en `Tkinter` para visualizar el laberinto, ejecutar algoritmo/heurística y ver animación:

```bash
python gui.py --maze test_maze.txt
```

Desde la UI puedes:

- elegir `BFS`, `DFS`, `Greedy`, `A*`
- elegir `manhattan` / `euclidean` para Greedy y A*
- ajustar inicio (`row,col`)
- ver exploración en tiempo real (frontera, expansión, camino final)
- ver métricas en pantalla

## Salidas

Imprime por corrida:

- algoritmo
- heurística (si aplica)
- inicio
- salida alcanzada (o `None`)
- longitud del camino (número de pasos)
- nodos explorados (nodos expandidos)
- tiempo (ms)
- branching factor (promedio de vecinos válidos generados por expansión)
- camino (lista de coordenadas) y/o overlay ASCII (opcional)

## Prioridad de movimientos

En todos los algoritmos se respeta:

1. Arriba
2. Derecha
3. Abajo
4. Izquierda

