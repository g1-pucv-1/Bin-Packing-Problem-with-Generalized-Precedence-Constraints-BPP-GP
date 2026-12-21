# Prueba a 300 s con 12 GiB (combinada)

Corridas repetidas con 12 GiB: 39; reutilizadas de 4 GiB: 175
Opción B: solo se repitieron los pares decisivo. Las demás corridas sin memoria siguen con 4 GiB, así que los totales de población son MIXTOS y no sustituyen a los del experimento 18.
Estados de las repetidas: {('baseline', 'TIME_LIMIT'): 30, ('baseline', 'MEMORY_LIMIT'): 6, ('baseline', 'OPTIMAL'): 3}
Pico máximo con 12 GiB: 12.00 GiB

Corridas sin memoria por brazo: Counter({'baseline': 37, 'guided': 18, 'iterativa': 11})
Estados: Counter({('metodo', 'OPTIMAL'): 69, ('baseline', 'TIME_LIMIT'): 41, ('baseline', 'MEMORY_LIMIT'): 37, ('metodo', 'MEMORY_LIMIT'): 29, ('baseline', 'OPTIMAL'): 29, ('metodo', 'TIME_LIMIT'): 9})

===== brecha1 (método guided) =====
decisivo: 36 pares | original certifica 10 (mediana 168.0 s, rango 85.9-293.0) | método certifica 36 (mediana 3.1 s)
   sin memoria: {'baseline': 3}
   original alcanza instance_n=500_365 separation-01 en 112.6 s (método 3.0 s)
   original alcanza instance_n=1000_441 separation-01 en 215.0 s (método 3.2 s)
   original alcanza instance_n=1000_449 separation-01 en 90.9 s (método 3.1 s)
   original alcanza instance_n=500_302 separation-03 en 264.7 s (método 3.1 s)
   original alcanza instance_n=500_314 separation-03 en 293.0 s (método 3.1 s)
   original alcanza instance_n=500_323 separation-03 en 147.8 s (método 3.1 s)
   original alcanza instance_n=500_7 separation-03 en 188.3 s (método 3.1 s)
   original alcanza instance_n=750_224 separation-03 en 123.6 s (método 3.1 s)
   original alcanza instance_n=750_63 separation-03 en 246.1 s (método 3.6 s)
   original alcanza instance_n=1000_223 separation-03 en 85.9 s (método 3.1 s)
ninguno: 31 pares | original certifica 7 (mediana 112.6 s, rango 81.0-252.1) | método certifica 7 (mediana 113.2 s)
   sin memoria: {'baseline': 18, 'guided': 18}
   instance_n=500_279 separation-01: original 84.2894539, método 83.727132
   instance_n=500_293 separation-01: original 89.497267, método 87.0192088
   instance_n=1000_443 separation-01: original 134.6096209, método 139.0077433
   instance_n=500_315 separation-03: original 182.4234729, método 180.504373
   instance_n=500_319 separation-03: original 252.1316954, método 247.3769256
   instance_n=750_370 separation-03: original 112.6159014, método 113.2219836
   instance_n=1000_438 separation-03: original 80.9614727, método 83.6135631
solo los pares de la prueba (67 pares): certifica original 17, método 43; decisivos 26-0, p signo 3e-08; RMST(300) original 264.25 s, método 123.09 s, Δ -141.16 s
población completa (151 pares): certifica original 101, método 127; decisivos 26-0, p signo 3e-08; RMST(300) original 125.72 s, método 60.26 s, Δ -65.46 s

===== brecha23 (método iterativa) =====
decisivo: 18 pares | original certifica 5 (mediana 115.1 s, rango 80.5-155.1) | método certifica 18 (mediana 3.3 s)
   sin memoria: {'baseline': 3}
   original alcanza instance_n=500_166 separation-03 en 155.1 s (método 3.1 s)
   original alcanza instance_n=500_21 separation-03 en 115.1 s (método 3.5 s)
   original alcanza instance_n=750_241 separation-03 en 119.5 s (método 3.7 s)
   original alcanza instance_n=750_279 separation-03 en 82.0 s (método 23.9 s)
   original alcanza instance_n=1000_434 separation-03 en 80.5 s (método 64.4 s)
ninguno: 22 pares | original certifica 7 (mediana 130.9 s, rango 85.3-294.7) | método certifica 8 (mediana 148.4 s)
   sin memoria: {'baseline': 13, 'iterativa': 11}
   instance_n=500_14 separation-03: original None, método 165.1332026
   instance_n=500_237 separation-03: original None, método 296.0796017
   instance_n=750_250 separation-03: original 100.8740681, método 101.0177619
   instance_n=750_288 separation-03: original 85.2593178, método 86.966922
   instance_n=750_292 separation-03: original 125.4907438, método 125.7256773
   instance_n=750_295 separation-03: original 130.9110819, método 131.5699732
   instance_n=750_297 separation-03: original 218.7437928, método 226.7447685
   instance_n=1000_377 separation-03: original 287.6210145, método 218.1792658
   instance_n=1000_396 separation-03: original 294.7025905, método None
solo los pares de la prueba (40 pares): certifica original 12, método 26; decisivos 15-1, p signo 0.00052; RMST(300) original 254.90 s, método 142.30 s, Δ -112.59 s
población completa (97 pares): certifica original 69, método 83; decisivos 15-1, p signo 0.00052; RMST(300) original 113.73 s, método 66.16 s, Δ -47.57 s

===== Lectura prefijada: decisivos a 75 s =====
brecha1 {'original agota 300 s (el método resuelve y el original no)': 23, 'original certifica (adelanto)': 10, 'original termina en MEMORY_LIMIT (indeterminado)': 3}
brecha23 {'original agota 300 s (el método resuelve y el original no)': 10, 'original termina en MEMORY_LIMIT (indeterminado)': 3, 'original certifica (adelanto)': 5}
