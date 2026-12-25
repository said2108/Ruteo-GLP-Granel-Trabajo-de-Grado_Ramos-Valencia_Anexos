"""Analisis de sensibilidad de la ruta historica al orden de visita (apartado 5.3.4.4).

Uso: copiar este archivo en la carpeta "Ruteo GLP" y ejecutar
     python analisis_sensibilidad.py
Usa los mismos datos, distancias, peajes y regla de asignacion que historico.py.
Solo cambia el ORDEN en que cada vehiculo visita a sus clientes.
"""
import random
import sys
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).with_name('.vendor')))

from historico import (_calcular_metricas_ruta, _distancia, _parada_pedido, _parada_planta,
                       _peaje, pedidos_por_fecha, reconstruir_escenario_empirico)

PARAMETROS = {
    'planta': {'ciudad': 'YUMBO', 'lat': 3.5834898, 'lon': -76.4952664},
    'vehiculos': [
        {'id': 1, 'capacidad': 10500, 'consumo': 0.1725, 'costo_peaje': 18500},
        {'id': 2, 'capacidad': 4800, 'consumo': 0.1019, 'costo_peaje': 12000},
    ],
    'costo_galon': 15900,
}

# Fecha -> costo optimo que entrega el modelo (Tabla 5)
JORNADAS = {
    'E1': ('2023-01-02', 445411), 'E2': ('2024-08-06', 648491), 'E3': ('2024-02-21', 348993),
    'E4': ('2024-06-04', 527028), 'E5': ('2023-04-05', 777421), 'E6': ('2023-07-28', 639469),
    'E7': ('2024-04-26', 727882), 'E8': ('2023-04-22', 701231), 'E9': ('2024-07-26', 693170),
}
REPETICIONES = 2000


def costo(vid, pedidos):
    return _calcular_metricas_ruta(vid, pedidos, 0, PARAMETROS)['costo_total'] if pedidos else 0


def vecino_mas_cercano(pedidos):
    pendientes, ruta = list(pedidos), []
    actual = _parada_planta(PARAMETROS['planta'])
    while pendientes:
        sig = min(pendientes, key=lambda p: _distancia(actual, _parada_pedido(p)))
        pendientes.remove(sig)
        ruta.append(sig)
        actual = _parada_pedido(sig)
    return ruta


def mejor_orden(vid, pedidos):
    """Costo minimo de visitar esos clientes con ese vehiculo (programacion dinamica)."""
    if not pedidos:
        return 0
    veh = next(v for v in PARAMETROS['vehiculos'] if v['id'] == vid)
    nodos = [_parada_planta(PARAMETROS['planta'])] + [_parada_pedido(p) for p in pedidos]
    c = [[0 if a is b else _distancia(a, b) * veh['consumo'] * PARAMETROS['costo_galon']
          + _peaje(a['ciudad'], b['ciudad']) * veh['costo_peaje'] for b in nodos] for a in nodos]
    m, inf = len(pedidos), float('inf')
    dp = [[inf] * m for _ in range(1 << m)]
    for i in range(m):
        dp[1 << i][i] = c[0][i + 1]
    for s in range(1, 1 << m):
        for i in range(m):
            base = dp[s][i]
            if base == inf:
                continue
            for j in range(m):
                if not s >> j & 1:
                    t = s | 1 << j
                    dp[t][j] = min(dp[t][j], base + c[i + 1][j + 1])
    return min(dp[-1][i] + c[i + 1][0] for i in range(m))


def main():
    random.seed(1)
    filas = []
    print(f"{'Esc.':5}{'Registro':>10}{'Aleatorio':>11}{'Cercano':>10}{'Mejor':>8}   (reduccion del costo, %)")
    for esc, (fecha, propuesto) in JORNADAS.items():
        emp = reconstruir_escenario_empirico(pedidos_por_fecha(fecha), PARAMETROS)
        pedidos = {p['id_cliente']: p for p in pedidos_por_fecha(fecha)}
        grupos = {vid: [pedidos[p['nodo']] for p in r['paradas'] if p['nodo'] != 'Planta']
                  for vid, r in emp['rutas'].items()}
        total = lambda f: sum(f(v, g) for v, g in grupos.items())
        costos = [
            emp['costo_total'],
            median(total(lambda v, g: costo(v, random.sample(g, len(g)))) for _ in range(REPETICIONES)),
            total(lambda v, g: costo(v, vecino_mas_cercano(g))),
            total(mejor_orden),
        ]
        filas.append([100 * (1 - propuesto / x) for x in costos])
        print(f"{esc:5}" + ''.join(f"{x:{w}.1f}" for x, w in zip(filas[-1], (10, 11, 10, 8))), flush=True)
    print(f"{'Prom.':5}" + ''.join(f"{mean(col):{w}.1f}" for col, w in zip(zip(*filas), (10, 11, 10, 8))))


if __name__ == '__main__':
    main()
