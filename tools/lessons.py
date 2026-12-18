"""Two versions of the same classroom exercise, with a working static example."""
from html import escape
import json
from tools.exercises import exercises

SAMPLE = {'A': (10, 15), 'B': (10, 20), 'C': (5, 7)}
DEFAULT = 10


def example(subject, tr):
    groups = ', '.join(f'"{g}"' for g, pair in SAMPLE.items() for _ in pair)
    values = ', '.join(str(v) for pair in SAMPLE.values() for v in pair)
    first = tr('Conserva solo los valores superiores al umbral.', 'Keep only values above the threshold.')
    second = tr('Compara las medias de los grupos.', 'Compare the group means.')
    mean = tr('Media', 'Mean')
    if subject == 'r':
        return f'''library(dplyr)
library(ggplot2)

datos <- tibble(
  grupo = c({groups}),
  valor = c({values})
)

# {first}
umbral <- {DEFAULT}
resultado <- datos |>
  filter(valor > umbral) |>
  mutate(doble = 2 * valor) |>
  group_by(grupo) |>
  summarise(
    n = n(),
    suma = sum(doble),
    promedio = mean(valor),
    .groups = "drop"
  ) |>
  mutate(cociente = suma / promedio)
print(resultado)

# {second}
grafico <- ggplot(resultado, aes(grupo, promedio)) +
  geom_col(fill = "#205d5b", width = 0.6) +
  scale_x_discrete(limits = c("A", "B", "C")) +
  expand_limits(y = c(0, 20)) +
  labs(x = NULL, y = "{mean}") +
  theme_minimal(base_size = 18)
print(grafico)
'''
    return f'''import pandas as pd
import matplotlib.pyplot as plt

datos = pd.DataFrame({{
    "grupo": [{groups}],
    "valor": [{values}],
}})

# {first}
umbral = {DEFAULT}
filas = datos.loc[datos["valor"] > umbral].copy()
filas["doble"] = 2 * filas["valor"]
resultado = filas.groupby("grupo", as_index=False).agg(
    n=("valor", "size"),
    suma=("doble", "sum"),
    promedio=("valor", "mean"),
)
resultado["cociente"] = resultado["suma"] / resultado["promedio"]
print(resultado)

# {second}
medias = resultado.set_index("grupo")["promedio"]
medias = medias.reindex(["A", "B", "C"])
fig, ax = plt.subplots(figsize=(5, 3.3), layout="constrained")
ax.bar(medias.index, medias, color="#205d5b", width=0.6)
ax.set_ylabel("{mean}")
ax.set_ylim(top=max(20, ax.get_ylim()[1]))
plt.show()
'''


def library(subject, tr):
    def link(url, label):
        return f'<a href="{url}">{label}</a>'

    if subject == 'r':
        setup = tr('Instala R y RStudio', 'Install R and RStudio')
        install = link('https://posit.co/download/rstudio-desktop/', setup)
        install += tr('. En la consola de RStudio ejecuta una vez', '. Run this once in the RStudio console')
        command = 'install.packages("tidyverse")'
        run = tr('Abre el archivo .R en RStudio y pulsa «Source» para ejecutar el análisis completo.',
                 'Open the .R file in RStudio and select “Source” to run the full analysis.')
        reading = [
            (tr('R para Ciencia de Datos', 'R for Data Science'), tr('https://es.r4ds.hadley.nz/', 'https://r4ds.hadley.nz/'),
             tr('Empieza por la transformación de datos. Repite el ejercicio cambiando el orden de los pasos.',
                'Start with data transformation. Repeat the exercise with the steps in a different order.'),
             [('ModernDive', 'https://moderndive.com/1-getting-started.html'), ('R-Ladies Sydney', 'https://rladiessydney.org/courses/01-basicbasics-1')]),
            ('R Graphics Cookbook', 'https://r-graphics.org/',
             tr('Elige un gráfico y dibújalo con los seis datos de clase. Añade después las medias.',
                'Pick a chart and draw it with the six classroom observations. Then add the means.'),
             [('ggplot2', 'https://ggplot2-book.org/'), (tr('Guías de Posit', 'Posit cheat sheets'), 'https://opensource.posit.co/resources/cheatsheets/')]),
            ('Shiny', 'https://shiny.posit.co/',
             tr('Convierte el umbral en un control para que otra persona pueda explorar tu gráfico.',
                'Turn the threshold into a slider so someone else can explore your plot.'),
             [('htmlwidgets', 'https://www.htmlwidgets.org/'), ('flexdashboard', 'https://rstudio.github.io/flexdashboard/'), ('tidymodels', 'https://www.tidymodels.org/start/')]),
        ]
    else:
        install = link('https://www.python.org/downloads/', tr('Instala Python', 'Install Python'))
        install += tr('. En la terminal de tu entorno ejecuta', '. In your environment’s terminal, run')
        command = 'python -m pip install pandas matplotlib'
        run = tr('Guarda el archivo y ejecuta ', 'Save the file and run ') + '<code>python grupos.py</code>'
        run += tr(' desde su carpeta. También puedes copiar el código en ', ' in its folder. You can also paste the code into ')
        run += link('https://jupyter.org/install', 'Jupyter Notebook') + '.'
        reading = [
            ('Python Data Science Handbook', 'https://jakevdp.github.io/PythonDataScienceHandbook/',
             tr('Ve al capítulo de pandas. Busca cómo agrupar filas y compara el ejemplo del libro con el de clase.',
                'Go to the pandas chapter. Find the section on grouping rows and compare its example with ours.'),
             [('pandas', 'https://pandas.pydata.org/docs/getting_started/intro_tutorials/index.html'), ('Jupyter', 'https://jupyter.org/install')]),
            ('Matplotlib', 'https://matplotlib.org/stable/gallery/index.html',
             tr('Prueba un diagrama de puntos. ¿Qué diferencias entre observaciones ocultaban las barras?',
                'Try a dot plot. Which differences between observations did the bars hide?'),
             [('seaborn', 'https://seaborn.pydata.org/examples/index.html'), ('Bokeh', 'https://bokeh.org/'), ('Dash', 'https://dash.plotly.com/tutorial')]),
            ('statsmodels', 'https://www.statsmodels.org/stable/gettingstarted.html',
             tr('Para empezar con econometría, ajusta una regresión con los datos de la guía e interpreta la pendiente.',
                'For an introduction to econometrics, fit a regression using the guide’s data and interpret the slope.'),
             [('scikit-learn', 'https://scikit-learn.org/stable/getting_started.html'), ('Voilà', 'https://voila.readthedocs.io/en/stable/')]),
        ]
    books = ''.join(f'<article><h3>{link(url, title)}</h3><p>{text}</p>'
                    f'<div>{"".join(link(u, name) for name, u in related)}</div></article>'
                    for title, url, text, related in reading)
    return f'<p>{install}</p><pre>{escape(command)}</pre><p>{run}</p>', books


def lesson(lang, subject, route, papers):
    def tr(es, en):
        return en if lang == 'en' else es

    name = 'R' if subject == 'r' else 'Python'
    title = tr('Análisis de datos en ', 'Data analysis in ') + name
    description = tr(f'Aprende a filtrar, agrupar y representar datos en {name} con un editor que ejecuta el código en el navegador y muestra el gráfico sin instalar nada.',
                     f'Learn how to filter, group and plot data in {name} by running code and viewing the plot in your browser, without installing anything.')
    switch = ''
    for key, label in [('r', 'R'), ('python', 'Python')]:
        current = ' aria-current="page"' if key == subject else ''
        switch += f'<a href="{route(key + "/")}"{current}>{label}</a>'
    rows = ''
    for group, pair in SAMPLE.items():
        subset = [v for v in pair if v > DEFAULT]
        avg = sum(subset) / len(subset) if subset else 0
        points = ''.join(f'<span data-point="{v}" class="{"out" if v <= DEFAULT else ""}">{v}</span>' for v in pair)
        rows += f'''<tr><th scope="row">{group}</th><td><div class="points">{points}</div></td>
          <td data-count>{len(subset)}</td><td><div class="mean-cell">
          <span class="mean-track" aria-hidden="true"><i style="width:{avg * 5}%"></i></span>
          <span data-mean>{f"{avg:g}" if subset else "—"}</span></div></td></tr>'''
    setup, books = library(subject, tr)
    cases = exercises(subject, tr, papers)
    options = ''.join(f'<option value="{item["key"]}">{n} · {escape(item["title"])}</option>'
                      for n, item in enumerate(cases, 1))
    exercise_data = json.dumps(cases, ensure_ascii=False).replace('<', '\\u003c')
    filename = 'grupos.R' if subject == 'r' else 'grupos.py'
    return title, description, f'''
<article class="lesson wrap">
  <header class="lesson-head">
    <div><p class="lesson-tag">{tr('Docencia', 'Teaching')}</p><h1>{title}</h1></div>
    <nav class="lesson-switch" aria-label="{tr('Lenguaje de programación', 'Programming language')}">{switch}</nav>
  </header>
  <div class="exercise-picker" hidden>
    <div><label for="exercise">{tr('Economía del comportamiento', 'Behavioural economics')}</label>
      <span>{tr('Cinco ejercicios con datos publicados, de menor a mayor dificultad.', 'Five exercises with published data, in order of increasing difficulty.')}</span>
    </div>
    <select id="exercise">
      <option value="">{tr('Introducción · Filtrar y agrupar', 'Introduction · Filter and group')}</option>{options}
    </select>
    <button id="previous-case" type="button">← {tr('Anterior','Previous')}</button>
    <button id="next-case" type="button">{tr('Siguiente', 'Next')} →</button>
  </div>
  <div class="lesson-progress"><span id="case-count"></span> <a hidden id="case-csv">{tr('Descargar tabla (CSV)','Download table (CSV)')}</a></div>
  <script type="application/json" id="exercise-data">{exercise_data}</script>
  <section class="lesson-demo">
    <div class="lesson-control">
      <h2>{tr('¿Qué pasa con la media al filtrar?', 'What happens to the mean when you filter?')}</h2>
      <p>{tr('Partimos de seis observaciones en tres grupos. Conservamos solo los valores que superan el umbral.',
             'We start with six observations in three groups. We keep only values above the threshold.')}</p>
      <label for="threshold">{tr('Valores mayores que', 'Values greater than')} <b id="cut">{DEFAULT}</b></label>
      <input id="threshold" type="range" min="0" max="19" value="{DEFAULT}" hidden>
      <a href="#workbench" class="go-editor" hidden>{tr('Editar y ejecutar el código', 'Edit and run the code')} ↓</a>
    </div>
    <div class="lesson-results">
      <table aria-label="{tr('Resultados por grupo', 'Results by group')}">
        <thead><tr><th scope="col">{tr('Grupo','Group')}</th><th scope="col">{tr('Datos','Data')}</th>
        <th scope="col"><abbr title="{tr('Observaciones incluidas', 'Included observations')}">n</abbr></th>
        <th scope="col">{tr('Media','Mean')}</th></tr></thead>
        <tbody>{rows}</tbody>
      </table>
      <p class="lesson-note" role="status">{tr('En C no quedan datos. La media no se puede calcular.', 'No data remain in C, so its mean is undefined.')}</p>
    </div>
  </section>
  <section class="workbench" id="workbench" data-runtime="{subject}">
    <div class="exercise-copy" hidden>
      <p class="case-level"></p>
      <h2 id="case-title"></h2>
      <div class="case-givens">
        <p id="case-context"></p>
        <table class="case-data" aria-labelledby="case-title"></table>
        <p class="case-source"><span>{tr('Datos agregados', 'Aggregate data')}</span> · <a target="_blank" rel="noopener"></a></p>
      </div>
      <div class="case-guidance">
      <p id="case-task"></p>
      <div class="case-tools">
        <button id="hint" type="button" aria-controls="hint-text" aria-expanded="false">{tr('Pista', 'Hint')}</button>
        <button id="solution" type="button"></button>
      </div>
      <p id="hint-text" hidden></p>
      </div>
    </div>
    <h2>{tr('Pruébalo en ', 'Try it in ')}{name}</h2>
    <p>{tr('Prueba con 10 y después con 6 en la línea de «umbral». Pulsa «Ejecutar» tras cada cambio. ¿Qué grupo reaparece?', 'Try 10 and then 6 on the “umbral” line. Press “Run” after each change. Which group reappears?')}</p>
    <div class="bench-grid">
      <div class="edit-panel">
        <div class="edit-bar">
          <label for="editor">{filename}</label>
          <div>
            <button type="button" id="reset-script" hidden>{tr('Restaurar', 'Reset')}</button>
            <a id="download-script" download="{filename}" hidden>{tr('Descargar', 'Download')}</a>
          </div>
        </div>
        <pre class="static-source" tabindex="0"><code id="script">{escape(example(subject, tr))}</code></pre>
        <textarea id="editor" spellcheck="false" autocorrect="off" autocapitalize="off" autocomplete="off" wrap="soft" rows="15" hidden></textarea>
        <div class="run-bar" hidden>
          <button type="button" id="run-script" class="button" aria-keyshortcuts="Control+Enter Meta+Enter">
            <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path fill="currentColor" d="M2 1L13 7 2 13Z"/></svg>
            {tr('Ejecutar', 'Run')}
          </button>
          <span>Ctrl / ⌘ + Enter</span>
          <button id="stop-script" type="button" hidden>{tr('Detener', 'Stop')}</button>
        </div>
      </div>
      <div class="plot-panel" hidden>
        <h3>{tr('Resultado', 'Output')}</h3>
        <p id="run-status" role="status"></p>
        <div id="feedback" role="status" hidden></div>
        <div id="case-guide" hidden>
          <strong>{tr('Tu turno', 'Your turn')}</strong>
          <p>{tr('Sustituye', 'Replace')} <code>{'NULL' if subject == 'r' else 'None'}</code> {tr('por tu cálculo en la línea de', 'with your calculation on the line for')} <code>respuesta</code>. {tr('Ejecuta el código para comprobar el resultado numérico. Puedes redondear a dos decimales.', 'Run your code to check the numerical result. You can round to two decimal places.')}</p>
        </div>
        <div class="plot-placeholder" aria-hidden="true">
          <p>{tr('Vista previa del ejemplo · Media por grupo', 'Example preview · Mean by group')}</p>
          <div><i data-group="A"></i><i data-group="B"></i><i data-group="C"></i></div>
        </div>
        <canvas id="plot" role="img" aria-label="{tr('Último gráfico generado con', 'Latest plot generated with')} {name}" hidden></canvas>
        <pre id="console" tabindex="0" hidden></pre>
      </div>
    </div>
    <noscript><p>{tr('Activa JavaScript para ejecutar el código en esta página.', 'Enable JavaScript to run the code on this page.')}</p></noscript>
  </section>
  <section class="lesson-code">
    <div>
      <details><summary>{tr('Cómo usar ', 'How to use ')}{name}{tr(' en tu ordenador', ' on your computer')}</summary>
        {setup}
      </details>
    </div>
    <div>
      <details>
        <summary>{tr('¿Por qué el cociente da lo mismo en A y B con el umbral en 10?', 'Why is the ratio the same for A and B at a threshold of 10?')}</summary>
        <p>{tr('En A queda el 15 y en B, el 20. Si duplicas cada valor y divides por la media de su grupo, obtienes 30 / 15 y 40 / 20. Ambos dan 2.',
               'A keeps 15 and B keeps 20. Double each value and divide by its group mean. You get 30 / 15 and 40 / 20. Both equal 2.')}</p>
        <p>{tr('El código divide la suma de los valores duplicados entre la media original de los que quedan. El resultado es siempre el doble del número de observaciones del grupo. Baja el umbral a 6 y comprueba en el código por qué C da 2 y los otros grupos dan 4.',
               'The code divides the sum of the doubled values by the mean of the retained values. This gives twice the group size. Lower the threshold to 6 and run the code to see why C gives 2 and the other groups give 4.')}</p>
      </details>
    </div>
  </section>
  <section class="lesson-library"><h2>{tr('Lee, lee mucho', 'Keep reading')}</h2>
    <div>{books}</div>
  </section>
</article>'''
