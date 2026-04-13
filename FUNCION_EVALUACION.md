# Funcion de evaluacion 3D: version "cubo con actitud"

## 1) Perspectiva fija del agente
- Todo se evalua desde el jugador del estado raiz (`self.estado.jugador`).
- Traduccion: no me mareo por cambios de turno, siempre se quien soy y a quien quiero hacer sufrir.

## 2) Terminales: cielo o infierno
- Si ya hay victoria/derrota, devuelve `terminal_gana` o `terminal_pierde`.
- En terminos tecnicos: ganar manda, perder apesta, fin del debate.

## 3) Lineas ganadoras en 3D
- Genera todas las lineas de longitud `k` en el cubo `n*n*n` (ejes, diagonales de plano y diagonales espaciales).
- Cada linea se puntua por cantidad de fichas propias/rivales con una curva `fichas^exponente`.
- Si una linea tiene ambos jugadores, se ignora (linea bloqueada, cero poesia).

## 4) Amenazas directas
- Simula cada jugada posible y cuenta cuantas ganan en 1 movimiento.
- Usa `amenaza_propia` y `amenaza_rival` (defensa un poco mas pesada que ataque, por supervivencia basica).

## 5) Doble amenaza estructural
- Si hay varias lineas distintas en estado "k-1 y una vacia", mete bonus/penal (`doble_amenaza_propia` y `doble_amenaza_rival`).
- Es la version 3D del "te gano por dos lados y lloramos todos".

## 6) Geometria del cubo
- Premia ocupar celdas centrales (1 o 8 segun paridad de `n`) y esquinas del cubo.
- Centro = control; esquina = rutas diagonales con intenciones oscuras.

## 7) Iniciativa
- Un mini bono si es tu turno (`iniciativa`), mini castigo si no.
- Porque mover primero no es gratis, pero tampoco milagroso.

Resumen corto: tactica inmediata + posicion en 3D + paranoia preventiva = agente menos ingenuo y mas peligroso.
