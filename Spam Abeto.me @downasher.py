import base64
import ctypes
import gzip
import http.client
import json
import os
import random
import re
import socket
import sys
import threading
import time
import urllib.parse
import webbrowser
import zlib

HOST = "abeto.me"
DISCORD = "https://discord.gg/ftXDZU9e8q"
ARCHIVO_PROXIES = "proxies.txt"
REINTENTOS = 6
FALLOS_MAX = 2

FORMAS = ["cubo", "alta", "plana", "sombrerera"]
PAPELES = ["navideno", "gatitos", "patitas", "anime", "oscuro",
           "aranas", "lunares", "brillante", "metalizado", "liso"]
COLORES = ["lacre", "pino", "tinta", "marfil", "dorado",
           "rosa", "morado", "carbon", "celeste", "mostaza"]
MONOS = ["dorado", "plata", "rojo", "blanco", "negro", "rosa"]

NOMBRES = ["Anonimo", "Tu ex", "La suegra", "El primo", "Papa Noel",
           "Rudolph", "El Grinch", "Nadie", "El de la esquina"]

MENSAJES = [
    "Feliz Navidad, que tengas un anio hermoso.",
    "Te dejo un regalito, abrilo con carino.",
    "Felices fiestas, te quiero mucho.",
    "Un abrazo grande y que se cumpla todo.",
    "Esto es spam navidenio, pero con amor.",
    "No se que es, pero pesa. Abrila igual.",
    "Que el 25 te encuentre con la mesa llena.",
    "Regalo de parte del universo (y mio).",
    "Guardalo para despues, vale por un abrazo.",
    "Ho ho ho. Saludos cordiales.",
    "Te mereces esto y mucho mas.",
    "Un detalle chiquito para una persona enorme.",
    "Deja el arbol lindo que ya lo llene yo.",
    "Besos y bunuelos.",
    "Si no te gusta, devolvelo (no se puede).",
    "Conta los regalos: si, son todos para vos.",
]

AGENTES = [
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36", "?0", '"Windows"'),
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36", "?0", '"Windows"'),
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36 Edg/129.0.0.0", "?0", '"Windows"'),
    ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36", "?0", '"macOS"'),
    ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15", "?0", '"macOS"'),
    ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36", "?0", '"Linux"'),
    ("Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:132.0) Gecko/20100101 Firefox/132.0", "?0", '"Linux"'),
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:132.0) Gecko/20100101 Firefox/132.0", "?0", '"Windows"'),
    ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1", "?1", '"iOS"'),
    ("Mozilla/5.0 (iPhone; CPU iPhone OS 17_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Mobile/15E148 Safari/604.1", "?1", '"iOS"'),
    ("Mozilla/5.0 (Linux; Android 14; SM-S918B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36", "?1", '"Android"'),
    ("Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36", "?1", '"Android"'),
]

IDIOMAS = [
    "es-AR,es;q=0.9,en;q=0.8",
    "es-419,es;q=0.9,en-US;q=0.8,en;q=0.7",
    "es-ES,es;q=0.9,en;q=0.8",
    "en-US,en;q=0.9,es;q=0.8",
    "en-GB,en;q=0.9",
    "pt-BR,pt;q=0.9,en;q=0.8",
]

ASCII = [
    " █    ▄█   ▄▀   ▄  █    ▄▄▄▄▀ ▀▄    ▄ ████▄   ▄   █▄▄▄▄ ▄███▄ ▀▄    ▄ ▄███▄     ▄▄▄▄▄   ",
    "█    ██ ▄▀    █   █ ▀▀▀ █      █  █  █   █    █  █  ▄▀ █▀   ▀  █  █  █▀   ▀   █     ▀▄ ",
    "█    ██ █ ▀▄  ██▀▀█     █       ▀█   █   █ █   █ █▀▀▌  ██▄▄     ▀█   ██▄▄   ▄  ▀▀▀▀▄   ",
    "███▄ ▐█ █   █ █   █    █        █    ▀████ █   █ █  █  █▄   ▄▀  █    █▄   ▄▀ ▀▄▄▄▄▀    ",
    "    ▀ ▐  ███     █    ▀       ▄▀           █▄ ▄█   █   ▀███▀  ▄▀     ▀███▀             ",
    "                ▀                           ▀▀▀   ▀                                    ",
]

ANCHO = max(len(l) for l in ASCII)
TITULO = "spam abeto.me by @downasher"

PAL = {
    "morado": ((150, 40, 220), (235, 30, 45)),
    "fuego": ((255, 100, 0), (255, 220, 60)),
    "hielo": ((60, 210, 255), (150, 60, 255)),
    "verde": ((60, 230, 120), (200, 255, 90)),
    "rosa": ((255, 60, 160), (120, 60, 255)),
    "cian": ((0, 255, 220), (0, 140, 255)),
    "lima": ((190, 255, 0), (0, 255, 150)),
}

CANDADO = threading.Lock()
POOL = []
MUERTOS = {}
FALLOS = {}
PUERTA = 0.0


def _rgb(t, pal):
    a, b = PAL[pal]
    return int(a[0] + (b[0] - a[0]) * t), int(a[1] + (b[1] - a[1]) * t), int(a[2] + (b[2] - a[2]) * t)


def g(texto, pal="morado", ancho=None):
    ancho = ancho or max(len(texto), 1)
    out = []
    for i, ch in enumerate(texto):
        r, gg, b = _rgb(min(i / max(ancho - 1, 1), 1.0), pal)
        out.append("\033[38;2;%d;%d;%dm%s" % (r, gg, b, ch))
    return "".join(out) + "\033[0m"


def c(texto, pal="morado"):
    r, gg, b = PAL[pal][0]
    return "\033[38;2;%d;%d;%dm%s\033[0m" % (r, gg, b, texto)


def barra(hechos, total, ancho=22):
    lleno = int(ancho * hechos / total) if total else 0
    out = []
    for i in range(ancho):
        if i < lleno:
            r, gg, b = _rgb(i / max(ancho - 1, 1), "morado")
            out.append("\033[38;2;%d;%d;%dm█" % (r, gg, b))
        else:
            out.append("\033[38;2;60;60;78m░")
    return "".join(out) + "\033[0m"


def pone_titulo():
    if os.name == "nt":
        try:
            ctypes.windll.kernel32.SetConsoleTitleW(TITULO)
        except Exception:
            os.system("title " + TITULO)
    else:
        sys.stdout.write("\033]0;%s\007" % TITULO)
        sys.stdout.flush()


def banner():
    if os.name == "nt":
        os.system("")
    print()
    for linea in ASCII:
        print(g(linea))
    firma = "@downasher"
    print(g(" " * ((ANCHO - len(firma)) // 2) + firma, "rosa"))
    print()
    print(g(" " * max((ANCHO - len(TITULO)) // 2, 0) + TITULO, "fuego"))
    print(g("─" * ANCHO, "hielo"))
    print()


def lee_proxies():
    if not os.path.exists(ARCHIVO_PROXIES):
        return []
    salida = []
    with open(ARCHIVO_PROXIES, "r", encoding="utf-8", errors="ignore") as f:
        for linea in f:
            linea = linea.strip()
            if linea and not linea.startswith("#"):
                salida.append(linea)
    return salida


def parse_proxy(crudo):
    crudo = crudo.strip()
    esquema = "http"
    if "://" in crudo:
        esquema, crudo = crudo.split("://", 1)
    usuario = clave = None
    if "@" in crudo:
        cred, crudo = crudo.rsplit("@", 1)
        usuario, _, clave = cred.partition(":")
    if ":" not in crudo:
        return None
    host, puerto = crudo.rsplit(":", 1)
    try:
        puerto = int(puerto)
    except ValueError:
        return None
    return {"esquema": esquema.lower(), "host": host, "puerto": puerto,
            "usuario": usuario, "clave": clave}


def _leer(sock, n):
    buf = b""
    while len(buf) < n:
        trozo = sock.recv(n - len(buf))
        if not trozo:
            raise OSError("proxy cerro")
        buf += trozo
    return buf


class Conn(http.client.HTTPSConnection):
    def connect(self):
        super().connect()
        try:
            self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            pass


class ConnSocks(http.client.HTTPSConnection):
    def __init__(self, host, puerto, ph, pp, usuario, clave, timeout=12):
        super().__init__(host, puerto, timeout=timeout)
        self.ph, self.pp, self.usuario, self.clave = ph, pp, usuario, clave

    def connect(self):
        s = socket.create_connection((self.ph, self.pp), self.timeout)
        s.settimeout(self.timeout)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        s.sendall(b"\x05\x02\x00\x02" if self.usuario else b"\x05\x01\x00")
        r = _leer(s, 2)
        if r[0] != 5:
            raise OSError("socks handshake")
        if r[1] == 2:
            u = (self.usuario or "").encode()
            p = (self.clave or "").encode()
            s.sendall(b"\x01" + bytes([len(u)]) + u + bytes([len(p)]) + p)
            if _leer(s, 2)[1] != 0:
                raise OSError("socks auth")
        elif r[1] != 0:
            raise OSError("socks metodo")
        h = self.host.encode()
        s.sendall(b"\x05\x01\x00\x03" + bytes([len(h)]) + h + self.port.to_bytes(2, "big"))
        rep = _leer(s, 4)
        if rep[1] != 0:
            raise OSError("socks connect %d" % rep[1])
        if rep[3] == 1:
            _leer(s, 4)
        elif rep[3] == 3:
            _leer(s, _leer(s, 1)[0])
        elif rep[3] == 4:
            _leer(s, 16)
        _leer(s, 2)
        self.sock = self._context.wrap_socket(s, server_hostname=self.host)
        try:
            self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            pass


def saca_code(texto):
    texto = texto.strip()
    m = re.search(r"/a/([A-Za-z0-9_-]+)", texto)
    if m:
        return m.group(1).lower()
    if re.fullmatch(r"[A-Za-z0-9_-]{4,24}", texto):
        return texto.lower()
    return ""


def toma_proxy():
    with CANDADO:
        vivos = [p for p in POOL if p not in MUERTOS]
    if not vivos:
        return None
    return random.choice(vivos)


def anota_fallo(proxy):
    if not proxy:
        return
    with CANDADO:
        FALLOS[proxy] = FALLOS.get(proxy, 0) + 1
        if FALLOS[proxy] >= FALLOS_MAX:
            MUERTOS[proxy] = True


def cerrojo(pausa):
    global PUERTA
    with CANDADO:
        PUERTA = max(PUERTA, time.time() + pausa)


def pasa_puerta():
    while True:
        faltan = PUERTA - time.time()
        if faltan <= 0:
            return
        time.sleep(min(faltan, 0.5))


class Cliente:
    def __init__(self, code, proxy=None):
        self.code = code
        self.proxy = parse_proxy(proxy) if proxy else None
        self.conn = None

    def _c(self):
        if self.conn is not None:
            return self.conn
        p = self.proxy
        if p and p["esquema"].startswith("socks"):
            self.conn = ConnSocks(HOST, 443, p["host"], p["puerto"], p["usuario"], p["clave"])
        elif p:
            self.conn = Conn(p["host"], p["puerto"], timeout=12)
            cab = {}
            if p["usuario"]:
                par = ("%s:%s" % (p["usuario"], p["clave"] or "")).encode()
                cab["Proxy-Authorization"] = "Basic " + base64.b64encode(par).decode()
            self.conn.set_tunnel(HOST, 443, headers=cab)
        else:
            self.conn = Conn(HOST, 443, timeout=12)
        return self.conn

    def cerrar(self):
        if self.conn is not None:
            try:
                self.conn.close()
            except Exception:
                pass
            self.conn = None

    def pedir(self, metodo, ruta, datos=None):
        agente, movil, plataforma = random.choice(AGENTES)
        cab = [
            ("accept", "*/*"),
            ("accept-encoding", "gzip, deflate"),
            ("accept-language", random.choice(IDIOMAS)),
            ("content-type", "application/json"),
            ("dnt", "1"),
            ("origin", "https://abeto.me"),
            ("priority", "u=1, i"),
            ("referer", random.choice(["https://abeto.me/a/" + self.code, "https://abeto.me/"])),
            ("sec-fetch-dest", "empty"),
            ("sec-fetch-mode", "cors"),
            ("sec-fetch-site", "same-origin"),
            ("user-agent", agente),
        ]
        if "Chrome/" in agente or "Edg/" in agente:
            cab.append(("sec-ch-ua", '"Chromium";v="131", "Not_A Brand";v="24"'))
            cab.append(("sec-ch-ua-mobile", movil))
            cab.append(("sec-ch-ua-platform", plataforma))
        if datos is None:
            cab = [kv for kv in cab if kv[0] != "content-type"]
        random.shuffle(cab)
        cabeceras = dict(cab)
        cuerpo = json.dumps(datos, ensure_ascii=False).encode() if datos is not None else None
        for intento in (0, 1):
            try:
                con = self._c()
                con.request(metodo, ruta, body=cuerpo, headers=cabeceras)
                r = con.getresponse()
                texto = r.read()
                codif = (r.getheader("Content-Encoding") or "").lower()
                if "gzip" in codif:
                    texto = gzip.decompress(texto)
                elif "deflate" in codif:
                    try:
                        texto = zlib.decompress(texto)
                    except zlib.error:
                        texto = zlib.decompress(texto, -15)
                return r.status, texto.decode("utf-8", "replace"), r.getheader("Retry-After")
            except Exception:
                self.cerrar()
                if intento:
                    raise
        raise RuntimeError("sin conexion")


def trae_arbol(code, proxy=None):
    cli = Cliente(code, proxy)
    try:
        estado, texto, _ = cli.pedir("GET", "/api/trees.php?code=" + urllib.parse.quote(code))
        try:
            return estado, json.loads(texto)
        except Exception:
            return estado, {}
    except Exception:
        return 0, {}
    finally:
        cli.cerrar()


def manda_regalo(code, datos, cache):
    ruta = "/api/gifts.php?code=" + urllib.parse.quote(code)
    ultimo = "?"
    for intento in range(REINTENTOS + 1):
        pasa_puerta()
        proxy = toma_proxy()
        cli = cache.get(proxy)
        if cli is None:
            if len(cache) > 80:
                cache.clear()
            cli = Cliente(code, proxy)
            cache[proxy] = cli
        try:
            estado, texto, espera = cli.pedir("POST", ruta, datos)
        except Exception as e:
            anota_fallo(proxy)
            cache.pop(proxy, None)
            ultimo = "red: %s" % str(e)[:50]
            time.sleep(0.25 * (intento + 1))
            continue
        if estado == 200:
            return True, "ok"
        ultimo = "HTTP %d %s" % (estado, texto.strip()[:90])
        if estado in (429, 500, 502, 503, 504):
            anota_fallo(proxy)
            pausa = 0.6 * (2 ** intento)
            if espera:
                try:
                    pausa = max(pausa, float(espera))
                except ValueError:
                    pass
            cerrojo(min(pausa, 15))
            continue
        return False, ultimo
    return False, ultimo


def pedir_arbol():
    while True:
        crudo = input(g(" pega la url del arbol ", "hielo") + c(">", "fuego") + " ").strip()
        code = saca_code(crudo)
        if not code:
            print(c("  eso no es una url de abeto.me (abeto.me/a/xxxxxxxx)", "fuego"))
            continue
        estado, info = trae_arbol(code, toma_proxy())
        if estado != 200:
            print(c("  no encuentro ese arbol (HTTP %d)" % estado, "fuego"))
            continue
        duenio = info.get("tree", {}).get("ownerName", "?")
        print("  arbol de " + g(duenio, "rosa") + " | regalos: " +
              c(str(info.get("tree", {}).get("giftsCount", 0)), "verde"))
        return code


def pedir_cantidad():
    while True:
        crudo = input(g(" cuantos regalos ", "verde") + c(">", "fuego") + " ").strip().replace(".", "")
        if not crudo.isdigit() or int(crudo) < 1:
            print(c("  un numero mayor a 0", "fuego"))
            continue
        return int(crudo)


def pedir_nombres():
    while True:
        crudo = input(g(" nombres para TODOS (separados por coma) ", "rosa") + c(">", "fuego") + " ").strip()
        lista = [n.strip()[:30] for n in crudo.split(",") if n.strip()]
        if lista:
            return lista
        print(c("  vacio, van random: ", "fuego") + c(", ".join(NOMBRES[:4]) + "...", "rosa"))


def pedir_mensaje():
    return input(g(" mensaje fijo (enter = random) ", "lima") + c(">", "fuego") + " ").strip()[:1000]


def arma(nombres, bolsa, mensaje):
    if not bolsa:
        bolsa.extend(nombres)
        random.shuffle(bolsa)
    return {
        "boxShape": random.choice(FORMAS),
        "boxMaterial": random.choice(PAPELES),
        "boxColor": random.choice(COLORES),
        "ribbonColor": random.choice(MONOS),
        "senderName": bolsa.pop(),
        "message": mensaje or random.choice(MENSAJES),
        "clientId": os.urandom(12).hex(),
    }


def main():
    global POOL
    pone_titulo()
    banner()
    POOL = lee_proxies()
    print(" " + g(DISCORD, "cian"))
    threading.Thread(target=lambda: webbrowser.open(DISCORD), daemon=True).start()
    if POOL:
        print(" " + c(str(len(POOL)), "verde") + g(" proxies de ", "verde") + c(ARCHIVO_PROXIES, "lima"))
    else:
        print(" " + c("sin proxies", "fuego") + g(", va directo (pone lineas en ", "fuego") + c(ARCHIVO_PROXIES, "lima") + g(")", "fuego"))
    print(" " + c(str(len(AGENTES)), "cian") + g(" agentes rotando", "cian"))
    print()

    code = pedir_arbol()
    total = pedir_cantidad()
    nombres = pedir_nombres()
    mensaje = pedir_mensaje()

    workers = 48 if POOL else 24
    if len(POOL) < workers:
        workers = max(12, len(POOL))

    print()
    print(" " + g("dale:", "fuego") + " " + c(str(total), "lima") + g(" regalos a ", "fuego") +
          c(code, "morado") + g(" con ", "fuego") + c(str(workers), "cian") + g(" hilos", "fuego"))
    print(g("─" * ANCHO, "morado"))
    print()

    cuenta = {"ok": 0, "mal": 0, "hechos": 0}
    bolsa = []
    arranque = time.time()

    def laburante(cantidad):
        cache = {}
        try:
            for _ in range(cantidad):
                datos = arma(nombres, bolsa, mensaje)
                ok, detalle = manda_regalo(code, datos, cache)
                with CANDADO:
                    cuenta["ok" if ok else "mal"] += 1
                    cuenta["hechos"] += 1
                    hechos = cuenta["hechos"]
                linea = "%s [%5d/%d] %s %s %s %s %s" % (
                    barra(hechos, total), hechos, total,
                    c("OK", "verde") if ok else c("XX", "fuego"),
                    g(datos["boxShape"].ljust(11), "hielo"),
                    g(datos["boxMaterial"].ljust(11), "verde"),
                    g(datos["boxColor"], "fuego") + c("/", "fuego") + g(datos["ribbonColor"], "rosa"),
                    g(datos["senderName"], "lima"))
                if not ok:
                    linea += " " + c("< " + detalle, "fuego")
                print(linea, flush=True)
        finally:
            for cli in cache.values():
                cli.cerrar()

    reparto = total // workers
    sobra = total % workers
    hilos = []
    for i in range(workers):
        cantidad = reparto + (1 if i < sobra else 0)
        if cantidad:
            h = threading.Thread(target=laburante, args=(cantidad,), daemon=True)
            h.start()
            hilos.append(h)
    for h in hilos:
        h.join()

    segundos = time.time() - arranque
    print()
    print(g("─" * ANCHO, "morado"))
    print(" " + g("listo:", "fuego") + " " + c(str(cuenta["ok"]), "verde") + g(" ok, ", "fuego") +
          c(str(cuenta["mal"]), "rosa") + g(" fallidos en ", "fuego") + c("%.1fs" % segundos, "cian") +
          g(" (", "fuego") + c("%.1f/s" % (cuenta["ok"] / segundos if segundos else 0), "lima") + g(")", "fuego"))
    if MUERTOS:
        print(" " + c(str(len(MUERTOS)), "fuego") + g(" proxies muertos descartados", "fuego"))

    time.sleep(2)
    estado, info = trae_arbol(code, toma_proxy())
    if estado == 200:
        print(" " + g("el arbol ahora tiene ", "verde") + c(str(info.get("tree", {}).get("giftsCount", "?")), "lima") + g(" regalos", "verde"))
    print(" " + g("abeto.me/a/" + code, "morado"))
    print(" " + g(DISCORD, "cian"))
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n " + c("cortado a mano, chau", "fuego"))
        sys.exit(0)