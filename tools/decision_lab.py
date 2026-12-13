"""Bilingual markup for the seven behavioural decisions."""
def challenge(lang):
    def tr(es, en):
        return en if lang == 'en' else es
    return f"""<section id="decision-challenge" class="decision-lab" aria-labelledby="lab-name"><div class="wrap">
    <div class="lab-heading"><div><p class="lab-kicker">Lab · {tr('Economía del comportamiento','Behavioural economics')}</p>
    <h1 id="lab-name">{tr('¿Cómo decides en equipo?', 'How do you make team decisions?')}</h1>
    <p>{tr('¿Cuánto delegas? ¿Qué reparto aceptarías? Completa siete retos de menos de un minuto y traza tu mapa de decisiones. Tienes un intento por reto.', 'How much would you delegate? What split would you accept? Complete seven challenges of under a minute each to build your decision map. You get one attempt per challenge.')}</p></div>
    <a class="lab-jump" href="#choose-task">{tr('Elegir un reto','Pick a challenge')} ↓</a></div>
    <noscript><p>{tr('Activa JavaScript para jugar. Puedes leer cómo funciona el perfil al pie de esta página.', 'Enable JavaScript to play. You can read how the profile works below.')}</p></noscript>
    <div class="challenge-workbench">
      <section class="task-sheet" aria-labelledby="task-title">
        <p id="task-kicker" class="lab-kicker"></p><h2 id="task-title" tabindex="-1"></h2>
        <p id="brief"></p><div id="illustration"></div><div id="controls"></div>
      </section>
      <section class="lab-chart" aria-labelledby="profile-heading"><div class="chart-head"><h2 id="profile-heading" tabindex="-1">{tr('Tu mapa de decisiones','Your decision map')}</h2><strong id="progress-text" aria-label="{tr('Retos completados','Challenges completed')}">0 / 7</strong><button type="button" id="close-profile">{tr('Cerrar','Close')} <span aria-hidden="true">×</span></button></div>
        <p class="mean-key">{tr('Diferencia en puntos porcentuales (pp) respecto a una media simulada. No hay datos de otros jugadores.', 'Difference in percentage points (pp) from a simulated average. No actual player data is used.')}</p>
        <div class="chart-body"><svg id="mesh" viewBox="32 16 276 265" aria-hidden="true" focusable="false"></svg>
        <ol id="axis-list" aria-label="{tr('Valores de los siete ejes','Values on all seven axes')}"></ol></div><p id="map-caption" aria-live="polite"></p><p class="map-key">{tr('El signo + indica una proporción mayor y el −, una menor. Ambos describen elecciones, sin calificarlas.', 'A + means a higher proportion and a − means a lower one. Neither is a grade.')}</p>
      </section>
    </div>
    <dialog id="profile-view" aria-labelledby="profile-heading"></dialog>
    <section class="task-library" id="choose-task"><h2>{tr('Elige tu reto','Pick your challenge')}</h2><div id="picker"></div></section>
    <details class="lab-notes"><summary>{tr('Cómo leer tu perfil','How to read your profile')}</summary>
      <p>{tr('Si compartes 4 de 10 fichas, compartes el 40 %. Al restar la referencia del 28,35 %, obtienes +11,7 pp. El anillo discontinuo equivale a cero de diferencia. Una raya en la lista indica un reto pendiente.', 'Sharing 4 of 10 tokens means giving 40%. Subtract the 28.35% reference and the difference is +11.7 pp. The dashed ring marks zero difference. A dash in the list means a challenge is pending.')}</p>
      <p>{tr('Comparamos la fracción del máximo que eliges. Para el cobro aplazado dividimos 10 entre tu mínimo a un mes. Cuanto menos pidas por esperar, mayor será esa proporción. Para el riesgo dividimos la distancia elegida entre 6 metros. Acertar la diana no cambia tu perfil.', 'We compare your choice as a share of the maximum. For delayed payment we divide 10 by your minimum in a month. The less extra you ask for, the higher the proportion. For risk we divide the chosen distance by 6 metres. Hitting the target does not change your profile.')}</p>
      <h3>{tr('De dónde salen las referencias','Where the benchmarks come from')}</h3>
      <p>{tr('Adaptamos resultados de juegos con reglas y participantes distintos. Estas cifras orientativas no permiten evaluar competencias profesionales ni seleccionar personal.', 'We adapt findings from games with different rules and participants. These illustrative figures cannot assess professional skills or support recruitment decisions.')}</p>
      <ul class="ref-list">
        <li>{tr('Riesgo y horizonte temporal. Usamos dos supuestos propios, 3,5 metros (punto medio entre 1 y 6) y 11 fichas en un mes frente a 10 hoy. No disponemos de medias comparables.', 'Risk and time preference. We assume 3.5 metres (midway between 1 and 6) and 11 tokens in a month versus 10 today. Comparable averages are unavailable.')}</li>
        <li>{tr('Apoyo al equipo. El 28,35 % del presupuesto en el juego del dictador.', 'Team support. A gift of 28.35% of the budget in the dictator game.')} <a href="https://doi.org/10.1007/s10683-011-9283-7">Engel (2011)</a>.</li>
        <li>{tr('Delegación y reciprocidad. Envío del 50,88 % de la dotación y devolución del 36,51 % de lo recibido en el juego de confianza. Aquí el retorno al delegar se sortea.', 'Delegation and reciprocity. Sending 50.88% of the endowment and returning 36.51% of the amount received in the trust game. Here the return on delegation is random.')} <a href="https://www.sciencedirect.com/science/article/pii/S0167487011000869">Johnson &amp; Mislin (2011)</a>.</li>
        <li>{tr('Firmeza al negociar. Aproximamos el mínimo aceptable al 25 % del total, es decir, 2,5 fichas de un máximo elegible de 5.', 'Bargaining stance. We approximate the minimum accepted share at 25% of the total, or 2.5 tokens out of a maximum choice of 5.')} <a href="https://doi.org/10.1007/s10919-015-0206-8">Tang et al.</a></li>
        <li>{tr('Inversión colectiva. Usamos el 50 %, punto medio del intervalo habitual de aportaciones del 40 al 60 % en', 'Joint investment. We use 50%, the midpoint of the typical 40–60% range in')} <a href="https://pure.mpg.de/rest/items/item_3239101_1/component/file_3239102/content#page=18">{tr('juegos de bienes públicos','public goods games')}</a>.</li>
      </ul>
      <p>{tr('Las fichas y las demás personas son simuladas. El perfil describe decisiones de esta partida. Un envío también puede reflejar generosidad y rechazar un reparto puede expresar una preferencia por la equidad. Si el navegador lo permite, tus respuestas se conservan durante la sesión de esta pestaña, incluso al recargar.', 'Tokens and other players are simulated. The profile describes choices in this game. Sending tokens can also reflect generosity, while rejecting an offer can reflect a preference for fairness. If your browser allows it, your choices stay in this tab for the session, even if you reload.')}</p>
      <p>{tr('Tomamos seis dimensiones de la investigación de Armin Falk y colaboradores y añadimos cooperación. Estas adaptaciones son didácticas. La medida validada y sus ponderaciones están documentadas en la', 'We use six dimensions studied by Armin Falk and colleagues and add cooperation. These are teaching adaptations. The validated measures and their weights are documented by the')} <a href="https://gps.econ.uni-bonn.de/about">Global Preferences Survey</a>.</p>
    </details><p class="lab-session">{tr('Una decisión por reto · Fichas ficticias', 'One choice per challenge · Hypothetical tokens')}</p></div></section>"""
