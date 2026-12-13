// Load a single runtime on demand. Terminating this worker also stops a busy interpreter.
let evaluate;
const progress = stage => self.postMessage({stage});
const limit = 16000;

async function startR() {
  const baseUrl = 'https://webr.r-wasm.org/v0.6.1/';
  const {WebR, ChannelType} = await import(baseUrl + 'webr.mjs');
  const r = new WebR({baseUrl, channelType:ChannelType.PostMessage, interactive:false});
  await r.init();
  progress('packages');
  await r.installPackages(['ggplot2', 'dplyr'], {quiet:true});
  await r.evalRVoid('suppressPackageStartupMessages({library(dplyr); library(ggplot2)})');
  return async code => {
    const shelter = await new r.Shelter();
    try {
      const env = await new shelter.REnvironment();
      const result = await shelter.captureR(code, {
        env, captureGraphics:{width:600, height:380}, captureConditions:true, withAutoprint:true
      });
      const lines = [];
      let error = false;
      for (const item of result.output) {
        if (item.type === 'stdout' || item.type === 'stderr') lines.push(item.data);
        else if (['error','warning','message'].includes(item.type)) {
          if (item.type === 'error') error = true;
          lines.push(await r.evalRString('conditionMessage(x)', {env:{x:item.data}}));
        }
      }
      let answer = [];
      if (!error) {
        const numbers = await r.evalRString(
          'if (exists("respuesta", inherits=FALSE) && is.numeric(respuesta) && length(respuesta) <= 8) paste(respuesta, collapse=",") else ""',
          {env});
        if (numbers) answer = numbers.split(',').map(Number);
      }
      const image = result.images.pop();
      for (const older of result.images) older.close();
      self.postMessage({stage:'result', text:lines.join('\n').slice(-limit), image, error, answer}, image ? [image] : []);
    } finally {
      await shelter.purge();
    }
  };
}

async function startPython() {
  const indexURL = 'https://cdn.jsdelivr.net/pyodide/v314.0.8/full/';
  const {loadPyodide} = await import(indexURL + 'pyodide.mjs');
  const py = await loadPyodide({indexURL});
  progress('packages');
  await py.loadPackage(['matplotlib', 'pandas']);
  // Capture the last figure in memory. Give each run its own globals, like a new script.
  py.runPython(String.raw`
import io, traceback, contextlib, matplotlib, warnings
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas
plt.rcParams.update({"figure.figsize": (6, 3.8), "figure.dpi": 120})

def _lesson(code, filename):
    plt.close("all")
    output = io.StringIO()
    png = io.BytesIO()
    error = False
    scope = {"__name__": "__main__"}
    def capture(*args, **kwargs):
        if plt.get_fignums():
            png.seek(0)
            png.truncate()
            # Suppress only the WASM renderer's internal coordinate warning.
            with warnings.catch_warnings():
                warnings.filterwarnings("ignore", "The [xy] parameter as float was deprecated",
                                        matplotlib.MatplotlibDeprecationWarning)
                plt.savefig(png, format="png")
    plt.show = capture
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(output):
        try:
            exec(compile(code, filename, "exec"), scope)
            if not png.tell() or (plt.get_fignums() and plt.gcf().stale):
                capture()
        except BaseException as exc:
            error = True
            traceback.print_exception(type(exc), exc, exc.__traceback__.tb_next, file=output)
        finally:
            plt.close("all")
    answer = []
    if not error and scope.get("respuesta") is not None:
        try:
            import numpy as np
            values = np.asarray(scope["respuesta"])
            if values.size <= 8 and values.dtype.kind in "iuf":
                answer = [float(x) for x in values.flat]
        except Exception:
            pass
    return output.getvalue()[-16000:], png.getvalue(), error, answer
`);
  const run = py.globals.get('_lesson');
  return async (code, filename) => {
    const result = run(code, filename);
    try {
      const [text, bytes, error, answer] = result.toJs();
      const image = bytes.length ? await createImageBitmap(new Blob([bytes], {type:'image/png'})) : null;
      self.postMessage({stage:'result', text, image, error, answer}, image ? [image] : []);
    } finally {
      result.destroy();
    }
  };
}

self.onmessage = async ({data:{language, code, filename}}) => {
  try {
    evaluate ??= await (language === 'r' ? startR() : startPython());
    progress('running');
    await evaluate(code, filename);
  } catch (e) {
    self.postMessage({stage:evaluate ? 'result' : 'failed', error:true, text:String(e.message || e).slice(-limit)});
  }
};
