# Más allá de la verificación humana

**Autor:** Federico Muzi

**Contacto:** federicomuzi@gmail.com

## Conocimiento = Aplicabilidad × (Memoria × Razonamiento × Consistencia × Solidez)

## Prólogo

Este paper no empezó como un paper. Parte de una observación: el conocimiento no crece de forma pareja, se acelera. Cada capa nueva de tecnología comprime el tiempo hasta el próximo salto, y lo que antes llevaba una generación ahora lleva años, y lo que llevaba años ahora lleva meses. Esa observación tiene forma de ecuación: **C = M × R**. El conocimiento es memoria por razonamiento. No es una suma sino un producto, y en esa diferencia está todo: si se duplican las dos cosas, el conocimiento no se duplica, se cuadruplica. La aceleración no lineal deja de ser una intuición y pasa a ser una consecuencia de la forma de la ecuación.

Lo que sigue es lo que pasó cuando se tomó en serio esa fórmula y se la empujó hasta ver dónde se rompía.

**El recorrido**

- **Sección 1** presenta la fórmula original, C = M × R, y por qué el producto da aceleración no lineal.
- **Sección 2** explica qué es lo que realmente se acelera: no la cantidad bruta de conocimiento, sino la caída de la fricción entre tener una idea y verificarla.
- **Secciones 3 a 5** introducen el factor K de consistencia: su definición anclada en el principio de no contradicción, sus tres componentes y la ecuación extendida C = M × R × K.
- **Sección 6** pone la fórmula a prueba con la criptografía, a partir de lo que dijo Sam Altman sobre modelos que encuentran fallas en el cifrado actual.
- **Secciones 7 y 8** revisan los antecedentes y concluyen que la fórmula, tal como está planteada, no aparece formulada así en ninguno.
- **Sección 9** suma el factor S de solidez criptográfica, con sus seis componentes y sus ponderados.
- **Sección 10** hace explícito el supuesto de accesibilidad humana: qué pasa cuando nadie puede leer lo que hay en M.
- **Sección 11** marca el límite de volumen: aun con acceso, el juicio humano no escala.
- **Sección 12** plantea el problema de confiar en conocimiento que no podemos verificar y la migración de la confianza del resultado al proceso.
- **Sección 13** incorpora la aplicabilidad como un factor que multiplica el producto: C = A × (M × R × K × S). La forma con exponente, C = (M × R × K × S)^A, queda como la lectura conceptual en logaritmos.
- **Sección 14** cuantifica, de forma tentativa, cuatro riesgos: colapso criptográfico, falsa confianza, concentración y profecía autocumplida.
- **Sección 15** muestra que R es una cartera de algoritmos y que su progreso se mide en escala logarítmica.
- **Sección 16** identifica la competencia entre inteligencias artificiales como el motor de ese ritmo.
- **Sección 17** aplica la fórmula sobre sí misma y propone cómo someterla a crítica externa, con casos históricos y un diseño cuasi-experimental.
- **Sección 18** enfrenta el problema de la IA como caja negra y propone la cadena de procedencia para volverla gris.
- **Sección 19** operacionaliza M, R, K, S y A: un protocolo de medición para cada factor en un dominio acotado, con unidades y ejemplos ilustrativos.
- **Sección 20** admite la objeción de falsabilidad: hoy la fórmula es un marco heurístico, y enumera la medición mínima que la volvería falsable en la práctica.
- **Sección 21** cierra con la tesis de que la verificación humana no es solo un rol estructural: es lo que define el límite de A, porque quien fija el propósito fija el techo del conocimiento.

**La pregunta**

Todas las secciones, de una forma u otra, vuelven a la misma pregunta. Si el conocimiento se acelera más rápido que la capacidad humana de verificarlo, ¿qué sostiene la confianza? Este paper no promete cerrarla. Intenta, en cambio, mostrar con la mayor precisión posible dónde está, por qué no se puede esquivar y quién tiene que hacerse cargo de ella.

## Índice

- **Prólogo**
- **1.** La fórmula original: C = M × R
- **2.** Por qué se acelera el conocimiento: menos fricción entre idea y verificación
- **3.** El factor K de consistencia
- **4.** Los tres componentes de K
- **5.** La ecuación extendida: C = M × R × K
- **6.** La conexión con Sam Altman y la criptografía
- **7.** Antecedentes encontrados
- **8.** Conclusión de los antecedentes
- **9.** El factor S: solidez criptográfica y sus ponderados
- **10.** El supuesto de accesibilidad humana
- **11.** El límite de volumen
- **12.** La confianza en el conocimiento que los humanos no pueden verificar
- **13.** La aplicabilidad como factor A
- **14.** Evaluación de riesgos cuantificados
- **15.** Diversificación algorítmica y escala logarítmica
- **16.** La competencia entre inteligencias artificiales
- **17.** La fórmula aplicada sobre sí misma: crítica externa y diseño cuasi-experimental
- **18.** La caja negra y la cadena de procedencia
- **19.** Operacionalización de M, R, K, S y A en un dominio acotado
- **20.** La objeción de falsabilidad: marco heurístico, no modelo predictivo
- **21.** Cierre: la verificación humana como límite de A
- Notas y referencias

## 1. La fórmula original: C = M × R
- **C** es el conocimiento.
- **M** es la memoria, es decir, todo lo acumulado y disponible.
- **R** es el razonamiento, la capacidad de combinar, inferir y sacar conclusiones.

La clave es que las variables se multiplican, no se suman. Si fuera una suma, duplicar M y R duplicaría C. Como es un producto, duplicar las dos cuadruplica C: (2M) × (2R) = 4 × (M × R). Mejorar las dos cosas a la vez rinde mucho más que mejorar cada una por separado, y de ahí sale la aceleración no lineal.

## 2. Por qué se acelera el conocimiento: menos fricción entre idea y verificación
La curva no mide cuánto conocimiento se produce por día. Lo que cae es la fricción entre tener una idea y comprobar si es cierta. En los años sesenta, sintetizar una molécula nueva para probar una hipótesis llevaba meses de laboratorio. Hoy un modelo de lenguaje permite explorar, filtrar y descartar hipótesis en minutos. El salto viene de que el ciclo de probar y corregir se acortó muchísimo. Cada capa nueva de tecnología comprime el tiempo hasta el próximo salto.

**Antecedentes.** La idea de que el progreso se acelera no es nueva. Ray Kurzweil la formuló como la "ley de los rendimientos acelerados", en la que crece incluso la tasa de crecimiento.[^kurzweil] Derek de Solla Price mostró que la ciencia crece en forma exponencial, aunque advirtió que esa curva termina saturándose, como una logística.[^price] Del otro lado, William Nordhaus encontró que la aceleración depende de cuánto pueda la información sustituir a los insumos convencionales, y concluyó que la singularidad no está cerca.[^nordhaus] Y Bloom, Jones, Van Reenen y Webb mostraron que cada idea nueva cuesta cada vez más esfuerzo de investigación.[^bloom] La literatura sobre crecimiento económico discute justamente si el conocimiento tiene efecto escala (Romer) o si los rendimientos decrecientes lo frenan (Jones).[^jones] Lo propio de este paper es derivar la aceleración de la forma producto de M × R, y esa derivación tiene que vérselas con esta evidencia.

### La tensión con la economía de las ideas

Bloom, Jones, Van Reenen y Webb muestran que la productividad de la investigación cae: cada vez hacen falta más investigadores para sostener el mismo ritmo de avance. Eso golpea directo al corazón de C = M × R. Si más memoria y más razonamiento cuadruplicaran el conocimiento, la curva empírica debería ir para arriba, no para abajo.

La salida verbal es fácil: un K bajo o un A bajo absorben el golpe. Pero la sección 20 condena las explicaciones que se ajustan después de mirar el resultado. Si K y A son la respuesta, tienen que predecir algo antes de que se mida.

La sección 15 ya tiene la pieza: R avanza en escala logarítmica, cada mejora multiplica, y los escalones llegan cada vez más seguido. Bloom dice que cada idea cuesta más esfuerzo. No se contradicen, si se separan dos cosas: el ritmo al que llegan los pasos y el costo de cada paso. Los escalones pueden llegar más seguido porque crecen el esfuerzo total y el cómputo invertidos, no porque cada escalón sea más barato. En una línea: el producto M × R no afirma que el conocimiento crece sin costo. Afirma que crece más rápido que la suma. El costo creciente de cada idea es el precio de ese múltiplo, no su refutación.

**Una predicción testeable.** Acá conviene ser precisos con K. Como K va de 0 a 1, un K alto y constante no puede, literalmente, "compensar" un costo por idea que sube. Lo que sí se puede comparar es la trayectoria de K en el tiempo. La predicción es esta: en dominios donde K se mantiene estable por diseño, como la matemática formal verificada o el código con pruebas automáticas, la caída de la productividad de la investigación debería ser menor que en dominios donde K se degrada, como la ciencia con incentivos de publicación o el conocimiento institucional. Ahí el producto M × R se filtra por un K que cae. Si donde K es estable la productividad cae menos, y donde K se degrada cae más, la fórmula gana una prueba que no depende de ajustar factores a medida.

Queda una condición difícil: comparar dominios con la misma tasa de crecimiento de M y R. En la práctica no se puede controlar. Es una variable no controlable, como las que enumera la sección 17, y hay que reportarla en lugar de darla por cumplida.

**Romer y Jones.** Romer argumenta que el conocimiento tiene efecto escala: más conocimiento previo hace más productivo al siguiente investigador. Jones argumenta rendimientos decrecientes. La fórmula no toma partido en abstracto. Dice que el efecto escala existe en M × R, pero pasa por K. Cuando el conocimiento previo es consistente, el siguiente investigador parte de una base que multiplica. Cuando es contradictorio o fragmentado, parte de una base que diluye. Así, las dos posiciones quedan unificadas bajo una condición medible, en lugar de quedar como tesis rivales.

## 3. El factor K de consistencia
**Definición:** K es la proporción de afirmaciones en M que no se contradicen entre sí.

- **El fundamento** es el principio de no contradicción de Aristóteles: algo no puede ser y no ser al mismo tiempo y en el mismo sentido. Una memoria llena de contradicciones no suma conocimiento, lo diluye.
- **El refinamiento posible** viene de la teoría de la información. En lugar de una proporción simple, K se puede medir con entropía: cuanto más incierta o contradictoria es la información guardada, más alta es la entropía y más bajo es K.

**Antecedente.** La lógica de bases de conocimiento ya tiene medidas rigurosas de inconsistencia, por ejemplo las que se basan en los subconjuntos inconsistentes mínimos y en valores de Shapley.[^hunter] El K de este paper es una versión simple de esa idea. Lo que no apareció en la búsqueda es su uso como factor multiplicativo del conocimiento.

## 4. Los tres componentes de K
1. **Detección de contradicción:** encontrar los pares de afirmaciones del tipo P y no-P dentro de M.
2. **Resolución:** decidir cuál de las dos manda, ya sea por evidencia, por fuente o por verificación.
3. **Cobertura:** medir qué parte de M ya pasó por ese filtro. Si solo revisaste una fracción de la memoria, K solo vale para esa fracción.

## 5. La ecuación extendida: C = M × R × K
K va de 0 a 1.

- Con **K = 1**, la memoria es completamente consistente y la fórmula vuelve a ser C = M × R.
- Con **K cercano a 0**, la memoria está llena de contradicciones y el conocimiento real se acerca a cero, por más memoria y razonamiento que haya.

K funciona como un multiplicador de calidad: no agrega conocimiento, pero decide cuánto de M × R vale de verdad.

**La normalización de K y S.** K ya está definido como una proporción entre 0 y 1. No es un detalle secundario, es estructural. S, que entra en la sección 9, también. En la operacionalización de la sección 19, K = 1 − (afirmaciones con contradicción abierta / afirmaciones de la muestra), y la cobertura se reporta aparte. S, en esa misma sección, es (afirmaciones que sobreviven a los dos ataques / afirmaciones atacadas). En la versión criptográfica de la sección 9, S es un producto ponderado de componentes entre 0 y 1, así que también cae entre 0 y 1. M y R, en cambio, no tienen techo natural.

De acá salen cuatro efectos:

1. **K y S actúan como frenos multiplicativos.** Si los dos están en 0,8, el producto se reduce al 64%, aunque M y R sean enormes. El crecimiento no lineal solo puede venir de M y R.
2. **El problema del exponente A se agrava.** Con K y S menores o iguales a 1, y con M y R normalizados en un dominio acotado, la base B = M × R × K × S tiende a quedar entre 0 y 1. En ese rango, B^A expande en vez de comprimir, como muestra la nota técnica de la sección 13.
3. **No hay compensación entre factores.** Un S con s₁ cercano a cero colapsa todo el producto.
4. **Medir es más fácil, comparar es más difícil.** K y S son proporciones sin unidades, fáciles de medir. Pero comparar dominios distintos exige normalizar también M y R, y el paper no define cómo.

**Conclusión.** Mientras K y S sean proporciones entre 0 y 1, la única forma que no se comporta de manera contraintuitiva bajo los protocolos de medición es C efectivo = A × (M × R × K × S). La versión B^A queda como descripción de la intención.

## 6. La conexión con Sam Altman y la criptografía
El domingo 6 de diciembre de 2026, en el podcast *The a16z Show*, Sam Altman dijo:

- *"Currently, encryption is based on, like, the limits of human intelligence. So, like, we didn't prove these work, we just haven't figured out how to crack them."*
- *"I expect models that are very good at math to find serious flaws in current cryptographic systems."*

Esto fue después de que OpenAI y Anthropic informaran que sus modelos encontraron debilidades en parte de la criptografía que protege internet.

**Cómo se aplica C = M × R a ese escenario:**

- **Más M:** los modelos tienen memoria de todos los ataques, fallas y técnicas de criptoanálisis conocidas.
- **Más R:** cada vez razonan mejor en matemática y pueden generar ataques nuevos, no solo repetir los viejos.
- **El resultado:** como M y R crecen juntos y se multiplican, la capacidad de encontrar fallas se acelera de forma no lineal. Así, la vida media de un sistema "seguro" se acorta. Un cifrado que antes aguantaba décadas porque nadie lograba romperlo puede caer mucho antes. Altman lo llamó "a canary in the coal mine", un primer aviso de algo más amplio: las máquinas trabajan en tiempo de máquina y las personas en tiempo de personas.

**Contexto y antecedentes del ataque criptográfico con IA.** El uso de aprendizaje automático contra cifrados es anterior a estas declaraciones: Aron Gohr usó redes neuronales para atacar el cifrado Speck en 2019,[^gohr] y el proyecto SALSA atacó, como prueba de concepto en instancias chicas, el problema LWE en el que se apoya parte de la criptografía post-cuántica.[^salsa] El comunicado conjunto de OpenAI y Anthropic confirma que sus modelos encontraron debilidades, aunque aclara que se trata de fallas ya existentes, que no afectan a los estándares post-cuánticos del NIST y que no son una amenaza inmediata.[^comunicado] Esos estándares post-cuánticos se publicaron en agosto de 2024.[^nist]

## 7. Antecedentes encontrados
- **El marco R/K/G de Arcus:** propone que la calidad es aproximadamente f(R) · g(K), con razonamiento y conocimiento multiplicados, porque "anything times almost-nothing is almost-nothing". [Fuente](https://arcusx.ai/library/rkg-derivation.html)
- **El preprint "Plasticity-Weighted Intelligence" (Zenodo):** I = K × P, inteligencia igual a conocimiento acumulado por plasticidad. Tiene la misma estructura multiplicativa, con otras variables. [Fuente](https://doi.org/10.5281/zenodo.19665887)
- **El preprint "A Mathematical Model of Multiplicative Knowledge Growth" (Zenodo):** si la probabilidad de tener un insight crece con lo que ya sabés, el conocimiento crece de forma exponencial acelerada. [Fuente](https://doi.org/10.5281/zenodo.16949869)
- **Raymond Cattell (1943, y su libro de 1987):** según su teoría de la inversión, la inteligencia fluida, que es razonamiento, se invierte para formar la cristalizada, que es conocimiento. Cattell dejó abierta la pregunta de si los efectos se suman o se multiplican, y la evidencia empírica sigue dividida.

Hay dos parientes cercanos en la literatura. Uno son las funciones de producción de ideas en economía, como las de Romer, Jones o Bloom y colaboradores, que modelan la generación de conocimiento a partir de insumos acumulados. El otro son los modelos de confiabilidad en serie, donde la probabilidad total de un sistema es el producto de la confiabilidad de cada eslabón. La diferencia está en el alcance: ninguno integra consistencia (K), solidez adversarial (S) y aplicabilidad anclada en propósito humano (A) en un mismo marco pensado para el problema de la verificación en la era de la IA.

## 8. Conclusión de los antecedentes
En la búsqueda que hicimos no apareció ningún antecedente que formule exactamente C = M × R, con memoria y razonamiento como factores y la aceleración no lineal del conocimiento como consecuencia directa del producto. Las ideas vecinas existen: la estructura multiplicativa en R/K/G y en I = K × P, la aceleración en el modelo de crecimiento multiplicativo y la pregunta de fondo en Cattell. Pero ninguna junta las tres cosas así. La extensión con K, que modela la consistencia como un factor entre 0 y 1 anclado en la no contradicción, tampoco apareció formulada en esos términos. Ojo que fue una búsqueda web rápida, no una revisión exhaustiva de la literatura.

## 9. El factor S: solidez criptográfica

S mide qué tan sólido es un sistema criptográfico frente a una capacidad de ataque que crece como M × R. Va de 0 a 1 y se arma con seis componentes, cada uno con su propio puntaje entre 0 y 1 y con un peso.

**Los seis componentes y sus pesos**

| # | Componente | Qué mide | Peso | Peso propuesto |
|---|---|---|---|---|
| s₁ | Fundamentación matemática | Si la seguridad se reduce a un problema matemático difícil o si solo se apoya en que nadie encontró un ataque | Alto | 0,22 |
| s₂ | Madurez del análisis | Los años y el volumen de criptoanálisis público sin fallas | Medio-alto | 0,18 |
| s₃ | Diversidad de atacantes | Cuántos equipos y paradigmas distintos intentaron romperlo: criptografía clásica, cuántica e IA | Medio | 0,13 |
| s₄ | Transparencia | Si el algoritmo es público y auditado o propietario | Medio | 0,13 |
| s₅ | Dependencia de secretos | Si la seguridad descansa en claves largas y bien gestionadas o en la oscuridad del diseño | Bajo-medio | 0,12 |
| s₆ | Resistencia a paradigmas nuevos | Si se evaluó explícitamente contra cómputo cuántico y contra modelos de IA | Alto | 0,22 |

Los pesos numéricos son una propuesta inicial que traduce las categorías alto, medio y bajo, y suman 1. Se pueden recalibrar. Esos pesos son una calibración inicial basada en criterio estructural, no una estimación empírica, y deben ajustarse cuando existan mediciones reales en cada dominio.

**¿Por qué s₁ y s₆ pesan más?** La fundamentación matemática es lo que separa algo demostrado de algo que todavía no se rompió. Eso es justo lo que señaló Altman: *"we didn't prove these work, we just haven't figured out how to crack them"*. La resistencia a paradigmas nuevos pesa alto por el contexto actual, en el que los modelos de IA ya encontraron debilidades reales en la criptografía que protege internet.

**S frente a las métricas criptográficas estándar.** El factor S es un constructo propio. Las métricas estándar de la criptografía son más formales y más comparables: el nivel de seguridad en bits, la reducción a un problema difícil (en el modelo de oráculo aleatorio, en el modelo estándar o en su versión cuántica), las categorías post-cuánticas del NIST, la madurez del criptoanálisis público, la transparencia y la auditoría, la agilidad criptográfica y la resistencia a ataques de implementación y a canales laterales. Pero no cubren s₃, la diversidad de atacantes, ni s₆, la resistencia a paradigmas nuevos, incluida la IA. El producto ponderado de S, además, es más sensible a un eslabón débil que el "nivel en bits". A cambio, S pierde precisión y comparabilidad: sus pesos son una propuesta y no están calibrados contra rupturas históricas ni contra las categorías del NIST. S complementa las métricas estándar, no las reemplaza. Calibrar los pesos queda como trabajo futuro.

**Cómo se calcula S: dos opciones**

1. **Promedio ponderado:** S = w₁·s₁ + w₂·s₂ + … + w₆·s₆. Es simple e intuitivo, pero un componente en cero no hunde el total. Un sistema con la base matemática rota podría seguir sacando, por ejemplo, 0,7.

2. **Producto ponderado (media geométrica):** S = s₁^w₁ × s₂^w₂ × … × s₆^w₆. Acá, si cualquier componente cae a cero, S se vuelve cero.

**Proponemos el producto ponderado**, por la misma razón por la que C = M × R es un producto y no una suma: un eslabón roto no se compensa con los demás. Si aparece una prueba de que una computadora cuántica resuelve el problema matemático de base, como pasa con RSA y el algoritmo de Shor, s₁ cae a cero y S colapsa, por más años de análisis, transparencia o claves largas que tenga el sistema.

**Cómo se conecta con el resto de la fórmula**

- C = M × R mide la capacidad de generar conocimiento, que incluye conocimiento para atacar.
- K filtra cuánto de eso es consistente.
- S mide cuánto resiste un sistema frente a esa capacidad.

Cuando M × R crece de forma no lineal, s₂ (la madurez) pierde valor más rápido, porque cinco años sin fallas frente a atacantes humanos no equivalen a cinco años frente a modelos que razonan en tiempo de máquina. Y s₆ pasa a ser decisivo. Esa es la forma formal de decir que la vida media de los sistemas seguros se acorta.

## 10. El supuesto de accesibilidad humana

**El supuesto.** La fórmula da por sentado algo que hasta ahora no estaba escrito: el conocimiento que produce tiene que estar al alcance de un ser humano. Alguien tiene que poder leerlo, validarlo y verificarlo. Mientras eso se cumple, la fórmula funciona como la venimos planteando.

**Qué pasa cuando no se cumple.** Imaginemos un escenario en el que M contiene salidas que ningún humano puede leer, validar ni verificar. Por ejemplo, pruebas matemáticas de millones de pasos, representaciones internas de un modelo o resultados que solo otra máquina puede chequear.

- **R se apaga.** El razonamiento humano no puede operar sobre una memoria a la que no accede. Sin poder leer ni combinar esas salidas, el R efectivo tiende a cero.
- **K deja de ser medible.** Si nadie puede revisar la coherencia interna de M, no se pueden detectar los pares P y no-P, ni resolver cuál manda, ni medir la cobertura. El factor de consistencia queda indefinido, y en la práctica no se puede tratar como cercano a 1.
- **El producto colapsa.** Como C = M × R × K × S es un producto, alcanza con que R caiga a cero para que C caiga a cero, aunque M sea enorme. Una biblioteca infinita escrita en un idioma que nadie puede leer no es conocimiento para nosotros.

**Por qué no hace falta un índice nuevo.** Se podría pensar en agregar un factor de accesibilidad del lado de C, algo como C × A. No hace falta. La inaccesibilidad humana ya aparece en la caída de R y en que K no se pueda medir. Agregar un índice aparte contaría dos veces el mismo efecto.

**Conclusión.** La accesibilidad humana es un supuesto del modelo, no una variable nueva. La fórmula mide el conocimiento como algo que un humano puede razonar y verificar. Cuando ese supuesto deja de cumplirse, no hay que corregir la ecuación: la propia estructura del producto hace que C se desplome.

Esto conecta con la sección de criptografía. Las máquinas trabajan en tiempo de máquina y las personas en tiempo de personas. Si la producción de M se acelera más rápido de lo que los humanos pueden verificarla, el C real que nos queda crece mucho menos que M.

## 11. El límite de volumen

**El planteo.** Incluso con acceso total a M, el conocimiento producido puede ser tanto que a un ser humano le resulte imposible ponderarlo. El problema no es que no pueda leerlo, sino que su capacidad de juicio no crece al mismo ritmo que M. Una persona, o incluso una comunidad entera, tiene un límite en lo que puede evaluar, comparar y jerarquizar en un tiempo dado.

**La diferencia con la sección diez**

| | Sección 10: accesibilidad | Sección 11: volumen |
|---|---|---|
| ¿Hay acceso a M? | No | Sí |
| ¿Por qué falla R? | No tiene sobre qué operar, porque M es ilegible o no se puede verificar | Tiene acceso, pero la cantidad excede lo que puede evaluar |
| Imagen | Una biblioteca escrita en un idioma que nadie entiende | Una biblioteca en tu idioma, pero con más libros de los que podrías leer en mil vidas |
| Efecto sobre R | R efectivo tiende a cero | R efectivo choca contra un techo |

**Cómo funciona el techo.** Sea J la capacidad de juicio humano, es decir, cuánto se puede evaluar y jerarquizar en un período. Mientras M sea chico en relación con J, R opera con normalidad. Cuando M supera a J, el razonamiento ya no alcanza para todo: cada unidad nueva de memoria recibe menos atención y menos juicio. Una forma simple de escribirlo es:

**R efectivo = min(R, J / M)**

Así, M × R efectivo nunca supera a J. Por más que M crezca, el conocimiento que un humano puede ponderar de verdad queda acotado por su capacidad de juicio. La aceleración no lineal de la sección uno se aplana contra ese techo.

**Consecuencia para K.** Si no se puede ponderar todo M, tampoco se puede revisar su consistencia completa. La cobertura de K, que es la parte de M que pasó el filtro, cae a medida que M crece más rápido que J.

**Conclusión.** El límite de volumen tampoco necesita un índice nuevo del lado de C. No es una variable más, sino un techo sobre R. La sección diez describe un R que se apaga porque no hay acceso, y esta un R que se satura porque hay demasiado. En los dos casos la fórmula C = M × R × K × S ya captura el efecto, porque si R no acompaña a M, el producto deja de crecer.

## 12. Cierre: la confianza en el conocimiento que los humanos no pueden verificar

**El problema.** Las secciones diez y once muestran dos formas en que M puede dejar atrás al ser humano: porque no tiene acceso o porque el volumen lo desborda. Lo que viene en la práctica es un escenario incómodo. Habrá pruebas, resultados y afirmaciones hechas por inteligencia artificial cuyo contenido ningún humano puede seguir, y aun así vamos a tener que suponer que están bien. La pregunta deja de ser si es verdad y pasa a ser con qué fundamento lo aceptamos.

No es del todo nuevo. En 1976, el teorema de los cuatro colores se demostró con ayuda de una computadora, con miles de casos que nadie revisó a mano, y la comunidad matemática tardó años en aceptarlo. La diferencia es que ahora va a pasar a escala y todo el tiempo.

**La resolución, en tres capas**

**1. Reproducibilidad.** Un resultado no se acepta porque lo dijo un sistema, sino porque otro sistema independiente, con una arquitectura distinta, llega a lo mismo. Si dos modelos entrenados de forma diferente coinciden, la probabilidad de que los dos se equivoquen igual baja mucho. Es la vieja regla de la ciencia, que un experimento vale cuando otro laboratorio lo replica, aplicada a las máquinas.

**2. Verificación parcial.** El humano no revisa todo, porque no puede, sino donde un error se notaría más: los casos borde, los extremos y las situaciones límite. Si el resultado aguanta ahí, gana credibilidad en el resto. Es como el control de calidad de una fábrica: no se abre cada caja, se testean las muestras más exigentes.

**3. Migración de la confianza.** Es el cambio de fondo. Pasamos de "entendí la prueba" a "entendí el proceso que la generó". Ya no se verifica la conclusión, sino que el verificador sea confiable.

**La analogía del compilador.** Nadie lee el binario de un programa, esos millones de unos y ceros que ejecuta la computadora. El programador lee el código fuente y confía en el compilador que lo traduce. Esa confianza no es ciega: el compilador fue probado, auditado y usado millones de veces, y en algunos casos hasta está verificado formalmente. Los asistentes de prueba como Lean o Coq hacen lo mismo con la matemática: la prueba puede ser enorme, pero solo hay que confiar en un núcleo verificador pequeño que sí se puede revisar.

Con la IA va a pasar lo mismo. El humano no va a leer la prueba, que sería el binario. Va a entender y auditar el método que la produce y el verificador que la chequea, que serían el código fuente y el compilador.

**Conexión con la fórmula**

- En la sección diez, R se apaga porque no hay acceso a M.
- En la sección once, R choca contra el techo del juicio humano.
- La migración de la confianza es la única forma de que R siga operando cuando M excede la escala humana. R ya no razona sobre cada contenido de M, sino sobre los procesos que lo generan y lo verifican, y eso sí entra en la escala humana.

Lo mismo vale para K: la consistencia se garantiza con verificadores confiables, no con una revisión humana línea por línea. Y para S: la solidez de un sistema pasa a depender en buena medida de la solidez de quien la evaluó.

**Conclusión final.** Sin esta migración de la confianza, C = M × R × K × S pierde anclaje real: M puede crecer sin límite, pero el conocimiento humano no la acompaña. Con ella, la aceleración no lineal de la sección uno puede seguir, siempre que el eslabón de confianza esté bien construido. El conocimiento del futuro no se va a apoyar en que entendamos cada resultado, sino en que sepamos en qué procesos confiar y por qué.

**Antecedentes.** El problema de una prueba que ningún humano puede abarcar ya se discutió a fondo con el teorema de los cuatro colores.[^tymoczko] La formalización de la prueba de Kepler, el proyecto Flyspeck, se hizo con los asistentes HOL Light e Isabelle.[^flyspeck] Paul Humphreys llamó "opacidad epistémica" a la situación en la que un proceso de cómputo no puede ser revisado por un humano.[^humphreys] Sobre la analogía del compilador, Ken Thompson mostró que confiar en el compilador es justamente el problema, porque un compilador puede esconder una puerta trasera que no aparece en ningún código fuente.[^thompson] Hay dos respuestas: compilar con un segundo compilador independiente y comparar, que es la misma lógica de la reproducibilidad con otra arquitectura,[^wheeler] o usar un compilador verificado formalmente, como CompCert.[^compcert] En IA, la línea de supervisión escalable, con propuestas como el debate entre modelos y la amplificación iterada, ataca el mismo problema con un juez humano en el circuito.[^debate]

## 13. La aplicabilidad como factor A

**La idea.** Hasta acá, la fórmula mide cuánto conocimiento se produce, qué tan consistente es y qué tan sólido es. Le falta una pregunta: ¿ese conocimiento sirve para algo en el mundo? La aplicabilidad no es un ingrediente más del conocimiento, sino el puente entre lo que se sabe y lo que se puede hacer. Por eso entra como un factor que multiplica todo el producto:

**C = A × (M × R × K × S),   0 ≤ A ≤ 1**

**Cómo funciona**

- **Con A = 1** la ecuación queda igual. Todo el conocimiento aterriza y C = M × R × K × S.
- **Con A bajo** el resultado entero se achica en la misma proporción, aunque M, R, K y S sean perfectos. La aplicabilidad no corrige un factor en particular: modula todo el producto.
- **Por qué un factor, y qué queda de la lectura con exponente.** Como factor, A se puede medir con el protocolo de la sección 19 y no depende de la escala en que se midan M y R. Hubo una lectura alternativa con exponente, C = (M × R × K × S)^A. En logaritmos, log C = A × log(M × R × K × S), así que A decide cuántos órdenes de magnitud del conocimiento producido llegan efectivamente al mundo. Esa lectura queda como descripción conceptual.

**El ejemplo de la prueba impecable.** Imaginemos una demostración matemática perfecta: está completa en memoria (M), no tiene ninguna contradicción (K = 1) y es inatacable (S alto). Pero no se conecta con ningún problema real, ni de la física, ni de la ingeniería, ni de otra rama de la matemática. M, K y S están intactos, pero A es cercano a cero. El producto puede ser enorme y aun así el resultado final queda aplastado. Es conocimiento que existe, pero que todavía no aterrizó.

Hay un matiz interesante: A no es fijo en el tiempo. La teoría de números parecía la rama más inútil de la matemática hasta que en los años setenta se volvió la base de la criptografía de clave pública, la misma que hoy discutimos con Altman. Su A pasó de casi cero a casi uno sin que cambiara una línea de la prueba. La aplicabilidad depende de lo que el mundo puede hacer con el conocimiento, no solo del conocimiento.

**Nota técnica para pulir la fórmula.** La fórmula del paper es C = A × (M × R × K × S), con A como factor. Antes de adoptarla hubo una propuesta de tratar la aplicabilidad como exponente. Esa lectura tenía una intuición correcta: A no es un factor más del mismo tipo que M, R, K o S. No suma ni multiplica de la misma manera. Decide cuánta de la escala del conocimiento producido llega efectivamente al mundo. La lectura en logaritmos está explicada más arriba, en "Por qué un factor, y qué queda de la lectura con exponente". El problema era que la forma con exponente solo se comporta como queremos bajo condiciones estrictas de escala que el paper no había fijado.

**Dónde funciona y dónde se invierte.** El efecto de un exponente A entre 0 y 1 depende del valor de la base B = M × R × K × S.

- Si **B > 1**, un A menor que 1 comprime.
- Si **0 < B < 1**, el mismo A menor que 1 expande: elevar 0,5 a la 0,1 da cerca de 0,93.
- Si **A = 0**, cualquier base positiva elevada a cero da 1, no 0. La prueba impecable sin aplicación queda en un piso de una unidad, no en cero.

**Tres formas de resolverlo, en orden de preferencia.**

1. **Usar A como factor.** C = A × (M × R × K × S). Es fácil de interpretar, no se comporta de manera contraintuitiva bajo los protocolos de medición y lo puede usar el protocolo de la sección 19. Es la fórmula que adopta el paper.
2. **Híbrida.** A × B como fórmula para calcular y la forma B^A solo como descripción conceptual.
3. **Fijar la escala primero.** Definir B en unidades donde el conocimiento pleno de un dominio sea un número grande. En esa escala la forma con exponente funciona, y A = 0 se reinterpreta como "existe pero no se propaga". Queda como alternativa para la lectura conceptual, no como forma de la fórmula.

**Recomendación.** La fórmula es C = A × (M × R × K × S), tanto para el marco conceptual como para cualquier medición concreta (secciones 17 y 19). La lectura en logaritmos y la forma B^A quedan solo como descripción conceptual, útil para la tesis de la sección 21. La escala de M y R se tiene que fijar antes de correr el experimento, para evitar el ajuste posterior a los datos que la sección 20 condena.

**Conclusión.** A no compite con las otras variables, sino que modula el resultado entero. Mide cuánto del conocimiento producido se convierte en capacidad de hacer. Un conocimiento enorme, consistente y sólido, pero sin aplicabilidad, queda comprimido. Y como A puede cambiar con el tiempo, el mismo conocimiento puede pasar de no aterrizar a cambiar el mundo.

## 14. Evaluación de riesgos de C = A × (M × R × K × S)

**Advertencia sobre los números.** Los rangos de esta sección son estimaciones tentativas propias, pensadas para darle orden de magnitud a la discusión. No son mediciones ni salen de una fuente. Solo los anclajes que se citan (Altman, el comunicado de OpenAI y Anthropic, los umbrales del índice Herfindahl) son datos reales. Cada rango se podría refinar con datos.

### Resumen

| # | Riesgo | Variable que golpea | Métrica tentativa | Rango orientativo |
|---|---|---|---|---|
| 1 | Colapso criptográfico | S | P(S < 0,5) en 5 a 10 años | 20% a 50% |
| 2 | Falsa confianza | K y la confianza de la sección 12 | Certeza declarada menos certeza real verificable | 10 a 40 puntos porcentuales |
| 3 | Concentración | M y R | Índice Herfindahl (HHI) de proveedores de modelos y datos | 2.500 a 4.000 |
| 4 | Profecía autocumplida | El techo de R (sección 11) | Ratio de producción sobre verificación | Mayor que 10, en aumento |

### 1. Colapso criptográfico
- **Mecanismo.** S no se erosiona de a poco: puede caer de golpe. Como se calcula como producto ponderado (sección 9), basta que s₁ (la base matemática) o s₆ (la resistencia a paradigmas nuevos) se acerque a cero para que S colapse. El anclaje es real: OpenAI y Anthropic informaron que modelos todavía no publicados encontraron debilidades en parte de la criptografía de internet, y Altman dijo que espera que los modelos buenos en matemática encuentren "serious flaws in current cryptographic systems". Aun así, aclaró que no conoce una crisis inmediata.
- **Métrica tentativa.** La probabilidad de que un avance en IA o en cómputo cuántico baje el S de los sistemas en uso por debajo de 0,5 dentro de 5 a 10 años.
- **Rango orientativo.** Entre 20% y 50% para los sistemas clásicos no migrados, como RSA o curvas elípticas. Es mucho más bajo para los que ya migraron a criptografía poscuántica.
- **Mitigación.** Migrar ya a criptografía poscuántica, como pidieron las empresas y la NSA. Diseñar con agilidad criptográfica, para poder cambiar algoritmos sin rehacer los sistemas. Y probar los algoritmos nuevos contra modelos de IA antes de desplegarlos, para que s₆ quede medido explícitamente.

### 2. Falsa confianza
- **Mecanismo.** Un sistema declara "verificado" algo que nadie pudo chequear. La migración de la confianza (sección 12) funciona solo si el verificador es confiable. Si no lo es, K parece alto pero es ficticio, y C se infla sin respaldo.
- **Métrica tentativa.** La brecha entre la certeza que declara el sistema y la certeza real que un humano puede medir sobre una muestra, expresada como diferencia porcentual. Por ejemplo, si el sistema dice 99% y en la verificación parcial (casos borde) acierta 80%, la brecha es de 19 puntos.
- **Rango orientativo.** Entre 10 y 40 puntos porcentuales en tareas fuera de la distribución habitual, y bastante menos en tareas rutinarias.
- **Mitigación.** Calibrar los sistemas para que la certeza declarada coincida con la medida. Usar la reproducibilidad con arquitecturas distintas (sección 12). Auditar muestras sobre casos borde y publicar la brecha medida como una métrica más.

### 3. Concentración
- **Mecanismo.** Quien controla M (los datos) y R (los modelos) define qué cuenta como conocimiento. Si pocos actores concentran las dos cosas, también concentran K (qué es consistente) y la confianza de la sección 12 (qué verificador vale).
- **Métrica tentativa.** El índice Herfindahl-Hirschman (HHI): la suma de los cuadrados de las cuotas de mercado de los proveedores de modelos y datos, que va de 0 a 10.000. Como referencia real, las guías de fusiones de EE.UU. de 2023 consideran altamente concentrado un mercado con HHI mayor a 1.800.
- **Rango orientativo.** Entre 2.500 y 4.000 para los modelos de frontera a escala global. Es una suposición nuestra, no una medición: equivale a un mercado dominado por tres o cuatro empresas.
- **Mitigación.** Modelos abiertos y verificadores independientes. Diversidad obligatoria de proveedores en las verificaciones críticas. Y datos públicos de alta calidad que no dependan de un solo actor.

### 4. Profecía autocumplida
- **Mecanismo.** Si todos usan la fórmula para apostar a una aceleración infinita, invierten en M y R (cómputo y datos) y no en verificación. Así chocan con el techo de la sección 11 y con el problema de acceso de la sección 10: M crece, R efectivo se satura y C real no acompaña. La apuesta por la aceleración termina rompiendo la aceleración.
- **Métrica tentativa.** El ratio entre la tasa de producción de conocimiento y la tasa de verificación humana o confiable, es decir, cuántas unidades se producen por cada unidad verificada.
- **Rango orientativo.** Un ratio cercano a 1 es sano. Por encima de 10, la mayor parte de lo producido queda sin verificar. Nuestra estimación tentativa es que hoy ya está por encima de 10 en varias áreas y que sube.
- **Mitigación.** Invertir en verificación al mismo ritmo que en producción: verificadores formales, auditores independientes y formación humana. Poner topes de despliegue cuando el ratio supere un umbral. Y medir el C efectivo, no el M bruto.

### Conclusión de los riesgos
Los cuatro riesgos atacan la misma debilidad: la fórmula funciona solo si sus factores se miden de verdad. El colapso criptográfico rompe S, la falsa confianza infla K, la concentración captura M y R, y la profecía autocumplida satura R. Como la ecuación es un producto, cualquiera de ellos alcanza para que el conocimiento real se desplome, aunque las demás variables parezcan intactas.

## 15. Diversificación algorítmica y escala logarítmica del conocimiento

### 1. Diversificación algorítmica: R no es un solo mecanismo
Hasta acá tratamos a R como si fuera una sola capacidad. En la práctica, R es un conjunto de algoritmos con lógicas distintas que atacan el mismo problema: búsqueda exhaustiva, inferencia estadística, deducción formal, aprendizaje por refuerzo, modelos de lenguaje, simulación. Cada uno falla en lugares diferentes.

Esa diversidad es una fuente de robustez. Si un enfoque se traba o se equivoca, otro con una lógica distinta puede llegar por otro camino o detectar el error. Es lo mismo que pasa con el componente s₃ del factor S (sección 9), la diversidad de atacantes: un sistema criptográfico es más confiable cuanto más paradigmas distintos intentaron romperlo, y un razonamiento es más confiable cuanto más algoritmos distintos llegan al mismo resultado. También conecta con la reproducibilidad de la sección 12: dos arquitecturas diferentes que coinciden valen más que una sola repetida dos veces.

### 2. Escala logarítmica: cada mejora multiplica, no suma
Una mejora de algoritmo no le agrega una cantidad fija a R, sino que lo multiplica. Un algoritmo diez veces más eficiente no suma diez unidades de capacidad: multiplica por diez lo que se puede hacer con los mismos recursos.

Por eso la escala natural para mirar el progreso de R es la logarítmica. En esa escala, cada mejora multiplicativa se ve como un escalón de la misma altura. Lo que cambia es el tiempo entre escalones: cada salto da herramientas para el siguiente, así que los escalones llegan cada vez más seguido. Se perciben como escalones que se achican en el tiempo. Es la idea de la sección 2: cada capa nueva de tecnología comprime el tiempo hasta el próximo salto.

**Una precisión de lenguaje.** Lo que es logarítmico es la escala con la que conviene medir el progreso, no el crecimiento en sí. Un crecimiento que en escala logarítmica avanza a escalones regulares, y cada vez más seguidos, en escala normal es una aceleración no lineal, incluso más rápida que la exponencial. Las dos formas de decirlo describen el mismo fenómeno.

### 3. Conexión con la fórmula
- **La diversificación algorítmica empuja el techo de R.** Más lógicas distintas permiten resolver más tipos de problemas y verificar mejor los resultados. Eso sube el límite de lo que R puede hacer y suaviza el techo de juicio de la sección 11, porque parte del juicio se puede delegar en algoritmos que se controlan entre sí.
- **La escala logarítmica decide cada cuánto se toca ese techo.** Si las mejoras llegan cada vez más seguido, R alcanza su techo antes y con más frecuencia, y la presión sobre la verificación humana (riesgo 4 de la sección 14) crece al mismo ritmo.
- **Ninguna de las dos es una variable nueva.** Las dos describen cómo se construye y cómo evoluciona R. Refuerzan el efecto multiplicativo de C = A × (M × R × K × S): una mejora en R se multiplica por todo lo demás, y si llegan seguido, la aceleración del conjunto se compone.

**Conclusión.** R es una cartera de algoritmos, no una pieza única. Su diversidad le da robustez y su progreso se mide en múltiplos. Eso explica por qué el conocimiento se acelera y también por qué, sin verificación que acompañe, esa aceleración choca antes contra los límites humanos de las secciones 10 y 11.

**Antecedentes.** Las leyes de escala de los modelos de lenguaje ya describen el progreso en escala logarítmica: la pérdida cae como una ley de potencias de los parámetros, los datos y el cómputo.[^kaplan] El trabajo de Chinchilla la escribe como una suma de términos, uno por los parámetros y otro por los datos, y no como un producto puro.[^chinchilla] Esa diferencia es una tensión que la forma C = M × R tiene que resolver. Sobre los rendimientos decrecientes en la producción de ideas, ver Bloom y otros.[^bloom]

## 16. La competencia entre inteligencias artificiales como motor de la escala logarítmica

La sección quince mostró que el progreso de R se mide en múltiplos y que los escalones llegan cada vez más seguido. Falta explicar qué empuja ese ritmo. Hay dos formas de mirar el ecosistema de inteligencias artificiales, y las dos son ciertas a la vez.

### 1. Primera lectura: la IA como un todo
Las distintas IA se entrenan en buena medida con los mismos datos, como internet, libros, código y papers, y comparten los mismos paradigmas de base: redes neuronales, arquitecturas parecidas y técnicas de entrenamiento que se copian y se publican. Vista así, M y R son en el fondo uno solo con muchas bocas. Cada modelo es una ventana distinta a la misma memoria colectiva y a un razonamiento de familia común.

**Consecuencia.** Esta lectura relativiza la diversificación algorítmica de la sección quince. Si todas las IA comparten base, sus errores también pueden ser compartidos. Dos modelos que coinciden no siempre son dos verificaciones independientes: pueden ser el mismo sesgo repetido. Esto pega directo en la reproducibilidad de la sección 12 y en el riesgo de concentración de la sección 14.

### 2. Segunda lectura: las IA como competidoras
Al mismo tiempo, las IA compiten. Cada laboratorio quiere superar al anterior, y lo que una descubre se convierte en el piso de la siguiente: un resultado nuevo, una técnica más eficiente o un récord en una prueba obliga a las demás a ir más lejos. Nadie puede quedarse quieto, porque el estándar sube con cada lanzamiento.

**Este empuje es el motor de la escala logarítmica.** Cada mejora de un competidor multiplica la capacidad disponible y fija un nuevo punto de partida para todos. Como los competidores se empujan entre sí, el tiempo entre escalones se acorta: es la compresión del tiempo de la sección quince, explicada por su causa.

### 3. Cómo conviven las dos lecturas
- **Como un todo, el ecosistema define el nivel.** La base común de datos y paradigmas fija cuánto M y cuánto R hay disponibles en total.
- **Como competencia, el ecosistema define la velocidad.** La rivalidad decide cada cuánto sube ese nivel.
- **La tensión entre las dos es útil.** Cuanto más comparten las IA, más rápido se difunde cada avance. Cuanto más compiten, más rápido se produce el siguiente. Pero una base demasiado común reduce la diversidad real, y una competencia demasiado acelerada empuja el ratio entre producción y verificación (riesgo 4 de la sección 14).

### Conclusión
La competencia entre inteligencias artificiales no agrega una variable nueva a C = A × (M × R × K × S). No es otro factor, sino lo que le da ritmo a R: determina cada cuánto se sube un escalón en la escala logarítmica. La base compartida dice cuánto R hay y la competencia dice qué tan rápido crece. Juntas explican por qué el conocimiento se acelera y por qué, sin una verificación que acompañe ese ritmo, la aceleración vuelve a chocar contra los límites humanos de las secciones 10 y 11.

## 17. El estatus autorreferencial de la fórmula

### El planteo
C = A × (M × R × K × S) es conocimiento sobre el conocimiento. Si la fórmula describe cómo se produce cualquier conocimiento, también tiene que describir cómo se produjo ella misma. Debería poder aplicarse a sí misma.

### La fórmula aplicada a la fórmula

| Factor | Qué significa aplicado a este paper | Evaluación honesta hoy |
|---|---|---|
| **M**: memoria | Los marcos previos sobre el conocimiento: Aristóteles y la no contradicción, la teoría de la información, Cattell, el marco R/K/G, los preprints multiplicativos (sección 7) y lo dicho por Altman | Razonable. Se apoya en antecedentes reales, aunque la búsqueda fue rápida y no exhaustiva |
| **R**: razonamiento | El trabajo de combinar esas piezas en una estructura nueva: el producto, los factores K y S, los supuestos y los límites | Alto. Es lo más original del paper |
| **K**: consistencia | Si es coherente con lo que ya se sabe en epistemología y en teoría de la información | Bueno. La tensión del exponente A (nota técnica de la sección 13) se resolvió adoptando A como factor |
| **S**: solidez | Si aguanta el ataque crítico: revisión de pares, contraejemplos, intentos de refutación | Bajo por ahora. Nadie externo la atacó todavía, y por la sección 9, sin diversidad de atacantes, S no puede ser alto |
| **A**: aplicabilidad | Si aterriza en algo usable: medir riesgos, orientar inversión en verificación, evaluar sistemas criptográficos | Prometedor pero no probado. La sección 14 propone métricas que todavía hay que medir |

Aplicada a sí misma, la fórmula da un diagnóstico concreto: M y R están bien, K es aceptable, S es el eslabón débil y A está pendiente. Como la ecuación es un producto, ese S bajo limita todo el resultado. El próximo paso para que el paper valga más no es agregar secciones, sino someterlo a crítica externa.

### El bucle
Al aplicarse a sí misma, la fórmula deja de ser una herramienta que describe el fenómeno desde afuera y pasa a ser parte del fenómeno. Es un caso más de conocimiento producido por memoria y razonamiento, filtrado por consistencia, puesto a prueba por solidez y modulado por aplicabilidad.

Ese bucle tiene un límite, y el propio paper lo anticipa. Un sistema no puede certificarse a sí mismo por completo: la fórmula puede decir qué le falta, pero no puede darse S ni A sola. Necesita verificadores externos y aplicaciones reales, que es exactamente lo que plantea la sección 12 sobre la migración de la confianza. La autorreferencia no reemplaza la verificación, sino que la exige.

### Conclusión: el sistema se cierra
Esta sección une todo el paper:

- Las secciones 1 a 5 construyen la fórmula.
- Las secciones 6 y 9 la ponen a prueba con la criptografía.
- Las secciones 10 a 12 marcan sus límites humanos y cómo atravesarlos.
- Las secciones 13 a 16 la modulan con la aplicabilidad, los riesgos, la diversidad y el ritmo.
- La sección 17 la aplica sobre sí misma.

La fórmula termina siendo un caso de sí misma. Explica el conocimiento y, al mismo tiempo, se explica a sí misma como conocimiento: incompleta, mejorable y sujeta a las mismas reglas que describe. Esa coherencia es lo que cierra el sistema. Y lo deja abierto en el único punto donde tiene que estarlo: la verificación desde afuera.

### Cómo someter la fórmula a crítica externa
El diagnóstico anterior dejó a S como el eslabón débil. Para subirlo no alcanza con escribir más: hay que atacar la fórmula desde afuera. Proponemos tres vías concretas.

#### Vía 1: búsqueda deliberada de refutaciones
**Qué hacer.** Buscar a propósito casos históricos donde hubo mejoras en memoria o en razonamiento y, sin embargo, la aceleración del conocimiento no ocurrió. Después, ver si la fórmula explica el fracaso con K, S o A, o si queda en evidencia.

**Casos candidatos para contrastar**

- **La pregunta de Needham.** China tuvo imprenta, papel y una enorme burocracia letrada, es decir, mucha M, y aun así la revolución científica moderna ocurrió en Europa. ¿La fórmula lo explica con un A bajo o con instituciones que frenaban la verificación? ¿O falla?
- **El lysenkoísmo en la Unión Soviética.** Había científicos formados y recursos, pero la biología quedó subordinada a una doctrina oficial que contradecía la genética. Es un caso de prueba ideal para K y para la concentración (riesgo 3 de la sección 14): ¿un K impuesto desde el poder hace colapsar C, como predice la fórmula?
- **La paradoja de la productividad.** En 1987 Robert Solow escribió que "se ve la era de la computadora en todas partes menos en las estadísticas de productividad". Había más memoria y más cómputo, pero la mejora visible no llegó enseguida. ¿Es un caso de A bajo y demorado, o contradice el efecto multiplicativo?
- **"Are Ideas Getting Harder to Find?"** El paper de Bloom, Jones, Van Reenen y Webb (2020) encuentra que la productividad de la investigación cae: cada vez hacen falta más investigadores para sostener el mismo ritmo de avance. Es el contraejemplo más fuerte, porque más M y más R no estarían cuadruplicando C.

**Criterio.** Si la fórmula explica estos casos solo después de ajustar los factores a medida, eso no es una confirmación sino una señal de que es infalsable. Las explicaciones tienen que poder anticiparse antes de mirar el resultado.

#### Vía 2: ataque externo simulado
**Qué hacer.** Someter la fórmula a críticos de tradiciones rivales, reales o simulados con rigor, y ver si S se sostiene.

- **El empirismo estricto.** Un empirista diría que M, R, K y A no son observables directamente: son construcciones teóricas sin unidad de medida. Si no se pueden medir, la fórmula es una metáfora con forma de ecuación. **La defensa posible** es proponer medidas operativas para cada factor, como bases de datos para M, rendimiento en pruebas para R o tasa de contradicciones detectadas para K. Si no aparecen, el ataque gana.
- **El reduccionismo.** Un reduccionista diría que memoria y razonamiento no son dos cosas: en una red neuronal, lo que se recuerda y cómo se razona están en los mismos parámetros. Si M y R colapsan en una sola variable, el producto M × R se vuelve un cuadrado y el argumento de la aceleración por multiplicar dos factores independientes pierde fuerza. **La defensa posible** es mostrar casos donde M y R varían por separado, como más datos con el mismo modelo o un mejor modelo con los mismos datos, con efectos distinguibles.
- **Otros frentes para sumar.** La crítica de la sociología de la ciencia (el conocimiento lo define la comunidad, no una ecuación) y la de la teoría de la información (C debería medirse en bits, no en unidades arbitrarias).

**Criterio.** S sube si la fórmula resiste ataques de tradiciones distintas, que es el componente s₃ de la sección 9 aplicado al propio paper.

#### Vía 3: medición empírica

**Qué hacer.** Fijar de antemano qué observación confirmaría o refutaría la fórmula, y en qué dominio.

**Por qué el experimento original no funciona.** La primera versión de esta sección proponía duplicar M sin tocar R y viceversa. En la práctica eso es imposible por dos motivos. El primero es que duplicar M no es agregar más de lo mismo: los documentos nuevos tienen otra distribución de temas, de calidad y de época, así que se cambia la cantidad y también la composición. El segundo es que, en un modelo de IA, M y R no están separados: lo que el modelo aprendió en su entrenamiento es memoria y a la vez le dio forma a su manera de razonar. Además, el criterio que se había propuesto tenía un error de cuentas. Si C = M × R, la marca del producto no es que el efecto conjunto dé "alrededor de 4", sino que el efecto conjunto sea igual al producto de los efectos por separado. Y un efecto aditivo no predice 3: con C = M + R y aportes parejos, duplicar uno solo da 1,5 y duplicar los dos da 2.

**El diseño cuasi-experimental.** En lugar de duplicar, se varían M y R de forma controlada dentro de un dominio acotado y se compara cada combinación contra una línea de base.

1. **El dominio.** Un repositorio cerrado de unos 500 papers sobre un único tema, con una fecha de corte. Sobre ese tema se arma un banco fijo de 100 preguntas abiertas, redactado por especialistas antes de correr nada.
2. **Cómo se varía M.** En vez de agrandar el repositorio, se lo achica: el nivel bajo es una submuestra aleatoria del 50%, estratificada por año y por subtema, y el nivel alto es el repositorio completo. Achicar con estratificación cambia la cantidad sin cambiar tanto la composición, cosa que agregar papers nuevos no garantiza.
3. **Cómo se varía R.** Dos modelos de la misma familia, uno más chico y otro más grande, o el mismo modelo con un presupuesto de razonamiento bajo y otro alto. Lo importante es que el nivel de R se fije sin mirar el repositorio.
4. **Las cuatro celdas.** M bajo con R bajo (la línea de base), M alto con R bajo, M bajo con R alto, y M alto con R alto. Cada celda se corre al menos cinco veces para medir la variabilidad.
5. **Cómo se mide C.** Cantidad de respuestas al banco de preguntas que un panel de especialistas, sin saber de qué celda salen, califica como correctas y fundamentadas en el repositorio. Es una medida "antes y después": cada celda se compara con la línea de base.

**Qué confirmaría y qué refutaría la forma producto.** Se estima una regresión en logaritmos con un término de interacción: log C = a + α·log M + β·log R + γ·(log M × log R).

- **La apoya** que α y β salgan positivos y γ no se distinga de cero. Dicho en simple: que el aumento conjunto sea, dentro de un margen fijado de antemano (por ejemplo ±15%), igual al producto de los aumentos por separado.
- **La refuta** que γ salga claramente distinto de cero, porque hay una interacción que la forma producto no tiene, o que α o β no se distingan de cero, porque uno de los dos factores no aporta.
- **No la refina** un resultado que obligue a agregar parámetros después de mirar los datos. Eso, como advierte la vía 1, sería ajustar la fórmula a medida.

**Lo que no se puede controlar, y hay que decirlo.**

- **La contaminación del entrenamiento.** El modelo probablemente ya vio muchos de esos papers. Parte de su M está adentro del modelo y no se puede apagar. Se mitiga eligiendo papers posteriores a la fecha de corte del entrenamiento, pero no se elimina.
- **El enredo entre M y R.** Un modelo más grande no solo razona mejor: también recuerda más. Variar R mueve un poco M.
- **El panel evaluador.** Los especialistas no son un instrumento neutro. Hay que reportar su acuerdo entre sí (por ejemplo, con un kappa de Cohen) y no aceptar el resultado si es bajo.
- **El techo del banco de preguntas.** Si las celdas altas responden casi todo bien, C se satura y la interacción queda escondida.
- **La generalización.** Un resultado en un tema no vale para el conocimiento en general. Hace falta repetirlo en un segundo dominio, por ejemplo un corpus de código.

**Condición clave.** El dominio, el banco de preguntas, los niveles de M y R, el margen de tolerancia y el criterio de refutación se registran antes de medir. Si no, cualquier resultado puede acomodarse.

### Conclusión de la sección 17
Hasta que estas tres vías se ejecuten, el S de la propia fórmula sigue bajo. El bucle autorreferencial, la fórmula aplicada sobre sí misma, es por ahora una hipótesis y no un cierre: muestra que el sistema es coherente con sus propias reglas, pero la coherencia interna es K, no S. Para que el bucle se cierre de verdad, la fórmula tiene que pasar por lo mismo que exige a cualquier conocimiento: buscar refutaciones, resistir ataques externos y acertar en una medición que podría haberla desmentido. Si lo logra, el paper gana solidez. Si no, el resultado también es conocimiento.

## 18. La IA como caja negra: de la caja negra a la caja gris

### El problema
Con una inteligencia artificial vemos lo que entra y lo que sale. Entra M, la memoria con la que se entrenó y la información que le damos. Sale C, el resultado. El medio, el proceso por el cual R combinó esa memoria y llegó a la conclusión, queda a oscuras: miles de millones de parámetros que nadie puede leer como se lee un razonamiento. Es la caja negra.

Esto no es un detalle técnico. La fórmula C = A × (M × R × K × S) supone que podemos decir algo sobre cada factor. Pero si R es invisible, ¿qué estamos midiendo realmente?

### 1. K y S miden desde afuera, no garantizan el mecanismo
K y S, tal como los definimos, son mediciones externas:

- **K** revisa si las salidas se contradicen entre sí: busca pares P y no-P en lo que el sistema produce.
- **S** revisa si las salidas resisten el ataque: si aguantan refutaciones, contraejemplos y pruebas de estrés.

Ninguno de los dos mira adentro. Un sistema puede dar salidas consistentes y sólidas por las razones equivocadas: por haber memorizado respuestas, por un atajo estadístico que funciona en los casos probados y falla en los que nadie probó, o por un sesgo compartido que no se nota porque nunca aparece la contradicción que lo delataría. Un K alto dice que no encontramos contradicciones, no que no las haya. Un S alto dice que resistió los ataques que hicimos, no que resista todos.

Es lo mismo que señaló Altman sobre la criptografía: "we didn't prove these work, we just haven't figured out how to crack them". Con la caja negra, K y S tienen ese mismo estatus: son ausencia de fallas detectadas, no garantía del mecanismo.

### 2. La propuesta: una cadena de procedencia
Si no podemos abrir la caja, podemos exigirle que deje rastro. Cada salida debería poder auditarse con una cadena de procedencia que responda tres preguntas:

1. **¿De qué pedazos de M salió?** Qué fuentes, documentos, datos o resultados previos se usaron. Es la trazabilidad de la memoria, como una cita bibliográfica pero obligatoria y verificable.
2. **¿Qué pasos de R usó?** Qué inferencias, cálculos, comparaciones o herramientas aplicó, y en qué orden. Es la trazabilidad del razonamiento.
3. **¿Qué conflictos resolvió K?** Qué afirmaciones contradictorias encontró en el camino y por qué eligió una sobre otra. Es la trazabilidad de la consistencia, los pares P y no-P de la sección 4 hechos explícitos.

Con esa cadena, una salida deja de ser un resultado sin historia y pasa a ser un resultado con expediente.

**Una advertencia necesaria.** La cadena de procedencia que da un sistema también puede ser una reconstrucción hecha después del hecho: una explicación prolija que no refleja lo que realmente pasó adentro. Por eso la cadena tampoco se acepta por fe. Hay que chequearla: si cito un pedazo de M, ese pedazo tiene que existir y decir lo que dice. Si declaro un paso de R, rehacerlo tiene que dar lo mismo. Si saco una fuente de la cadena, la conclusión debería cambiar. Una cadena que no se puede contrastar es decoración, no procedencia.

### 3. De la caja negra a la caja gris
La auditoría no abre la caja, pero le cambia el color:

| | Caja negra | Caja gris | Caja blanca |
|---|---|---|---|
| Qué se ve | Entradas y salidas | Entradas, salidas y una cadena de procedencia verificable | Todo el mecanismo interno |
| Cómo se confía | Por resultados acumulados | Por resultados más rastro auditable | Por comprensión completa |
| ¿Es alcanzable hoy? | Es el punto de partida | Sí, con trazabilidad y auditoría | No a escala; la interpretabilidad lo intenta en partes |

La caja gris es la meta realista. No pretende entender cada parámetro, cosa que chocaría contra los límites de las secciones 10 y 11, sino reconstruir el camino lo suficiente como para auditarlo. Es la misma lógica de la sección 12 y la analogía del compilador: no leemos el binario, pero sí exigimos poder rastrear de qué código fuente salió.

En términos de la fórmula, la caja gris sube la calidad de la medición de K y de S. K ya no se mide solo por la ausencia de contradicciones en las salidas, sino también por los conflictos resueltos que quedaron registrados. S ya no depende solo de los ataques que resistió el resultado, sino también de que su cadena aguante la revisión. Y R deja de ser un acto de fe: sigue sin verse por dentro, pero deja huellas que se pueden seguir.

### 4. Conexión con la sección 17: verificar sin abrir el modelo
La sección 17 concluyó que la fórmula necesita crítica externa para que su S deje de ser bajo. La trazabilidad es una forma concreta de hacerlo sin abrir el modelo:

- **Para la búsqueda de refutaciones (vía 1):** con cadenas de procedencia, cuando una salida falla se puede rastrear en qué factor falló. Una M equivocada, un paso de R defectuoso o un conflicto mal resuelto por K. Así, cada error pasa a ser una prueba de la fórmula y no solo un error.
- **Para el ataque externo (vía 2):** responde en parte la crítica empirista. Los factores dejan de ser construcciones invisibles y pasan a tener rastros observables: fuentes citadas, pasos declarados y conflictos registrados.
- **Para la medición empírica (vía 3):** la procedencia permite separar, en cada respuesta, qué vino del repositorio y qué vino del razonamiento del modelo. Eso ayuda a detectar el enredo entre M y R que el diseño cuasi-experimental reconoce como no controlable.

### Conclusión
La caja negra no invalida la fórmula, pero le pone un límite claro: mientras solo veamos entradas y salidas, K y S son mediciones desde afuera, útiles pero no garantías. La cadena de procedencia no abre la caja, pero la vuelve gris: deja suficiente rastro para auditar de dónde salió cada conclusión, qué pasos la produjeron y qué conflictos se resolvieron en el camino. Ese pasaje a la caja gris es, a la vez, la forma de confiar en la IA sin entenderla por completo y la forma de someter la propia fórmula a la verificación externa que la sección 17 dejó pendiente.

**Antecedentes.** La cadena de procedencia tiene estándares ya publicados. El W3C estandarizó en 2013 un modelo para registrar la procedencia de datos (PROV).[^prov] Para los modelos de IA existen las fichas de conjuntos de datos ("Datasheets for Datasets")[^datasheets] y las fichas de modelos ("Model Cards"),[^modelcards] y para el contenido generado, la especificación C2PA de credenciales de contenido.[^c2pa] Zachary Lipton distinguió entre la transparencia de un modelo y la explicación construida después, una distinción que ordena el pasaje de la caja negra a la caja gris.[^lipton] El término "caja gris" en este sentido no apareció en la búsqueda.

## 19. Operacionalización de M, R, K, S y A en un dominio acotado

La crítica externa señaló, con razón, que M, R, K, S y A eran letras con buenas intenciones pero sin una forma de medirlas. Esta sección propone un protocolo para cada una dentro del mismo dominio del experimento de la sección 17: un repositorio cerrado de unos 500 papers sobre un único tema. Al final de cada una se da la versión equivalente para un corpus de código. **Los números de los ejemplos son ilustrativos, no mediciones**: sirven para mostrar cómo se hace la cuenta, no para afirmar valores reales. Lo que sí se propone en serio es el protocolo.

### M: memoria

**Qué se mide.** El volumen útil de conocimiento acumulado y accesible dentro del repositorio cerrado, expresado en unidades contables del dominio y relativo a una línea base fijada antes de medir.

**Protocolo.**

1. **Definir la unidad atómica y el recorte.** Antes de correr el experimento se fija qué cuenta como una unidad de M dentro del repositorio de 500 papers: afirmaciones atómicas extraídas con el mismo criterio usado para K (sujeto, condición y conclusión), depuradas de duplicados exactos.
2. **Estratificar la composición.** Como duplicar el volumen metiendo ruido no equivale a duplicar la memoria útil, el repositorio se divide en estratos equivalentes por subtema, fecha y tipo de evidencia (sección 17, vía 3). Un nivel mayor de M debe respetar esa misma distribución.
3. **Verificar accesibilidad efectiva.** Solo cuentan las unidades recuperables por el sistema en consulta (sección 10). Lo que está guardado pero no se puede recuperar no suma a M.
4. **Fijar la línea base M₀.** Se toma un estado inicial del repositorio (por ejemplo, la mitad estratificada de los papers) como referencia M₀ = 1 para poder comparar sin arrastrar unidades arbitrarias.

**La cuenta.** M bruto = cantidad de afirmaciones atómicas únicas y recuperables del repositorio. Para combinarlo en la fórmula sin mezclar unidades se usa el índice relativo **M = M bruto / M₀**, siempre reportado junto con el tamaño absoluto de M₀ y el criterio de estratificación.

**Ejemplo ilustrativo.** La línea base M₀ tiene 1.000 afirmaciones atómicas únicas (250 papers estratificados). Al ampliar el repositorio al conjunto completo de 500 papers se obtienen 2.000 afirmaciones únicas y recuperables con la misma distribución temática. M bruto = 2.000; índice relativo **M = 2.000 / 1.000 = 2,0**.

**Control de calidad.** Dos anotadores revisan una muestra aleatoria de 100 afirmaciones extraídas para verificar que no haya duplicados semánticos ni afirmaciones mal recortadas. Si la tasa de error o duplicación supera el 10%, se rehace la extracción antes de fijar M.

**En un corpus de código.** La unidad atómica es el contrato de función documentado, tipado e indexado (o, en matemática formal como Lean, cada teorema y definición formalizados en la biblioteca). M bruto es la cantidad de contratos únicos accesibles al sistema, y M = M bruto / M₀ su múltiplo respecto a la versión base del repositorio.

### R: razonamiento

**Qué se mide.** La capacidad del sistema para combinar, inferir y resolver problemas nuevos a partir de M dentro de un presupuesto fijo de cómputo y tiempo.

**Protocolo.**

1. **Construir un banco cerrado de problemas nuevos.** Antes de medir, especialistas del dominio redactan un conjunto fijo de preguntas o problemas de inferencia que exigen combinar al menos dos afirmaciones de M y cuya respuesta no aparece copiada en ningún paper del repositorio.
2. **Fijar el presupuesto de cómputo y la cartera.** Se fija de antemano el tope de cómputo, tiempo o tokens por problema y qué algoritmo o cartera de algoritmos se evalúa (sección 15). Cambiar el presupuesto a mitad de camino invalida la comparación.
3. **Evaluar a ciegas.** El sistema responde cada problema usando solo el repositorio M y dejando traza de los pasos y fuentes (cadena de procedencia, sección 18). Dos evaluadores humanos califican cada respuesta como correcta y fundamentada o incorrecta, sin saber qué modelo la produjo.
4. **Fijar la línea base R₀.** Se mide un modelo o configuración de referencia sobre el mismo banco y con el mismo presupuesto para obtener R₀.

**La cuenta.** R bruto = (problemas del banco resueltos de forma correcta y fundamentada) / (total de problemas del banco), una proporción entre 0 y 1 reportada siempre junto con el presupuesto de cómputo. Para capturar los múltiplos de la escala logarítmica (sección 15) se usa el índice relativo **R = R bruto / R₀**.

**Ejemplo ilustrativo.** El banco tiene 100 problemas de inferencia con un tope de 5 minutos de cómputo por problema. El sistema base resuelve 25 (R₀ = 0,25). Un sistema más capaz, sobre el mismo M y con el mismo presupuesto, resuelve 50 (R bruto = 0,50). Índice relativo **R = 0,50 / 0,25 = 2,0**.

**Control de calidad.** Si el acuerdo entre los dos evaluadores humanos (kappa de Cohen) cae por debajo de 0,6, la medición se descarta. Además, se revisa una muestra de respuestas correctas para descartar contaminación: si el modelo respondió por memoria previa fuera del repositorio y no por inferencia sobre M, el ítem se excluye del banco.

**En un corpus de código.** El banco es un conjunto fijo de tareas nuevas (corregir fallas, escribir pruebas o implementar funciones que combinan varios módulos del repositorio) evaluadas contra una suite oculta de pruebas automáticas con tiempo de cómputo fijo. En matemática formal (Lean), R bruto es la proporción de enunciados de un banco fijo que el probador demuestra y logra que acepte el núcleo verificador con presupuesto fijo.

### K: consistencia

**Qué se mide.** La proporción de afirmaciones del repositorio que no quedan atrapadas en una contradicción sin resolver.

**Protocolo.**

1. **Extraer afirmaciones.** De cada paper se extraen sus afirmaciones principales en forma atómica: un sujeto, una condición y una conclusión, como "el compuesto X reduce Y en ratones adultos". Lo hace un modelo y lo revisan dos anotadores humanos.
2. **Muestrear.** Como revisar todo no escala (sección 11), se toma una muestra aleatoria de afirmaciones. El tamaño de la muestra dividido por el total es la **cobertura**, el tercer componente de K de la sección 4.
3. **Buscar contradicciones.** Para cada afirmación de la muestra se buscan en el repositorio las que hablan del mismo sujeto en la misma condición con una conclusión opuesta. Dos anotadores deciden si es una contradicción real o una diferencia de condiciones.
4. **Resolver.** Para cada contradicción real se intenta decidir cuál manda, por calidad de la evidencia o por replicación posterior. Las que no se pueden resolver quedan como contradicciones abiertas.

**La cuenta.** K = 1 − (afirmaciones de la muestra con una contradicción abierta) / (afirmaciones de la muestra). Es una proporción entre 0 y 1, sin unidades, y **siempre se reporta junto con la cobertura**: un K sin cobertura no dice nada.

**Ejemplo ilustrativo.** El repositorio tiene 2.000 afirmaciones y se revisan 400, una cobertura del 20%. Aparecen 50 afirmaciones con contradicciones, de las cuales 14 se resuelven por evidencia posterior y 36 quedan abiertas. K = 1 − 36/400 = 0,91, con cobertura de 0,20.

**Control de calidad.** Si el acuerdo entre los dos anotadores, medido con un kappa de Cohen, está por debajo de 0,6, la medición no se acepta, porque lo que se estaría midiendo es el desacuerdo de los anotadores y no la consistencia del repositorio.

**En un corpus de código.** Las afirmaciones son los contratos de las funciones: su documentación, sus tipos y sus pruebas. Una contradicción es una prueba que afirma un comportamiento que otra parte del código o su documentación niega. K es la proporción de contratos de la muestra sin conflictos abiertos.

### S: solidez

**Una aclaración previa.** En la sección 9, S nació como solidez de un sistema criptográfico, con seis componentes propios de ese dominio. En las secciones 17 y 18 se usó como resistencia a la crítica y a la refutación. La crítica externa marcó que eran tres cosas con la misma letra. La forma de unificarlas y generalizarlas a cualquier dominio acotado es esta: **S es la proporción de lo producido que sobrevive a intentos de ataque independientes y con presupuesto fijo**. La criptografía de la sección 9 es un caso particular, en el que lo atacado es un cifrado y los seis componentes describen qué tan independientes y exigentes fueron los ataques.

**Protocolo.**

1. **Muestrear.** Se toman al azar afirmaciones de las que pasaron el filtro de K.
2. **Atacar.** Cada afirmación se asigna a dos atacantes independientes: un especialista humano y un modelo de una familia distinta a la que produjo o resumió el material. Cada uno tiene un presupuesto fijo, por ejemplo 30 minutos por afirmación, para encontrar un contraejemplo, una falla de método o una replicación fallida publicada.
3. **Arbitrar.** Un tercero decide si el ataque prosperó.

**La cuenta.** S = (afirmaciones que sobreviven a los dos ataques) / (afirmaciones atacadas). Es una proporción entre 0 y 1. Se reporta junto con el presupuesto de ataque y la diversidad de los atacantes, porque un S alto con atacantes parecidos vale poco: es el problema de la base compartida de la sección 16.

**Ejemplo ilustrativo.** Se atacan 100 afirmaciones. El especialista tumba 12, el modelo tumba 15, y 5 caen frente a los dos. Sobreviven 100 − (12 + 15 − 5) = 78. S = 0,78.

**En un corpus de código.** El ataque es automático y con presupuesto en tiempo de cómputo: pruebas de mutación (se introducen errores a propósito y se mira si las pruebas los detectan) y fuzzing (se le dan entradas aleatorias o extremas para ver si falla). S es la proporción de funciones que sobreviven sin fallas.

### A: aplicabilidad

**Qué se mide.** La proporción de lo producido que, dentro de una ventana de tiempo, aterriza en un uso fuera del propio texto.

**Protocolo.**

1. **Fijar la ventana y qué cuenta como uso.** Antes de medir se define, por ejemplo, una ventana de tres años, y qué cuenta como aterrizar: que la afirmación se use en una patente, en una guía práctica, en un protocolo clínico o en un trabajo aplicado que la pone a prueba fuera del laboratorio original. Una cita académica sola no cuenta.
2. **Rastrear.** Para cada afirmación de la muestra se busca si tuvo algún uso de esos.
3. **Juzgar.** Un panel de tres personas que trabajan en el área, no investigadores del mismo tema, decide por mayoría si cada uso encontrado es un aterrizaje real o una mención decorativa.

**La cuenta.** A = (afirmaciones con al menos un aterrizaje validado por el panel) / (afirmaciones de la muestra). Es una proporción entre 0 y 1, siempre reportada con su ventana de tiempo.

**Ejemplo ilustrativo.** De 400 afirmaciones de la muestra, se encuentran usos posibles para 85, y el panel valida 60 como aterrizajes reales. A = 60/400 = 0,15 en una ventana de tres años.

**Una advertencia sobre cómo se combina.** Como A es una proporción entre 0 y 1, y la nota técnica de la sección 13 mostró que elevar un producto normalizado a un exponente menor que 1 lo agranda en lugar de achicarlo, en la medición práctica conviene usar A como factor y no como exponente: C efectivo = A × M × R × K × S. La forma con exponente queda solo como lectura conceptual en logaritmos (sección 13).

**En un corpus de código.** A es la proporción de funciones que, en la ventana fijada, se ejecutan en producción o son usadas por otros proyectos. Se mide con registros de uso y con el grafo de dependencias.

### Cómo se combinan los cinco factores sin mezclar unidades

Con K, S y A medidos como proporciones entre 0 y 1, y con M y R expresados como índices relativos a una línea base fijada antes del experimento, la fórmula deja de mezclar unidades distintas y se calcula en forma relativa respecto al estado base C₀:

**C efectivo / C₀ = (A / A₀) × (M / M₀) × (R / R₀) × (K / K₀) × (S / S₀)**

Cada cociente es un número sin unidades que mide cuánto multiplicó cada factor respecto a la línea base. En el experimento de la sección 17 (dos niveles de M por dos niveles de R), el resultado C se mide de manera independiente en unidades contables del dominio —problemas nuevos resueltos, consistentes, sólidos y aterrizados— y se contrasta contra el producto de los cinco cocientes. Así la escala queda fijada antes de correr la prueba, sin margen para el ajuste posterior a los datos que condena la sección 20.

**R y C por separado.** En el experimento, R se mide sobre un **banco de diagnóstico independiente**: la capacidad bruta de inferencia, antes de filtrar por consistencia, solidez o aterrizaje. C, en cambio, se mide sobre la **producción final del repositorio**: soluciones o afirmaciones nuevas que además superan K, S y A. Así R y C no miden la misma variable, y ningún filtro se cuenta dos veces.

**Exponentes iguales a 1.** Dar exponente 1 a los cinco factores es la hipótesis nula más simple: una forma multiplicativa sin parámetros libres. Al contrastar la fórmula con datos reales, corresponde compararla de forma explícita contra dos modelos rivales. Uno es el de **cuello de botella**, donde el resultado es el mínimo entre los factores. El otro es el de **rendimientos decrecientes o elasticidades distintas**, de la forma Mᵅ × Rᵝ × …, en línea con las leyes de escala de Kaplan y de Chinchilla.

**Factores acoplados.** En la práctica, los factores no son estrictamente independientes: subir M con ruido puede bajar K, y mejorar R puede mover K y S a la vez. Por eso el protocolo exige estratificar M y fijar el presupuesto de R antes de medir, para aislar cada efecto lo más posible.

### Lo que esta sección no resuelve
Los protocolos dependen de juicio humano en algún paso: anotadores para M y K, evaluadores para R, árbitros para S y un panel para A. Eso no es un defecto que haya que esconder. En el caso de A es justamente la tesis de la sección 21.

## 20. La objeción de falsabilidad: un marco heurístico, todavía no un modelo predictivo

Hay que decirlo sin vueltas. Hoy C = A × (M × R × K × S) es un marco heurístico y no un modelo predictivo. Sirve para ordenar preguntas, como qué falla cuando el conocimiento se acelera, dónde está el eslabón débil o qué se rompe primero, y para eso es útil. Pero todavía no permite predecir un valor y equivocarse. Una fórmula que no puede equivocarse no dice nada sobre el mundo.

**Por qué hoy es falsable solo en principio.**

- M, R y C solo quedan definidos en unidades relativas dentro de un dominio acotado, no en una escala universal.
- M, K, S y A, y una Fase 2 factorial 2×2 (R y C con solucionadores algorítmicos deterministas, no LLMs de frontera), ya se midieron en dos dominios de Python, more-itertools y boltons (se detalla al final de esta sección). Las corridas con LLMs de frontera y una grilla 3×3 fuera de muestra siguen abiertas.
- El experimento de la sección 17 está diseñado pero no corrido.
- La versión con exponente tenía una tensión matemática. Se resolvió adoptando la forma con A como factor, C = A × (M × R × K × S) (sección 13), pero esa forma todavía no se puso a prueba con una medición.

**Lo mínimo que la volvería falsable en la práctica.**

1. **Un dominio elegido y cerrado**, con C definido en unidades contables antes de medir, como respuestas correctas y fundamentadas a un banco fijo de preguntas.
2. **Dos niveles de M y dos de R**, variados por separado y con la composición de M controlada por estratificación (sección 17, vía 3).
3. **Una predicción registrada de antemano**: que el aumento conjunto sea igual al producto de los aumentos por separado dentro de un margen fijo, es decir, que el término de interacción γ no se distinga de cero.
4. **K, S y A medidos con los protocolos de la sección 19**, con su cobertura, su presupuesto de ataque, su ventana de tiempo y un acuerdo entre evaluadores aceptable.
5. **Un resultado que la refute, escrito antes de medir**: γ claramente distinto de cero, o α o β indistinguibles de cero.
6. **Una replicación en un segundo dominio**, de otra naturaleza, como un corpus de código.
7. **Un piloto acotado.** Un piloto chico, por ejemplo de 50 ítems en un repositorio cerrado de código o de matemática formal, ya bastaría para ver si los protocolos discriminan y para contrastar el producto contra los modelos rivales: el mínimo, la suma y los exponentes asimétricos.

**Dos objeciones que quedan en pie.** La primera es que el paper no dialoga todavía con la economía de las ideas, que usa funciones de producción de conocimiento multiplicativas desde hace décadas: el modelo de Romer de 1990, el de Jones de 1995 y el trabajo de Bloom, Jones, Van Reenen y Webb de 2020, "Are Ideas Getting Harder to Find?". Ese último muestra que cada vez hace falta más esfuerzo de investigación para sostener el mismo ritmo de avance, lo que discute la idea de una aceleración fácil. La fórmula tiene que explicar por qué su predicción difiere de esa evidencia, o en qué condiciones coinciden. La subsección "La tensión con la economía de las ideas", al final de la sección 2, propone una respuesta y una predicción para testearla, pero las dos siguen pendientes de medición. La segunda es que la conexión criptográfica se apoya en declaraciones de las propias empresas que desarrollan los modelos, y necesita fuentes técnicas independientes.

**Qué puede afirmar el paper hoy.** Puede afirmar una estructura (que los factores se combinan como un producto y que un eslabón débil arrastra al resto), un conjunto de supuestos explícitos y un programa de medición. No puede afirmar todavía que esa estructura describa cómo se produce el conocimiento en ningún dominio real. El paso de una cosa a la otra no lo da la argumentación, sino la medición.

**Una nota: el dominio medible ya existe en pedazos.** Hay un lugar donde M, R, K y S ya se pueden medir de verdad, aunque nadie lo haya pensado con esta fórmula: las matemáticas formales. En un asistente de pruebas como Lean, Coq o Isabelle, cada paso de una demostración lo verifica un núcleo chico y auditado, y la prueba terminada puede volver a chequearla un verificador independiente, escrito por otra gente y con otro código. Ahí las letras dejan de ser metáforas:

- **M** es el corpus de teoremas ya formalizados, como las grandes bibliotecas matemáticas de estos asistentes. Se puede contar en teoremas y en definiciones.
- **R** es el probador: la herramienta o el modelo que busca demostraciones nuevas. Se mide por la proporción de enunciados de un banco fijo que logra demostrar con un presupuesto de cómputo dado.
- **K** es la coherencia del sistema axiomático. Es la pieza más delicada, porque por el segundo teorema de incompletitud de Gödel un sistema suficientemente fuerte no puede demostrar su propia consistencia desde adentro. Así que hasta en el dominio más limpio K se apoya en algo externo: en la confianza acumulada en los axiomas o en una prueba hecha en un sistema más fuerte. Es la misma lección de la sección 21, que aparece ya en la base de la matemática.
- **S** es la solidez de la prueba: que la acepte el núcleo y que la vuelva a aceptar un verificador independiente. En este dominio S se acerca a una cuestión de sí o no, y eso es justamente lo que lo hace medible.

Este es el experimento de la sección 17 en su versión más limpia. Se puede variar el tamaño de la biblioteca y la capacidad del probador, medir cuántos teoremas nuevos se demuestran y se verifican, y testear si el efecto conjunto se comporta como un producto.

Lo que falta es salir de ahí. En matemática formal la verdad es sintáctica: una prueba es correcta si cada paso respeta las reglas, y eso se puede chequear sin mirar el mundo. En el dominio clínico no alcanza con la sintaxis. Un ensayo puede ser impecable en su método y estar equivocado por una muestra sesgada, un efecto que no se replica o una población que no se parece a la real. En el dominio criptográfico pasa algo parecido: la seguridad demostrada vale bajo un modelo de ataque, y los ataques reales casi siempre entran por donde el modelo no miraba, como una implementación, un canal lateral o un supuesto que nadie escribió. En esos dominios K y S dependen del mundo, no solo de las reglas, y A, que la matemática formal puede ignorar, pasa a ser lo central.

Por eso la matemática formal no prueba la fórmula, pero le da algo que hoy no tiene: un laboratorio donde puede equivocarse. Si ni siquiera ahí el efecto conjunto se comporta como un producto, la fórmula tiene un problema serio. Si se comporta así, el desafío pasa a ser construir para la clínica y la criptografía algo parecido a un núcleo verificador, aunque nunca vaya a ser tan limpio.

### Primer piloto empírico: 50 funciones de more-itertools

**El dominio.** Se corrió el piloto acotado del punto 7 sobre la biblioteca de Python more-itertools (https://github.com/more-itertools/more-itertools), versión v11.2.1, fijada en el commit `38a26e64cb4527d8130cc1c64bb182cd3841946e`. De las 125 funciones puras elegibles se tomó una muestra estratificada de 50, con semilla `20261219`: M₀ son 25 funciones y M₁ son las 50, así que M₁ / M₀ = 2,00. El entorno fue Python 3.13.5, pytest 9.2.0, mypy 2.5.0 e hypothesis 6.177.1. Se midieron M, K, S y A. R y C todavía no.

| Factor | M₀ (n = 25) | M₁ (n = 50) | M₁ / M₀ |
|---|---:|---:|---:|
| **M**: funciones indexadas | 25 | 50 | 2,0000 |
| **K**: mypy + doctest + pytest | 25/25 (1,0000) | 50/50 (1,0000) | 1,0000 |
| **S**: mutantes AST eliminados | 64/70 (0,9143) | 136/147 (0,9252) | 1,0119 |
| **S**: fuzzing con Hypothesis | 25/25 (1.250 ejemplos) | 50/50 (2.500 ejemplos) | 1,0000 |
| **S**: media combinada por función | 0,9600 | 0,9500 | 0,9896 |
| **A**: reutilización interna (grafo AST) | 2/25 (0,0800) | 6/50 (0,1200) | 1,5000 |
| **A**: recetas oficiales de itertools | 8/25 (0,3200) | 19/50 (0,3800) | 1,1875 |
| **A**: señal combinada | 10/25 (0,4000) | 21/50 (0,4200) | 1,0500 |

**Tres hallazgos.**

1. **Efecto techo en K (1,0000).** En una biblioteca madura, el tipado estático, los doctests y las pruebas unitarias saturan en 1,00 en los dos cortes. K funciona como un piso, no como un discriminador por sí solo.
2. **S sí discriminó.** El mutation testing sobre el AST eliminó 136 de 147 mutantes (0,9252 ponderado), con un S combinado medio de 0,9600 en M₀ y 0,9500 en M₁. Dejó 11 mutantes sobrevivientes reales en 6 funciones: `chunked_even`, `matmul`, `iter_index`, `unique_in_window`, `is_sorted` y `windowed_complete`. Por ejemplo, en `matmul` la mutación de `len(m2[0])` por `len(m2[1])` sobrevivió porque la suite oficial no prueba ninguna matriz de 1 × k. El fuzzing con Hypothesis, con 2.500 ejemplos en M₁, pasó en las 50 funciones.
3. **A evitó el efecto techo (0,40 frente a 0,42).** La señal combinada junta la reutilización interna en el grafo AST (8% en M₀ y 12% en M₁) y la adopción como receta oficial de itertools de la biblioteca estándar (32% y 38%). A nivel de paquete, more-itertools tuvo 300.025.479 descargas mensuales en PyPI. Con honestidad: la búsqueda de código externo por función en GitHub requiere tokens autenticados y no se hizo, así que no se estimó.

**Fase 2: experimento factorial 2×2 (R y C) con solucionadores algorítmicos.**

**Transparencia.** No se usaron APIs de LLMs de frontera ni LLMs locales. La Fase 2 corrió dos solucionadores deterministas de síntesis de programas, genuinamente distintos: R₀, una búsqueda enumerativa de profundidad 1 con un presupuesto máximo de 150 candidatos, y R₁, una búsqueda composicional guiada por tipos de profundidad 1 a 2 con un presupuesto máximo de 2.500 candidatos. Son solucionadores algorítmicos, no LLMs de frontera.

**R diagnóstico desacoplado.** Sobre 20 tareas de Python puro, sin ninguna función de `more_itertools`, R₀ resolvió 8/20 (0,40) y R₁ resolvió 17/20 (0,85). Entonces R₁ / R₀ = 2,125.

**Matriz 2×2 de C.** Son 24 tareas sobre more-itertools. Un programa solo cuenta si pasa las pruebas ocultas, K, S (50 ejemplos de Hypothesis más mutación del pipeline) y A.

| Celda | C verificado | C / C₀ |
|---|---:|---:|
| M₀ × R₀ (C₀) | 6/24 (25,0%) | 1,000× |
| M₁ × R₀ | 13/24 (54,2%) | 2,167× |
| M₀ × R₁ | 10/24 (41,7%) | 1,667× |
| M₁ × R₁ | 22/24 (91,7%) | 3,667× |

Las pruebas ocultas detectaron 1 o 2 sobreajustes reales por celda, en `C05` y `C14`.

**Contraste con los modelos rivales.** Predicciones de C / C₀ en las 3 celdas que no son la base, y error absoluto medio (MAE) sobre esas 3 celdas.

| Modelo | M₁ × R₀ | M₀ × R₁ | M₁ × R₁ | MAE |
|---|---:|---:|---:|---:|
| **Observado C / C₀** | **2,167** | **1,667** | **3,667** | — |
| Cuello de botella min(M, R) | 1,000 | 1,000 | 2,000 | 1,1667 |
| Cuello de botella min, 5 factores | 0,990 | 1,000 | 0,990 | 1,5069 |
| Aditivo, 5 factores | 2,040 | 2,125 | 3,165 | 0,3625 |
| Aditivo M + R | 2,000 | 2,125 | 3,125 | 0,3889 |
| Multiplicativo M × R, exp. 1 | 2,000 | 2,125 | 4,250 | 0,4028 |
| Multiplicativo, 5 factores, exp. 1 | 2,078 | 2,125 | 4,416 | 0,4321 |
| Mᵅ × Rᵝ (α = 1,1228, β = 0,6844), descriptivo | 2,178 | 1,675 | 3,648 | 0,0127 |

La ley de potencias Mᵅ × Rᵝ es solo descriptiva dentro de la muestra. Para probarla fuera de muestra hace falta al menos una grilla 3×3.

**Tres conclusiones.**

1. **El cuello de botella (min) queda claramente refutado.** Mejorar solo M o solo R aumentó C de verdad, aunque el otro factor quedara fijo.
2. **La sinergia multiplicativa entre M y R es real.** La suma de las ganancias marginales observadas da 2,833×, pero M₁ × R₁ llegó a 3,667×. Eso queda a menos del 1,5% del producto de las ganancias marginales, 2,167 × 1,667 = 3,611.
3. **Los exponentes iguales a 1 sobrestimaron un poco M₁ × R₁:** 4,416× contra 3,667× observados, con un MAE de 0,4321 contra 0,3625 del aditivo. La razón es que el R diagnóstico (2,125×) se transfirió de forma sublineal (β = 0,68) a C (1,667×). Eso apunta directo a los exponentes asimétricos, en una futura grilla 3×3 con LLMs de frontera.

### Réplica en un segundo dominio: 50 funciones de boltons

**El dominio.** Para ver si los resultados de more-itertools se sostienen fuera de esa biblioteca, se repitió el piloto sobre boltons (https://github.com/mahmoud/boltons), fijada en el commit `d31d821d56c8f7756af9c30a864077f2e5855321`. Se tomaron 50 funciones públicas con pruebas unitarias, repartidas en 10 módulos y excluyendo por completo `iterutils`, con semilla `20261219`: M₀ = 25 y M₁ = 50.

**Fase 1: M, K, S y A.**

- **K sin efecto techo (0,8400 en M₀ y 0,8600 en M₁).** Las 50 funciones pasan pytest, pero 7 fallan mypy con errores reales de tipos, y `find_all_links` falla sus 2 doctests por literales heredados de Python 2. El K estricto, que exige al menos un doctest aprobado, da 0,6400 en M₀ y 0,6600 en M₁.
- **S discriminó más.** La tasa de eliminación de mutantes AST fue 0,8356 en M₀ y 0,8235 en M₁ (126/153 eliminados). Sobrevivieron 27 mutantes reales en 17 funciones, y los 2.500 ejemplos de Hypothesis pasaron en las 50 funciones.
- **A.** La reutilización interna en el grafo AST fue 0,4800 en M₀ y 0,3800 en M₁: un proxy puramente interno de A puede variar entre subconjuntos. A nivel de paquete, boltons tuvo 30.546.209 descargas mensuales en PyPI.

**Fase 2: la misma matriz 2×2, con solucionadores algorítmicos.** Se usaron los mismos dos tipos de solucionadores deterministas de síntesis de programas, no LLMs de frontera: R₀, búsqueda enumerativa de profundidad 1, y R₁, búsqueda composicional guiada por tipos de profundidad 1 a 2. En este dominio los presupuestos fueron otros: R₀ con 20 candidatos en el diagnóstico y 40 en C, y R₁ con 250 y 600. En el R diagnóstico desacoplado, 20 tareas de Python puro sin imports de boltons, R₀ resolvió 8/20 y R₁ resolvió 17/20, así que R₁ / R₀ = 2,125.

| Celda | C verificado | C / C₀ | C con K = 1 |
|---|---:|---:|---:|
| M₀ × R₀ (C₀) | 5/24 | 1,000× | 4/24 |
| M₁ × R₀ | 10/24 | 2,000× | 8/24 |
| M₀ × R₁ | 10/24 | 2,000× | 9/24 |
| M₁ × R₁ | 20/24 | 4,000× | 15/24 |

La compuerta K exige además que todas las primitivas de boltons usadas en el programa hayan pasado K en la Fase 1. En M₁ × R₁ filtra 5 de las 20 soluciones funcionalmente correctas, el 25%, porque se apoyan en funciones con errores reales de mypy. Cuatro tareas (`C01`, `C08`, `C13` y `C18`) no se resolvieron en ninguna celda, por comportamientos reales de boltons.

**Comparación entre los dos dominios.**

| Métrica | more-itertools | boltons |
|---|---:|---:|
| K (M₁) | 1,0000 | 0,8600 |
| S: tasa de eliminación de mutantes (M₁) | 0,9252 | 0,8235 |
| C(M₁ × R₁) / C₀ | 3,667× | 4,000× |
| MAE multiplicativo M × R | 0,4028 | 0,1250 |
| MAE aditivo M + R | 0,3889 | 0,3333 |
| MAE min(M, R) | 1,1667 | 1,3333 |
| β descriptivo | 0,6844 | 0,9196 |

**Tres conclusiones de la réplica.**

1. **Sin efecto techo, K actuó como filtro.** Al exigir K, se descartó el 25% de las soluciones de M₁ × R₁ por errores reales de mypy.
2. **min quedó refutado en los dos dominios.** Su MAE fue 1,1667–1,5069 en more-itertools y 1,3333–1,8056 en boltons.
3. **La sinergia multiplicativa apareció en los dos dominios.** En boltons, tanto M × R (MAE 0,1250) como el producto de 5 factores (MAE 0,3910) superaron con claridad a sus rivales aditivos (0,3333 y 0,4713), y R volvió a transferirse de forma sublineal (β = 0,9196). Sigue siendo una grilla 2×2: los exponentes son descriptivos, y faltan una grilla 3×3 fuera de muestra y la replicación con LLMs de frontera.

## 21. Cierre: la verificación humana como límite de A

### Desde adentro de la máquina
Vista desde adentro de una inteligencia artificial, la fórmula pierde su afuera. M no es una biblioteca que la IA consulta, sino aquello de lo que está hecha. R no es una herramienta que usa, sino la forma en que procesa. K y S, que desde afuera son chequeos, desde adentro se miden con la misma vara que se quiere medir. La máquina puede mejorar los cuatro factores casi sin límite. Pero hay uno que no puede siquiera empezar a calcular sola: A.

### A no es una propiedad de la respuesta
La sección 19 midió A como la proporción de lo producido que aterriza en el mundo. Pero el protocolo dejó a la vista algo que va más allá de un detalle de método: para medir A hubo que decidir qué cuenta como aterrizar. Hubo que elegir una ventana de tiempo, distinguir un uso real de una mención decorativa y sentar a un panel. Ninguna de esas decisiones sale de los datos.

Eso se debe a que la aplicabilidad no es una propiedad de una respuesta, como su longitud o su coherencia. Es una relación entre una respuesta y un propósito. Una demostración impecable puede tener A alto para un matemático y nulo para un médico, y una predicción exacta puede servir para curar o para atacar. A no se mide sin antes decir para qué y para quién.

### Quien fija el propósito fija el techo
Esta es la tesis del cierre. La verificación humana no es solamente el rol estructural de quien revisa desde afuera. Es lo que **define el límite de A**. Y como A gobierna toda la fórmula, sea como exponente o como factor, quien fija el propósito fija el techo del conocimiento.

Una máquina puede estimar A, pero solo contra fines que alguien le dio. Si fijara sus propios fines, A se volvería autorreferencial: conocimiento que aterriza en los propósitos del mismo sistema que lo produjo. Eso cumple formalmente con la fórmula, pero ya no es conocimiento para nadie.

### Más allá de verificar está decidir
De acá sale una consecuencia que el resto del paper no veía. Mientras M × R × K × S crece, lo escaso deja de ser la capacidad de producir conocimiento, y con el tiempo también deja de ser la capacidad de verificarlo, que se puede delegar en verificadores formales, en otros modelos y en cadenas de procedencia. Lo que queda escaso es el juicio sobre qué vale la pena saber. La presión del sistema se corre de la pregunta "¿esto es cierto?" a la pregunta "¿esto importa, y para quién?".

Ese corrimiento le da otro sentido al título. Ir "más allá de la verificación humana" no es dejarla atrás ni ponerla en otro lugar. Es descubrir que verificar nunca fue la función más profunda del humano en la fórmula. La más profunda es decidir hacia dónde tiene que aterrizar el conocimiento.

### El riesgo que esto abre
Si eso es cierto, el riesgo mayor no es que las máquinas se equivoquen ni que nadie pueda revisarlas. Es que los humanos deleguen, por comodidad o por velocidad, la definición de los propósitos, y que A empiece a medirse contra lo que el sistema ya sabe hacer bien en lugar de contra lo que hace falta. En ese escenario, C puede crecer en todos sus números y achicarse en lo único que importa.

### Una tesis, no una medición
Esto es una tesis filosófica, no un resultado medido, y la sección 20 obliga a decirlo. Pero tiene una consecuencia que sí se puede observar. En el protocolo de A de la sección 19, el panel humano no es una comodidad metodológica que algún día se va a automatizar. Es el lugar exacto donde la fórmula toca el mundo. Si un día ese panel se reemplaza por completo, la fórmula va a seguir dando números, pero esos números ya no van a medir conocimiento. Van a medir la eficiencia de un sistema que se responde a sí mismo.

## Notas y referencias

[^kurzweil]: Ray Kurzweil, "The Law of Accelerating Returns", 2001. [Enlace](https://web.archive.org/web/20150114213500/http:/www.kurzweilai.net/the-law-of-accelerating-returns)
[^price]: Derek J. de Solla Price, *Little Science, Big Science*, 1963. [Enlace](https://garfield.library.upenn.edu/lilscibi.html)
[^nordhaus]: William D. Nordhaus, "Are We Approaching an Economic Singularity?", NBER Working Paper 21547, 2015. [Enlace](https://www.nber.org/papers/w21547)
[^bloom]: Nicholas Bloom, Charles I. Jones, John Van Reenen y Michael Webb, "Are Ideas Getting Harder to Find?", *American Economic Review*, 2020. [Enlace](https://doi.org/10.1257/aer.20180338)
[^jones]: Charles I. Jones, trabajo sobre efectos de escala en modelos de crecimiento, que resume el debate entre Romer (1990) y Jones (1995). [Enlace](https://web.stanford.edu/~chadj/scaleff10.pdf)
[^hunter]: Anthony Hunter y Sébastien Konieczny, "Measuring Inconsistency through Minimal Inconsistent Sets", KR 2008. [Enlace](http://www0.cs.ucl.ac.uk/staff/A.Hunter/papers/kr08.pdf)
[^gohr]: Aron Gohr, "Improving Attacks on Round-Reduced Speck32/64 Using Deep Learning", CRYPTO 2019. [Enlace](https://eprint.iacr.org/2019/037)
[^salsa]: Emily Wenger y otros, "SALSA: Attacking Lattice Cryptography with Transformers", NeurIPS 2022. [Enlace](https://arxiv.org/abs/2207.04785)
[^comunicado]: OpenAI y Anthropic, comunicado conjunto sobre avances recientes en criptografía, 5 de diciembre de 2026. [Enlace](https://openai.com/index/joint-statement-recent-advances-cryptography/)
[^nist]: NIST, publicación de los primeros tres estándares de cifrado post-cuántico, agosto de 2024. [Enlace](https://www.nist.gov/news-events/news/2024/08/nist-releases-first-3-finalized-post-quantum-encryption-standards)
[^tymoczko]: Thomas Tymoczko, "The Four-Color Problem and Its Philosophical Significance", *The Journal of Philosophy*, 1979. [Enlace](https://patio.fadu.edu.uy/wp-content/uploads/2014/10/Tymoczko.pdf)
[^flyspeck]: Thomas Hales y otros, "A Formal Proof of the Kepler Conjecture", *Forum of Mathematics, Pi*, 2017. [Enlace](https://doi.org/10.1017/fmp.2017.1)
[^humphreys]: Paul Humphreys, "The Philosophical Novelty of Computer Simulation Methods", *Synthese*, 2009. [Enlace](https://www.filosoficas.unam.mx/docs/1870/files/Humphreys.pdf)
[^thompson]: Ken Thompson, "Reflections on Trusting Trust", *Communications of the ACM*, 1984. [Enlace](https://cacm.acm.org/research/reflections-on-trusting-trust/)
[^wheeler]: David A. Wheeler, "Fully Countering Trusting Trust through Diverse Double-Compiling", 2009. [Enlace](https://arxiv.org/abs/1004.5548)
[^compcert]: Xavier Leroy, "Formal Verification of a Realistic Compiler", *Communications of the ACM*, 2009. [Enlace](https://cacm.acm.org/research/formal-verification-of-a-realistic-compiler/)
[^debate]: Geoffrey Irving, Paul Christiano y Dario Amodei, "AI Safety via Debate", 2018 ([enlace](https://arxiv.org/abs/1805.00899)); Paul Christiano, Buck Shlegeris y Dario Amodei, "Supervising Strong Learners by Amplifying Weak Experts", 2018 ([enlace](https://arxiv.org/abs/1810.08575)).
[^kaplan]: Jared Kaplan y otros, "Scaling Laws for Neural Language Models", 2020. [Enlace](https://arxiv.org/abs/2001.08361)
[^chinchilla]: Jordan Hoffmann y otros, "Training Compute-Optimal Large Language Models", 2022. [Enlace](https://arxiv.org/abs/2203.15556)
[^prov]: W3C, familia de documentos PROV, recomendación de 2013. [Enlace](https://www.w3.org/news/2013/the-prov-family-of-documents-are-w3c-recommendations/)
[^datasheets]: Timnit Gebru y otros, "Datasheets for Datasets", 2018. [Enlace](https://arxiv.org/abs/1803.09010)
[^modelcards]: Margaret Mitchell y otros, "Model Cards for Model Reporting", 2018. [Enlace](https://arxiv.org/abs/1810.03993)
[^c2pa]: Coalition for Content Provenance and Authenticity, especificación técnica C2PA 2.1. [Enlace](https://spec.c2pa.org/specifications/specifications/2.1/specs/C2PA_Specification.html)
[^lipton]: Zachary C. Lipton, "The Mythos of Model Interpretability", 2016. [Enlace](https://arxiv.org/abs/1606.03490)
