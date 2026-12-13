"""Classroom exercises using published aggregate results, with no individual records."""


def exercises(subject, tr, papers):
    r = subject == 'r'
    items = []

    def add(key, title, level, context, task, hint, insight, location, expected, starter, solution):
        paper = papers[key]
        doi = 'https://doi.org/' + paper['doi']
        url = doi if key == 'airplanes' else paper['repository']['url']
        code = '# ' + doi + '\n' + starter.strip() + '\n'
        if r:
            code = code.replace('print(respuesta)\n\n', 'print(respuesta)\n\npar(mar=c(3.8, 4.3, 1, 1), cex=1.45, mgp=c(2.4, .75, 0))\n')
        blank = 'respuesta <- NULL' if r else 'respuesta = None'
        assert code.count(blank) == 1
        items.append(dict(key=key, title=title, level=level, context=context, task=task,
                          hint=hint, insight=insight, location=location, expected=expected,
                          paper=paper['title'], url=url, starter=code, blank=blank, solution=solution))

    complete = tr('Completa el cálculo', 'Complete the calculation')
    count = tr('Participantes', 'Participants')
    add('airplanes', tr('Riesgo en el primer lanzamiento', 'Risk on the first throw'),
        tr('Porcentajes', 'Percentages'),
        tr('Cada estudiante eligió desde dónde lanzar un avión de papel. El modelo sitúa la máxima ganancia esperada a 4,12 m. El gráfico agrupa las distancias del primer intento.',
           'Students chose where to throw a paper plane from. The model puts the highest expected payoff at 4.12 m. The chart groups distances on the first attempt.'),
        tr('¿Qué porcentaje de estudiantes lanzó desde más de 4,12 m? Guarda en respuesta el porcentaje de la tercera categoría sobre el total.',
           'What percentage threw from beyond 4.12 m? Store the third category’s percentage of the total in respuesta.'),
        tr('Divide el tercer recuento por la suma y multiplica por 100. En R el tercer elemento es n[3] y en Python es n[2].',
           'Divide the third count by the total and multiply by 100. The third element is n[3] in R and n[2] in Python.'),
        tr('54 de 100 participantes lanzaron desde más lejos que el óptimo teórico. La distancia por sí sola no distingue entre gusto por el riesgo y exceso de confianza en la puntería.',
           '54 out of 100 participants threw from beyond the theoretical optimum. Distance alone cannot distinguish risk seeking from overconfidence in accuracy.'),
        tr('Apartado 4.3 · Primer intento', 'Section 4.3 · First attempt'), [54],
        f'''n <- c(13, 33, 54)
distancia <- c("< 4 m", "4 m", "> 4.12 m")
# {complete}
respuesta <- NULL
print(respuesta)

barplot(n, names.arg = distancia,
        col = "#205d5b", ylab = "{count}")''' if r else
        f'''import matplotlib.pyplot as plt

n = [13, 33, 54]
distancia = ["< 4 m", "4 m", "> 4.12 m"]
# {complete}
respuesta = None
print(respuesta)

plt.bar(distancia, n, color="#205d5b")
plt.ylabel("{count}")
plt.show()''',
        'respuesta <- 100 * n[3] / sum(n)' if r else 'respuesta = 100 * n[2] / sum(n)')

    reference = tr('Dado justo', 'Fair die')
    observed = tr('Observado', 'Observed')
    add('honesty', tr('Honestidad y pagos', 'Honesty and payoffs'),
        tr('Valor esperado', 'Expected value'),
        tr('En el experimento del dado, 774 personas comunicaron un resultado en privado. Un tratamiento invertía el orden de los premios. El pago medio conjunto fue de 21,45 €.',
           'In a die experiment, 774 people privately reported an outcome. One treatment reversed the order of the prizes. The pooled mean payoff was €21.45.'),
        tr('Si las seis caras son equiprobables y se informa con sinceridad, ¿cuántos euros supera la media observada al valor esperado? Guarda la diferencia en respuesta.',
           'Assuming a fair die and truthful reporting, by how many euros does the observed mean exceed the expected payoff? Store the difference in respuesta.'),
        tr('Calcula la media de los seis premios. Invertir su orden no cambia esa media. Resta la referencia al pago observado.',
           'Average the six prizes. Reversing their order leaves this mean unchanged. Subtract the benchmark from the observed payment.'),
        tr('La referencia es 17,50 €. La diferencia de 3,95 € describe al conjunto. Estos datos no identifican quién informó de forma deshonesta.',
           'The benchmark is €17.50. The €3.95 gap describes the sample as a whole. These figures cannot identify who misreported.'),
        tr('Tabla 1 y apartado 4', 'Table 1 and section 4'), [3.95],
        f'''premios <- c(5, 10, 15, 20, 25, 30)
observado <- 21.45
# {complete}
respuesta <- NULL
print(respuesta)

barplot(c(mean(premios), observado),
        names.arg = c("{reference}", "{observed}"),
        ylab = "EUR", col = c("#205d5b", "#ffcb08"))''' if r else
        f'''import matplotlib.pyplot as plt
from statistics import mean

premios = [5, 10, 15, 20, 25, 30]
observado = 21.45
# {complete}
respuesta = None
print(respuesta)

plt.bar(["{reference}", "{observed}"],
        [mean(premios), observado],
        color=["#205d5b", "#ffcb08"])
plt.ylabel("EUR")
plt.show()''',
        'respuesta <- observado - mean(premios)' if r else 'respuesta = round(observado - mean(premios), 2)')

    time = tr('Tiempo', 'Time')
    risk = tr('Riesgo', 'Risk')
    decision = tr('Decisión', 'Decision')
    add('teenslab', tr('Paciencia y riesgo en adolescentes', 'Patience and risk in adolescence'),
        tr('Comparación de series', 'Comparing series'),
        tr('En TeensLab, la tarea del camión mide preferencias temporales y la de la máquina de chicles mide riesgo. Las dos series recogen el porcentaje que eligió B en cada decisión.',
           'In TeensLab, the truck task measures time preferences and the gumball task measures risk preferences. Each series gives the percentage choosing B at each decision.'),
        tr('Calcula riesgo menos tiempo en cada decisión. Guarda en respuesta dos números, la decisión del 1 al 6 con mayor diferencia absoluta y la diferencia con su signo en puntos porcentuales.',
           'Compute risk minus time for each decision. Store two numbers in respuesta, the decision from 1 to 6 with the largest absolute gap and its signed gap in percentage points.'),
        tr('Busca el máximo de los valores absolutos. Para el segundo número recupera la diferencia original. En Python la primera posición es 0.',
           'Find the maximum absolute value. For the second number, retrieve the original signed difference. Python starts indexing at 0.'),
        tr('En la decisión 5 la diferencia es 89,97 − 63,34 = 26,63 puntos. La opción B representa elecciones distintas en cada tarea. Los porcentajes agregados tampoco permiten reconstruir trayectorias individuales.',
           'At decision 5 the gap is 89.97 − 63.34 = 26.63 points. Option B represents different choices across tasks. Aggregate percentages cannot reveal individual trajectories.'),
        tr('Tablas 2 y 4 · Opción B', 'Tables 2 and 4 · Option B'), [5, 26.63],
        f'''tiempo <- c(16.37, 42.20, 53.07, 60.66, 63.34, 70.81)
riesgo <- c(10.57, 19.12, 54.59, 81.81, 89.97, 94.76)
# {complete}
respuesta <- NULL
print(respuesta)

colores <- c("#205d5b", "#a96a00")
matplot(1:6, cbind(tiempo, riesgo), type="b",
        col=colores, pch=c(16, 17), lty=1:2,
        xlab="{decision}", ylab="B (%)")
legend("topleft", c("{time}", "{risk}"),
       col=colores, lty=1:2, bty="n")''' if r else
        f'''import numpy as np
import matplotlib.pyplot as plt

tiempo = np.array([16.37, 42.20, 53.07, 60.66, 63.34, 70.81])
riesgo = np.array([10.57, 19.12, 54.59, 81.81, 89.97, 94.76])
# {complete}
respuesta = None
print(respuesta)

plt.plot(range(1, 7), tiempo, "o-", color="#205d5b", label="{time}")
plt.plot(range(1, 7), riesgo, "^--", color="#a96a00", label="{risk}")
plt.xlabel("{decision}")
plt.ylabel("B (%)")
plt.legend()
plt.show()''',
        'brecha <- riesgo - tiempo\ni <- which.max(abs(brecha))\nrespuesta <- c(i, brecha[i])' if r else
        'brecha = riesgo - tiempo\ni = np.argmax(abs(brecha))\nrespuesta = [int(i + 1), round(float(brecha[i]), 2)]')

    volunteer = tr('Voluntariado', 'Volunteering')
    sent, opened = tr('Enviados', 'Sent'), tr('Abiertos', 'Opened')
    calls = tr('Llamadas', 'Callbacks')
    add('volunteering', tr('Voluntariado y selección de personal', 'Volunteering and recruitment'),
        tr('Tasas condicionadas', 'Conditional rates'),
        tr('Se enviaron 2.000 currículos, la mitad con voluntariado. El primer valor de cada serie es del grupo de control y el segundo del grupo con voluntariado. Las empresas solo abrieron parte de los currículos.',
           'Of 2,000 CVs sent, half mentioned volunteering. The first value in each series is for the control group and the second for volunteering. Employers only opened some of the CVs.'),
        tr('Calcula la diferencia en tasas de llamada, voluntariado menos control. Guarda en respuesta dos brechas en puntos porcentuales, primero sobre todos los envíos y después sobre los currículos abiertos.',
           'Compute the callback rate difference, volunteering minus control. Store two gaps in percentage points in respuesta, first for all CVs sent and then for opened CVs only.'),
        tr('Divide las llamadas de cada grupo entre su propio denominador antes de restar. Multiplica las diferencias por 100. Evita redondear las tasas intermedias.',
           'Divide callbacks by each group’s own denominator before subtracting. Multiply the differences by 100. Avoid rounding intermediate rates.'),
        tr('La brecha pasa de 1,80 a 4,30 puntos al restringir la muestra. La primera mide la diferencia por candidatura enviada. La segunda describe solo las candidaturas que llegaron a abrirse.',
           'The gap rises from 1.80 to 4.30 points when restricting the sample. The first compares all applications sent. The second describes only those opened.'),
        tr('Documento de trabajo · Tabla 1 y resultados', 'Working paper · Table 1 and results'), [1.8, 100*(63/437-45/445)],
        f'''enviados <- c(1000, 1000)
abiertos <- c(445, 437)
llamadas <- c(45, 63)
# {complete}
respuesta <- NULL
print(respuesta)

tasas <- cbind(llamadas/enviados, llamadas/abiertos)
barplot(100*tasas, beside=TRUE,
        names.arg=c("{sent}", "{opened}"),
        col=c("#205d5b", "#ffcb08"), ylim=c(0, 21),
        legend.text=c("Control", "{volunteer}"),
        args.legend=list(bty="n", x="topleft"),
        ylab="{calls} (%)")''' if r else
        f'''import numpy as np
import matplotlib.pyplot as plt

enviados = np.array([1000, 1000])
abiertos = np.array([445, 437])
llamadas = np.array([45, 63])
# {complete}
respuesta = None
print(respuesta)

tasas = 100 * np.array([llamadas/enviados, llamadas/abiertos])
x = np.arange(2)
plt.bar(x - .18, tasas[:, 0], .36, label="Control", color="#205d5b")
plt.bar(x + .18, tasas[:, 1], .36, label="{volunteer}", color="#ffcb08")
plt.xticks(x, ["{sent}", "{opened}"])
plt.ylabel("{calls} (%)")
plt.legend()
plt.show()''',
        'total <- 100 * diff(llamadas / enviados)\nabiertos_gap <- 100 * diff(llamadas / abiertos)\nrespuesta <- c(total, abiertos_gap)' if r else
        'total = 100 * np.diff(llamadas / enviados)\nabiertos_gap = 100 * np.diff(llamadas / abiertos)\nrespuesta = [round(float(total[0]), 2), round(float(abiertos_gap[0]), 2)]')

    labels = tr('"Donación", "Expectativa"', '"Donation", "Expectation"')
    points = tr('Puntos porcentuales', 'Percentage points')
    add('generosity', tr('Generosidad e incertidumbre', 'Generosity and uncertainty'),
        tr('Intervalos de confianza', 'Confidence intervals'),
        tr('En marzo de 2020, 969 participantes decidieron cuánto donar y estimaron cuánto darían otras personas. Los modelos 1a y 2a comparan los días 23–25 con los días 20–22. Los coeficientes están expresados como proporciones.',
           'In March 2020, 969 participants chose how much to donate and estimated how much others would give. Models 1a and 2a compare 23–25 March with 20–22 March. The coefficients are proportions.'),
        tr('Construye intervalos normales del 95 % con los errores estándar robustos publicados. Guarda en respuesta cuatro límites en puntos porcentuales, inferior y superior de donación y después de expectativa. ¿Incluyen el cero?',
           'Construct normal 95% intervals using the reported robust standard errors. Store four bounds in percentage points in respuesta, lower and upper for donations, then lower and upper for expectations. Do they include zero?'),
        tr('Usa el coeficiente más o menos 1,96 veces su error estándar. Convierte ambos extremos a puntos porcentuales. El gráfico añadirá los intervalos cuando completes respuesta.',
           'Use the coefficient plus or minus 1.96 times its standard error. Convert both bounds to percentage points. The plot will add the intervals once you complete respuesta.'),
        tr('El intervalo de donación va de −10,31 a −1,69 puntos y el de expectativa de −6,54 a −0,26. Ambos excluyen el cero. La comparación entre fechas no permite por sí sola atribuir el cambio a una causa concreta.',
           'The approximate intervals are [−10.31, −1.69] and [−6.54, −0.26] points. Both exclude zero. A comparison between dates alone cannot establish what caused the change.'),
        tr('Tabla 1 · Modelos 1a y 2a', 'Table 1 · Models 1a and 2a'), [-10.312, -1.688, -6.536, -0.264],
        f'''beta <- c(-0.060, -0.034)
se <- c(0.022, 0.016)
# {complete}
respuesta <- NULL
print(respuesta)

plot(1:2, 100*beta, pch=19, col="#205d5b",
     xlim=c(.5, 2.5), ylim=c(-12, 2), xaxt="n",
     xlab="", ylab="{points}")
axis(1, at=1:2, labels=c({labels}))
abline(h=0, lty=2)
if (length(respuesta) == 4) {{
  segments(1:2, respuesta[c(1,3)], 1:2,
           respuesta[c(2,4)], col="#205d5b", lwd=2)
}}''' if r else
        f'''import numpy as np
import matplotlib.pyplot as plt

beta = np.array([-0.060, -0.034])
se = np.array([0.022, 0.016])
# {complete}
respuesta = None
print(respuesta)

plt.scatter([1, 2], 100*beta, color="#205d5b")
plt.xticks([1, 2], [{labels}])
plt.xlim(.5, 2.5)
plt.ylim(-12, 2)
plt.ylabel("{points}")
plt.axhline(0, linestyle="--", color="grey")
if respuesta is not None and np.size(respuesta) == 4:
    v = np.ravel(respuesta)
    plt.vlines([1, 2], v[::2], v[1::2], color="#205d5b")
plt.show()''',
        'inferior <- 100 * (beta - 1.96 * se)\nsuperior <- 100 * (beta + 1.96 * se)\nrespuesta <- as.vector(rbind(inferior, superior))' if r else
        'inferior = 100 * (beta - 1.96 * se)\nsuperior = 100 * (beta + 1.96 * se)\nrespuesta = np.column_stack((inferior, superior)).ravel()')
    return items
