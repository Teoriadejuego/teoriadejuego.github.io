"""Bilingual markup for the seven behavioural decisions."""
def challenge(lang):
    def tr(es, en):
        return en if lang == 'en' else es
    return f"""<section id="decision-challenge" class="decision-lab" aria-labelledby="lab-name"><div class="wrap">
    <div class="lab-heading"><div><p class="lab-kicker">Lab · {tr('Economía del comportamiento','Behavioural economics')}</p>
    <h1 id="lab-name">{tr('¿Cómo decides?', 'How do you decide?')}</h1>
    <p>{tr('Siete retos de menos de un minuto. Juega en el orden que quieras y descubre cómo se dibujan tus elecciones.', 'Seven challenges designed to take under a minute each. Play in any order and watch your choices take shape.')}</p></div>
    <a class="lab-jump" href="#choose-task">{tr('Elegir un reto','Pick a challenge')} ↓</a></div>
    <noscript><p>{tr('Activa JavaScript para jugar. Puedes leer cómo funciona el perfil al pie de esta página.', 'Enable JavaScript to play. You can read how the profile works below.')}</p></noscript>
    <div class="challenge-workbench">
      <section class="task-sheet" aria-labelledby="task-title">
        <p id="task-kicker" class="lab-kicker"></p><h2 id="task-title" tabindex="-1"></h2>
        <p id="brief"></p><div id="controls"></div>
      </section>
      <section class="lab-chart" aria-labelledby="profile-heading"><div class="chart-head"><h2 id="profile-heading" tabindex="-1">{tr('Tu perfil de decisiones','Your decision profile')}</h2><strong id="progress-text" aria-label="{tr('Retos completados','Challenges completed')}">0 / 7</strong></div>
        <div class="chart-body"><svg id="mesh" viewBox="32 16 276 265" aria-hidden="true" focusable="false"></svg>
        <ol id="axis-list" aria-label="{tr('Valores de los siete ejes','Values on all seven axes')}"></ol></div><p id="map-caption"></p>
        <button type="button" class="quiet" id="challenge-reset" hidden>{tr('Nueva partida','New game')}</button>
        <div id="reset-confirm" hidden><p>{tr('¿Borrar las siete decisiones de esta partida?', 'Clear all the choices in this game?')}</p><button id="keep" type="button">{tr('Seguir jugando','Keep playing')}</button> <button id="erase" class="quiet" type="button">{tr('Borrar y empezar','Clear and restart')}</button></div>
      </section>
    </div>
    <section class="task-library" id="choose-task"><h2>{tr('Elige tu reto','Pick your challenge')}</h2><div id="picker"></div></section>
    <details class="lab-notes"><summary>{tr('Cómo leer tu perfil','How to read your profile')}</summary>
      <p>{tr('En paciencia dividimos 10 entre tu mínimo a un mes. Cuanto menos pides por esperar, más lejos del centro aparece la marca. En los demás ejes representamos la proporción elegida del máximo disponible. Una raya indica un reto pendiente. El centro también puede ser una elección real de cero: consulta el valor junto al gráfico.', 'For patience, we divide 10 by your minimum payment in one month. The less extra you ask for, the further out the mark appears. The other axes show the fraction of the available maximum you chose. A dash means you have yet to play. A choice of zero sits at the centre and is recorded beside the chart.')}</p>
      <p>{tr('Las fichas y las demás personas son simuladas. El perfil describe decisiones de esta partida. Un envío también puede reflejar generosidad y rechazar un reparto puede expresar una preferencia por la equidad. Las respuestas se mantienen en esta página mientras está abierta y se borran al recargarla.', 'Tokens and other players are simulated. The profile describes choices in this game. Sending tokens can also reflect generosity, while rejecting an offer can reflect a preference for fairness. Choices stay in this page while it is open and are cleared on reload.')}</p>
      <p>{tr('Tomamos seis dimensiones de la investigación de Armin Falk y colaboradores y añadimos cooperación. Estas adaptaciones son didácticas. La medida validada y sus ponderaciones están documentadas en la', 'We use six dimensions studied by Armin Falk and colleagues and add cooperation. These are teaching adaptations. The validated measures and their weights are documented by the')} <a href="https://gps.econ.uni-bonn.de/about">Global Preferences Survey</a>.</p>
    </details><p class="lab-session">{tr('Partida local · Fichas ficticias · Al recargar se reinicia', 'Local game · Hypothetical tokens · Reloading starts a new game')}</p></div></section>"""
