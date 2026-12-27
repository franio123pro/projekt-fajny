"""Run the built tour in a disposable, graphical Firefox Flatpak profile."""
import argparse
import base64
import json
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "weryfikacja-firefox"
CACHE = Path.home() / ".var/app/org.mozilla.firefox/cache"


class Marionette:
    """Firefox's length-prefixed JSON protocol on a local socket."""
    def __init__(self, sock):
        self.sock = sock
        self.reader = sock.makefile("rb")
        self.sequence = 0
        assert self.receive()["marionetteProtocol"] == 3

    def receive(self):
        size = bytearray()
        while True:
            char = self.reader.read(1)
            if char == b":":
                break
            if not char.isdigit() or len(size) > 9:
                raise RuntimeError("Nieprawidłowa odpowiedź Firefoksa")
            size.extend(char)
        return json.loads(self.reader.read(int(size)))

    def call(self, name, **params):
        self.sequence += 1
        data = json.dumps([0, self.sequence, name, params]).encode()
        self.sock.sendall(str(len(data)).encode() + b":" + data)
        kind, seq, error, result = self.receive()
        if (kind, seq) != (1, self.sequence) or error:
            raise RuntimeError(f"{name}: {error}")
        return result

    def js(self, script):
        return self.call("WebDriver:ExecuteScript", script=script, args=[], newSandbox=True)["value"]

    def wait(self, predicate):
        deadline = time.monotonic() + 55
        while not self.js("return " + predicate):
            if time.monotonic() > deadline:
                raise RuntimeError(self.js("return document.body.innerText.slice(0,350)"))
            time.sleep(.15)

    def capture(self, name):
        # jump() changes the caption immediately. Render once even if Firefox
        # throttles animation frames while its window is in the background.
        self.js("""const page = window.wrappedJSObject || window;
          if (!document.querySelector('#guide').open && typeof page.render==='function') page.render();
        """)
        self.call("WebDriver:ExecuteAsyncScript", args=[], newSandbox=True, script="""
          const done=arguments[arguments.length-1];
          const timer=setTimeout(()=>done(true),500);
          requestAnimationFrame(()=>requestAnimationFrame(()=>{
            clearTimeout(timer);
            done(true);
          }));
        """)
        data = self.call("WebDriver:TakeScreenshot", full=False)["value"]
        png = base64.b64decode(data)
        if not png.startswith(b"\x89PNG") or len(png) < 12000:
            raise RuntimeError(f"Pusty obraz: {name}")
        (OUT / (name + ".png")).write_bytes(png)


# Loaded only into the disposable copy used for measurement.
WALK_BENCHMARK = """
window.measureWalk = function(){
  const route=[[-4.32,7.15],[-4.32,3.64],[-11.78,3.44]];
  const path=[];
  for(const [a,b] of [route[0],...route.slice(1),route[1],route[0]]){
    const from=path.at(-1) || route[0];
    const distance=Math.hypot(a-from[0],b-from[1]);
    const n=Math.ceil(distance/(3.1/60));
    for(let i=1;i<=n;i++)path.push([from[0]+(a-from[0])*i/n,from[1]+(b-from[1])*i/n]);
  }
  jump(0);
  [x,z]=route[0];y=0;yaw=0;pitch=0;
  render();
  return new Promise(resolve=>{
    let last,index=0,blocked=0;
    const intervals=[],movement=[];
    function next(now){
      if(last!==undefined)intervals.push(now-last);
      last=now;
      const [a,b]=path[index],start=performance.now();
      if(!(move(a,z)&&move(x,b)))blocked++;
      movement.push(performance.now()-start);
      swing(1/60);swingSides(1/60);render();
      if(++index<path.length)requestAnimationFrame(next);
      else {
        const sorted=intervals.slice().sort((a,b)=>a-b);
        const mean=items=>items.reduce((a,b)=>a+b,0)/items.length;
        resolve({width:innerWidth,height:innerHeight,frames:sorted.length,blocked,
          fps:1000/mean(sorted),p95_ms:sorted[Math.floor(sorted.length*.95)],
          movement_ms:mean(movement)});
      }
    }
    requestAnimationFrame(next);
  });
}
"""


def benchmark_walk(browser):
    data = browser.call("WebDriver:ExecuteAsyncScript", args=[], newSandbox=True, script="""
      const done=arguments[arguments.length-1],page=window.wrappedJSObject || window;
      page.measureWalk().then(result=>done(JSON.stringify(result)));
    """)["value"]
    result = json.loads(data)
    if result["blocked"]:
        raise RuntimeError(f"Trasa pomiarowa zablokowana w {result['blocked']} klatkach")
    print("Pomiar spaceru", json.dumps(result), flush=True)


def check(browser, page, stops, benchmark):
    caps = browser.call("WebDriver:NewSession", capabilities={})["capabilities"]
    print(caps["browserName"], caps["browserVersion"], flush=True)
    browser.call("WebDriver:Navigate", url="about:blank")
    gl = browser.js("""
      return ['webgl','webgl2'].map(kind=>{
        const g=document.createElement('canvas').getContext(kind);
        if(!g)return {kind,ok:false};
        const pixel=new Uint8Array(4);
        g.clearColor(1,0,0,1);g.clear(g.COLOR_BUFFER_BIT);
        g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,pixel);
        return {kind,ok:pixel.join()==='255,0,0,255',
                renderer:g.getParameter(g.RENDERER)};
      })
    """)
    print(gl, flush=True)
    browser.call("WebDriver:Navigate", url=page.as_uri())
    browser.wait("document.querySelector('#loading')?.hidden")
    mode = browser.js("""const c=document.querySelector('canvas');
      const g=c.getContext('webgl2');
      return g&&!g.isContextLost()?'WebGL 2':c.getContext('webgl')?'WebGL 1':'CPU'""")
    print("Spacer:", mode, flush=True)
    if benchmark:
        benchmark_walk(browser)
        browser.js("(window.wrappedJSObject || window).jump(0)")
    browser.capture("01-dziedziniec")
    browser.js("document.getElementById('go').click()")
    browser.wait("document.querySelector('#guide').open")
    for i, name in enumerate(["parter", "pietro", "poddasze"], 1):
        browser.js(f"document.querySelectorAll('#views button')[{i}].click()")
        browser.wait("document.querySelector('#scheme svg .spot')!==null")
        browser.capture("02-" + name)
    browser.js("document.querySelectorAll('#views button')[4].click()")
    browser.wait("document.querySelector('#scheme svg') && !document.querySelector('#scheme .spot') && document.querySelector('#planNote').textContent.startsWith('Poziom techniczny')")
    browser.capture("02-trzecie-pietro-techniczne")
    browser.js("document.querySelectorAll('#views button')[1].click();document.querySelector('#scheme [data-jump=\"2\"]').dispatchEvent(new MouseEvent('click'))")
    browser.wait("document.querySelector('#where').textContent==='Błękitna Laguna' && !document.querySelector('#guide').open")
    browser.capture("03-laguna")
    for number in stops:
        browser.js("document.getElementById('go').click()")
        selected = browser.js(f"""
          const button=Array.from(document.querySelectorAll('#list .entry'))
            .find(item=>Number(item.firstElementChild.textContent)==={number});
          if(!button)throw new Error('Nie ma miejsca {number} w menu');
          const name=button.childNodes[1].textContent;
          button.click();
          return name;
        """)
        browser.wait("!document.querySelector('#guide').open")
        print(number, selected, "→", browser.js("return document.querySelector('#where').textContent"))
        browser.capture(f"miejsce-{number:02d}")
    if mode != "WebGL 2" or not all(item["ok"] for item in gl):
        raise RuntimeError("Brak działającego WebGL 1/2 lub spacer uruchomił tryb awaryjny")
    print("OK", OUT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--miejsca", nargs="+", type=int, default=[], help="Numery z menu M")
    parser.add_argument("--pomiar", action="store_true", help="Pomiar klatek na stałej trasie")
    args = parser.parse_args()
    if any(n < 1 for n in args.miejsca):
        parser.error("Numeracja miejsc zaczyna się od 1")
    subprocess.run([sys.executable, str(ROOT / "build_pages.py")], check=True)
    OUT.mkdir(exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE, prefix="szkola-") as tmp:
        profile = Path(tmp)
        page = profile / "index.html"
        shutil.copyfile(ROOT / "dist/index.html", page)
        if args.pomiar:
            with page.open("a", encoding="utf-8") as f:
                f.write("<script>" + WALK_BENCHMARK + "</script>")
        with socket.socket() as reserve:
            reserve.bind(("127.0.0.1", 0))
            port = reserve.getsockname()[1]
        (profile / "user.js").write_text(f'user_pref("marionette.port", {port});\n'
            'user_pref("browser.shell.checkDefaultBrowser", false);\n'
            'user_pref("browser.aboutwelcome.enabled", false);\n')
        host = ["distrobox-host-exec"] if Path("/run/.containerenv").exists() else []
        proc = subprocess.Popen(host + ["flatpak", "run", "org.mozilla.firefox",
            "-no-remote", "-profile", str(profile), "-marionette", "about:blank"])
        try:
            for _ in range(150):
                if proc.poll() is not None:
                    raise RuntimeError("Firefox zakończył pracę przy starcie")
                try:
                    sock = socket.create_connection(("127.0.0.1", port), timeout=.5)
                    break
                except OSError:
                    time.sleep(.2)
            else:
                raise RuntimeError("Firefox nie uruchomił Marionette")
            with sock:
                sock.settimeout(90)
                browser = Marionette(sock)
                try:
                    check(browser, page, args.miejsca, args.pomiar)
                finally:
                    browser.call("Marionette:Quit", flags=["eForceQuit"])
        finally:
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.terminate()
                proc.wait(timeout=10)


if __name__ == "__main__":
    main()
