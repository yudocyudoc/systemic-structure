# E3 — contrato estructural v0.1 (exploratorio, 2026-12-02)

## Pregunta
¿Un encoder pequeño representa relaciones y composiciones con invariancia a nombres y dominio, pero sensibilidad a dirección, signo y evidencia? No se presupone que un encoder clasifique arquetipos completos. E1 mostró 4/24 afirmaciones recuperadas en ventanas y 1/10 motivos completos, una revisión exploratoria no independiente. La etiqueta de grafo no equivale a evidencia textual.

## Antecedentes y alcance
- Gentner (1983), https://doi.org/10.1207/s15516709cog0702_3: correspondencia relacional como fundamento conceptual, no garantía de un embedding.
- Schoenenberger et al. (2015), https://doi.org/10.1002/sdr.1526: resumen editorial verificado, dos algoritmos para cuatro arquetipos genéricos de Wolstenholme en modelos Maintenance y World Dynamics. Texto completo y suplementos no recuperados; no implementamos ni atribuimos sus criterios a nuestro oráculo.
- Reichert et al., CLD+, https://doi.org/10.1080/13645579.2025.2606200: resumen editorial verificado (página completa no accesible); distingue nodos stock/rate/auxiliary, enlaces materiales e informacionales, y demoras como nodos/subsistemas. Inspiración para separar niveles, no implementación compatible ni estándar obligatorio. Materiales y ecuaciones quedan fuera de v0.1.
- HANS https://aclanthology.org/P19-1334/ y COGS https://aclanthology.org/2020.emnlp-main.731/: resúmenes originales verificados, controles contra atajos léxicos/sintácticos y composiciones no vistas. Sus resultados no son resultados de SD.
- CLUTRR https://aclanthology.org/D19-1458/ pendiente de revisión específica; no incorporado como dataset.

## Unidades de reconocimiento
1. Entidades/variables identificadas localmente (no personas u objetos indistintos); identidad semántica y resolución de correferencia es una tarea separada.
2. Claim: source, target, claim_status, influence_sign, context, attribution, evidence(document, SHA256, start/end Unicode offsets, quote), delay. Status: asserted, negated, uncertain, association, unresolved. Sign +/-/unknown. Una negación no crea una arista negativa. Una disminución de A que disminuye B expresa signo positivo; efecto no monotónico/regímenes heterogéneos quedan unknown o contextos distintos. Delay explicit/explicit_none/unknown, no duración inferida.
3. Proyección: solo afirmaciones en un contexto y atribución explícitos; contradicción afirmada/negada no se proyecta; signos contradictorios quedan unknown, flag visible. Las afirmaciones rechazadas se conservan en entradas; no se infiere inexistencia de influencia. La atribución puede ser autor, entrevistado o hipótesis del modelo. No combinar escenarios/speakers sin justificación. Un mismo documento no basta.
4. Motivos: arista, cadena A→B→C, bifurcación A→B y A→C, convergencia A→C y B→C, triángulo transitivo y ciclo dirigido. Triadas inducidas distinguen aristas adicionales; ciclos simples (incluidas autorrelaciones) pueden tener cuerdas. Producto de signos conocidos da R/B; desconocido no es positivo. Coexistencia de motivos, multilabel. No se infiere dominancia, estabilidad ni cambio temporal.
5. Acumulación, restricciones de capacidad, retardos, acoplamiento entre loops y flujos materiales requieren información adicional; no se deducen de una triada. Acoplamiento se puede describir por nodos/aristas compartidos, no implica interacción dinámica demostrada. Un stock cumple balance de entradas/salidas en un modelo cuantitativo; su nombre no basta. Mantener roles provisionales unknown y reservar enlaces materiales/informacionales y ecuaciones para E4.

## Equivalencia por nivel
L1: isomorfismo de grafo dirigido completo, permite renombrado. L2: isomorfismo preservando signo; si falta un signo y existe mapeo compatible, unresolved; si ningún mapeo compatible, different. L3 parcial: además roles y marcas de demora; no es equivalencia stock-flow completa. No confundir motivo inducido con grafo completo.
L4: equivalencia de ecuaciones bajo transformación explícita de variables/unidades/tiempo; no implementada. L5: equivalencia de comportamiento/intervenciones para observables e inputs declarados; no implementada. Trayectorias coincidentes no prueban L4. Ejemplo analítico: x'=-x+ay, y'=ax-y. a=.5 y a=2 comparten signos, autodecaimiento y loop R; eigenvalores -1±a, estabilidad distinta. No inferir comportamiento a partir de signo.
El oráculo compara grafos anotados, no mundos. Un resultado 'different' con texto parcial no prueba que el mecanismo real sea diferente.

## Contraejemplos de texto (originales, no ReCITE)
- “Más ventas permiten contratar más personal. Más personal permite atender más pedidos.” cadena; no retorno establecido.
- “Más ventas permiten contratar más personal. Más personal aumenta las ventas.” R si ambas afirmaciones describen el mismo contexto.
- “Un inventario mayor reduce el déficit. Un déficit mayor aumenta la reposición. La reposición incrementa el inventario.” B.
- “El inventario no afecta las ventas.” negated; no arista negativa.
- “El inventario se correlaciona con las ventas.” association; no enlace causal establecido.
- “Quizá la reposición dependa de ventas.” uncertain; no enlace afirmado.
- “Más ventas reducen el tiempo de espera” vs “Menos ventas aumentan el tiempo de espera”: misma influencia negativa en el régimen declarado.
- Cambio de orden, voz pasiva, paráfrasis y nombres nuevos deben conservar etiqueta; inversión de un enlace debe cambiar correspondencia alineada, pero puede conservar isomorfismo sin anclajes (A→B vs B→A). Usar motivos asimétricos o evaluar identidad anclada para medir dirección.
- Eliminar el único fragmento de cierre: evidencia de ciclo insuficiente, no 'no existe ciclo'. No usar ausencia de anotación como negativo empírico.

## Contrato experimental E4/E5
Separar texto, anotación de claims, evidencia y descriptor exacto. Oráculo no lee lenguaje; validación semántica requiere anotación/auditoría independiente de generador. Registrar progenitor, familia, plantilla, dominio, licencia y partición. Probar pares mínimos de signo/dirección/negación/eliminación, distractores, nuevas composiciones, misma estructura otro dominio y mismo vocabulario estructura distinta. Distinción de evidencia insuficiente como estado epistémico, no clase de grafo. Reservar ReCITE fuera de entrenamiento.
No usar solo accuracy; reportar errores por control, acierto conjunto de pares, métricas por tarea, abstención. No decidir pooling, arquitectura o fine-tuning en E3.
## Implementación mínima
experiments/e3/contract.py: proyección, equivalencia y motivos. tests sintéticos en mismo directorio. Oráculo opera en grafos pequeños (triadas O(n^3), enumeración de ciclos acotada); no es extractor lingüístico ni motor de simulación. Casos sintéticos no prueban aprendizaje. Los spans verifican identidad, no veracidad de la anotación. Comparación typed parcial y sin semántica material. No cambiar E1 ni Buffalo.
