# Antonio Alfonso

[Español](https://antonioalfonso.org/) · [English](https://antonioalfonso.org/en/) · [LinkedIn](https://www.linkedin.com/in/aalfonsoc/)

Economía experimental en la Universidad de Sevilla. El sitio reúne [servicios de investigación](https://antonioalfonso.org/servicios/), [propuestas para estudiantes](https://antonioalfonso.org/estudiantes/) y [vías de colaboración](https://antonioalfonso.org/colaborar/), con datos abiertos y ejercicios de R y Python.

[![Portada de Antonio Alfonso con red interactiva](screens/home.webp)](https://antonioalfonso.org/)

## Arquitectura · Architecture

Los catálogos de datos y el texto en español e inglés se editan por separado de las plantillas HTML. El generador comprueba las referencias, genera las páginas y limita los archivos públicos a una lista explícita. Los vídeos se descargan bajo demanda.

| Component | Purpose |
| --- | --- |
| [Content](data/) | Research, projects, bilingual copy, dates and links |
| [Templates](data/templates/) | Static HTML with named placeholders |
| [Generator](build.py) | Validates references and renders Spanish and English pages |
| [Browser code](assets/) | Local experiments, interactive illustrations and optional R and Python runtimes |
| [Checks](tests/) | Browser behaviour, accessibility, privacy, links and release integrity |

[![SONAR interactive experiment showing a die roll and its six payouts](screens/sonar.webp)](https://antonioalfonso.org/en/projects/sonar/)

## Building the site

A bilingual static portfolio for experimental economics and data science. Python 3.12 reads the catalogues in `data/`, validates their relationships and builds a static site. The core pages work without JavaScript. Interactive experiments run locally in the browser.

```sh
python build.py
python tools/release.py verify
python -m http.server 8000 --directory public
```

The build names scripts, stylesheets and fonts after their content. Changes to a font or teaching worker also update the file that loads it. Published PDF and media links remain stable.

## Reuse

Each research dataset has its own [licence and suggested citation](https://antonioalfonso.org/en/collaborate/). The fonts include their original [DM Sans](assets/dmsans-OFL.txt) and [Instrument Serif](assets/instrumentserif-OFL.txt) licence notices. For questions about the site code, photographs or teaching materials, [contact Antonio](https://antonioalfonso.org/en/#contact).

## Verification

```sh
python -m pip install -r requirements-dev.txt
python -m playwright install chromium firefox
python tools/fetch_axe.py
python -m unittest discover -s tests
python tests/check_static.py
python tools/check_browser.py --firefox
```

GitHub Actions checks the build before deploying to Pages. Mobile Lighthouse checks on both homepages, the SONAR project and the decision lab enforce budgets of 2.5 seconds for LCP, 0.1 for CLS and 425,000 transferred bytes. An explicit file inventory and SHA-256 manifest keep source files out of the deployment and verify the published bytes.

## Créditos / Credits

[Fuentes, privacidad y créditos](https://antonioalfonso.org/privacy/) · [Privacy and credits](https://antonioalfonso.org/en/privacy/). Articles, data and fonts retain their respective licences.

## Mantenimiento / Maintenance

El contenido profesional y las fechas por página se editan en el catálogo bilingüe, con la plantilla de portada en HTML. Al cambiar una página, revisa su fecha en el campo `last_modified`. Las fechas del CV corresponden a su revisión editorial.

- Weekly checks flag missing research links independently of deployment.
- Before a release, review the public file inventory, run the tests and check the local loading budgets. Enable the repository guard in a new clone with `git config --local core.hooksPath .githooks`.
- Every quarter, review roles, publications, data links and CVs in both languages.
- Before each academic year, check the supervision calendar and links against the faculty’s undergraduate and master’s pages.
- After changing page headings, run `python tools/render_social.py` with Pillow and Playwright installed, then rebuild. Social images are only fetched by link preview clients.
