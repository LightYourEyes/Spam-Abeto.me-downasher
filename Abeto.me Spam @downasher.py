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

DISCORD = "https://discord.gg/ftXDZU9e8q"
SOLVER = "2captcha.com"
REINTENTOS = 8
ESPERA_TOKEN = 180
BUFFER_TOKENS = 12
PRODUCTORES = 6
SESION = 60

PERFILES = [
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36",
     '"Chromium";v="156", "Google Chrome";v="156", "Not_A Brand";v="24"', "?0", '"Windows"', "es-AR,es;q=0.9,en;q=0.8"),
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/155.0.0.0 Safari/537.36",
     '"Chromium";v="155", "Google Chrome";v="155", "Not_A Brand";v="24"', "?0", '"Windows"', "es-419,es;q=0.9,en-US;q=0.8,en;q=0.7"),
    ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36",
     '"Chromium";v="156", "Google Chrome";v="156", "Not_A Brand";v="24"', "?0", '"macOS"', "es-ES,es;q=0.9,en;q=0.8"),
    ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/19.2 Safari/605.1.15",
     "", "?0", '"macOS"', "es-AR,es;q=0.9"),
    ("Mozilla/5.0 (Linux; Android 15; SM-S921B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Mobile Safari/537.36",
     '"Chromium";v="156", "Google Chrome";v="156", "Not_A Brand";v="24"', "?1", '"Android"', "es-AR,es;q=0.9,en;q=0.8"),
    ("Mozilla/5.0 (iPhone; CPU iPhone OS 19_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/19.2 Mobile/15E148 Safari/604.1",
     "", "?1", '"iOS"', "es-419,es;q=0.9"),
    ("Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:160.0) Gecko/20100101 Firefox/160.0",
     "", "?0", '"Windows"', "es-AR,es;q=0.8,en-US;q=0.5,en;q=0.3"),
    ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 Safari/537.36",
     '"Chromium";v="154", "Google Chrome";v="154", "Not_A Brand";v="24"', "?0", '"Linux"', "es-MX,es;q=0.9,en;q=0.8"),
]

SITIOS = {
    "abeto.me": {
        "info": "/api/trees.php?code=%s",
        "regalo": "/api/gifts.php?code=%s",
        "claves": ("boxShape", "boxMaterial", "boxColor", "ribbonColor", "senderName"),
        "formas": ["cubo", "alta", "plana", "sombrerera"],
        "papeles": ["navideno", "gatitos", "patitas", "anime", "oscuro",
                    "aranas", "lunares", "brillante", "metalizado", "liso"],
        "colores": ["lacre", "pino", "tinta", "marfil", "dorado",
                    "rosa", "morado", "carbon", "celeste", "mostaza"],
        "monos": ["dorado", "plata", "rojo", "blanco", "negro", "rosa"],
        "nombre": 30,
        "mensaje": 1000,
        "captcha": False,
    },
    "abeto.app": {
        "info": "/api/trees/%s",
        "regalo": "/api/trees/%s/gifts",
        "claves": ("shape", "material", "color", "ribbon", "from"),
        "formas": ["cubo", "alta", "plana", "sombrerera"],
        "papeles": ["terciopelo", "ceramica", "laton", "holografico",
                    "estampado", "rayas", "escoces", "copos"],
        "colores": ["rojo", "lacre", "terracota", "rosado", "mostaza", "salvia",
                    "esmeralda", "pino", "cian", "celeste", "tinta", "lavanda",
                    "morado", "ciruela", "marfil", "carbon"],
        "monos": ["laton", "plata", "marfil", "rosado", "lacre", "pino", "carbon"],
        "nombre": 40,
        "mensaje": 400,
        "captcha": True,
    },
}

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

ASCII = [
    " █    ▄█   ▄▀   ▄  █    ▄▄▄▄▀ ▀▄    ▄ ████▄   ▄   █▄▄▄▄ ▄███▄ ▀▄    ▄ ▄███▄     ▄▄▄▄▄   ",
    "█    ██ ▄▀    █   █ ▀▀▀ █      █  █  █   █    █  █  ▄▀ █▀   ▀  █  █  █▀   ▀   █     ▀▄ ",
    "█    ██ █ ▀▄  ██▀▀█     █       ▀█   █   █ █   █ █▀▀▌  ██▄▄     ▀█   ██▄▄   ▄  ▀▀▀▀▄   ",
    "███▄ ▐█ █   █ █   █    █        █    ▀████ █   █ █  █  █▄   ▄▀  █    █▄   ▄▀ ▀▄▄▄▄▀    ",
    "    ▀ ▐  ███     █    ▀       ▄▀           █▄ ▄█   █   ▀███▀  ▄▀     ▀███▀             ",
    "                ▀                           ▀▀▀   ▀                                    ",
]

ANCHO = max(len(l) for l in ASCII)
TITULO = "spam abeto by @downasher"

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
PUERTA = 0.0
ULTIMO = [""]
CLAVE = [""]
SITEKEY = [""]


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


class Impresora(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.cola = []
        self.cv = threading.Condition()
        self.vivo = True

    def run(self):
        while True:
            with self.cv:
                while not self.cola:
                    if not self.vivo:
                        return
                    self.cv.wait(0.15)
                lote = self.cola[:400]
                del self.cola[:400]
            sys.stdout.write("\n".join(lote) + "\n")
            sys.stdout.flush()

    def mete(self, linea):
        with self.cv:
            self.cola.append(linea)
            self.cv.notify()

    def parar(self):
        with self.cv:
            self.vivo = False
            self.cv.notify()


class Limite:
    def __init__(self, tope, maximo):
        self.cv = threading.Condition()
        self.activos = 0
        self.tope = tope
        self.maximo = maximo

    def entrar(self):
        with self.cv:
            while self.activos >= self.tope:
                self.cv.wait(0.05)
            self.activos += 1

    def salir(self):
        with self.cv:
            self.activos -= 1
            self.cv.notify()

    def subir(self, cuanto=2):
        with self.cv:
            self.tope = min(self.maximo, self.tope + cuanto)
            self.cv.notify_all()

    def bajar(self, cuanto=4):
        with self.cv:
            self.tope = max(4, self.tope - cuanto)


class Tokens:
    def __init__(self, tope):
        self.cv = threading.Condition()
        self.lista = []
        self.tope = tope
        self.falla = ""
        self.vivo = True

    def toma(self):
        with self.cv:
            while not self.lista and self.vivo:
                self.cv.wait(0.2)
            if self.lista:
                return self.lista.pop(0)
            return self.falla or "err: sin token"

    def pon(self, token):
        with self.cv:
            if token.startswith("err"):
                self.falla = token
                return
            if len(self.lista) < self.tope:
                self.lista.append(token)
                self.cv.notify()

    def lleno(self):
        with self.cv:
            return len(self.lista) >= self.tope

    def parar(self):
        with self.cv:
            self.vivo = False
            self.cv.notify_all()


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


def saca_code(texto):
    texto = texto.strip().strip("\"'")
    m = re.search(r"/a/([^\s?#]+)", texto)
    if m:
        code = m.group(1).strip("/")
    else:
        trozos = texto.split()
        code = trozos[0].strip("/") if trozos else ""
    if not code:
        return None, ""
    host = "abeto.me" if len(code) > 6 else "abeto.app"
    m = re.search(r"abeto\.(me|app)", texto)
    if m:
        host = "abeto." + m.group(1)
    return host, code


def cerrojo(pausa):
    global PUERTA
    with CANDADO:
        PUERTA = max(PUERTA, time.time() + pausa)


def pasa_puerta():
    faltan = PUERTA - time.time()
    if faltan <= 0:
        return
    time.sleep(min(faltan, 0.5))


class Conn(http.client.HTTPSConnection):
    def connect(self):
        super().connect()
        try:
            self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        except Exception:
            pass


class Cliente:
    def __init__(self, host, code):
        self.host = host
        self.code = code
        self.perfil = random.choice(PERFILES)
        self.cookies = {}
        self.conn = None

    def cerrar(self):
        if self.conn is not None:
            try:
                self.conn.close()
            except Exception:
                pass
            self.conn = None

    def pedir(self, metodo, ruta, datos=None, navegar=False):
        agente, marca, movil, plataforma, idioma = self.perfil
        cab = {
            "accept-encoding": "gzip, deflate",
            "accept-language": idioma,
            "user-agent": agente,
            "priority": "u=1, i",
            "sec-fetch-site": "same-origin",
        }
        if navegar:
            cab["accept"] = "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
            cab["sec-fetch-dest"] = "document"
            cab["sec-fetch-mode"] = "navigate"
            cab["sec-fetch-user"] = "?1"
            cab["upgrade-insecure-requests"] = "1"
        else:
            cab["accept"] = "*/*"
            cab["sec-fetch-dest"] = "empty"
            cab["sec-fetch-mode"] = "cors"
            cab["referer"] = "https://" + self.host + "/a/" + self.code
            if metodo == "POST":
                cab["origin"] = "https://" + self.host
        if marca:
            cab["sec-ch-ua"] = marca
            cab["sec-ch-ua-mobile"] = movil
            cab["sec-ch-ua-platform"] = plataforma
        if self.cookies:
            cab["cookie"] = "; ".join("%s=%s" % par for par in self.cookies.items())
        cuerpo = None
        if datos is not None:
            cab["content-type"] = "application/json"
            cuerpo = json.dumps(datos, ensure_ascii=False).encode()
        for intento in (0, 1):
            try:
                if self.conn is None:
                    self.conn = Conn(self.host, 443, timeout=15)
                self.conn.request(metodo, ruta, body=cuerpo, headers=cab)
                r = self.conn.getresponse()
                for bruto in (r.msg.get_all("Set-Cookie") or []):
                    par = bruto.split(";", 1)[0]
                    if "=" in par:
                        nombre, valor = par.split("=", 1)
                        self.cookies[nombre.strip()] = valor.strip()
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

    def calienta(self):
        try:
            self.pedir("GET", "/a/" + urllib.parse.quote(self.code, safe=""), navegar=True)
        except Exception:
            self.cerrar()


def externo(ruta, campos):
    con = Conn(SOLVER, 443, timeout=30)
    cuerpo = urllib.parse.urlencode(campos).encode()
    try:
        con.request("POST", ruta, body=cuerpo,
                    headers={"content-type": "application/x-www-form-urlencoded",
                             "user-agent": PERFILES[0][0]})
        r = con.getresponse()
        return r.status, r.read().decode("utf-8", "replace")
    finally:
        con.close()


def descubre_sitekey(host, code):
    cli = Cliente(host, code)
    try:
        estado, texto, _ = cli.pedir("GET", "/a/" + urllib.parse.quote(code, safe=""), navegar=True)
    except Exception:
        return ""
    finally:
        cli.cerrar()
    if estado != 200:
        return ""
    patron = re.compile(r"\b(?:0x4[A-Za-z0-9]{20,}|[123]x0{10,}[A-Za-z0-9]{2,})\b")
    m = patron.search(texto)
    if m:
        return m.group(0)
    vistos = set()
    for ruta in re.findall(r"/_next/static/chunks/[A-Za-z0-9_\-\.]+\.js", texto):
        if ruta in vistos:
            continue
        vistos.add(ruta)
        cli = Cliente(host, code)
        try:
            estado, trozo, _ = cli.pedir("GET", ruta)
        except Exception:
            continue
        finally:
            cli.cerrar()
        m = patron.search(trozo)
        if m:
            return m.group(0)
    return ""


def pide_token(sitekey, pagina):
    clave = CLAVE[0]
    if not clave or not sitekey:
        return ""
    try:
        estado, texto = externo("/in.php", {
            "key": clave, "method": "turnstile", "sitekey": sitekey,
            "pageurl": pagina, "json": 1,
        })
        dato = json.loads(texto)
    except Exception as e:
        return "err: %s" % str(e)[:40]
    if dato.get("status") != 1:
        return "err: %s" % str(dato.get("request"))[:40]
    pid = dato.get("request")
    tope = time.time() + ESPERA_TOKEN
    while time.time() < tope:
        time.sleep(3)
        try:
            con = Conn(SOLVER, 443, timeout=30)
            con.request("GET", "/res.php?key=%s&action=get&id=%s&json=1" % (clave, pid))
            r = con.getresponse()
            dato = json.loads(r.read().decode("utf-8", "replace"))
            con.close()
        except Exception:
            continue
        if dato.get("status") == 1:
            return str(dato.get("request"))
        if str(dato.get("request")) not in ("CAPCHA_NOT_READY", "CAPTCHA_NOT_READY"):
            return "err: %s" % str(dato.get("request"))[:40]
    return "err: timeout"


def resumen(info):
    arbol = info.get("tree") or {}
    if "gifts" in info:
        return arbol.get("ownerName", "?"), len(info.get("gifts") or []), bool(info.get("unlocked"))
    return arbol.get("ownerName", "?"), int(arbol.get("giftsCount") or 0), False


def arbol_html(host, code):
    cli = Cliente(host, code)
    try:
        estado, texto, _ = cli.pedir("GET", "/a/" + urllib.parse.quote(code, safe=""), navegar=True)
    except Exception:
        return None
    finally:
        cli.cerrar()
    if estado != 200:
        return None
    plano = texto.replace('\\"', '"')
    m = re.search(r'"tree":\{[^{}]*\}', plano)
    if not m:
        return None
    try:
        arbol = json.loads(m.group(0)[7:])
    except Exception:
        return None
    regalos = []
    m = re.search(r'"gifts":\[[^\[\]]*\]', plano)
    if m:
        try:
            regalos = json.loads(m.group(0)[8:])
        except Exception:
            regalos = []
    return {"tree": arbol, "gifts": regalos}


def trae_arbol(host, code):
    cli = Cliente(host, code)
    estado = 0
    try:
        estado, texto, _ = cli.pedir("GET", SITIOS[host]["info"] % urllib.parse.quote(code, safe=""))
    except Exception:
        estado = 0
    finally:
        cli.cerrar()
    if estado == 200:
        try:
            info = json.loads(texto)
            if isinstance(info, dict) and "tree" in info:
                return 200, info
        except Exception:
            pass
    if host == "abeto.app":
        info = arbol_html(host, code)
        if info is not None:
            return 200, info
    return estado or 0, None


def busca(code, primero):
    for host in [primero] + [h for h in SITIOS if h != primero]:
        for intento in range(3):
            estado, info = trae_arbol(host, code)
            if info is not None:
                return host, info, 200
            if estado in (0, 429, 500, 502, 503, 504):
                time.sleep(min(0.8 * (intento + 1), 3))
                continue
            break
    return primero, None, estado


def detalle(estado, texto):
    try:
        cuerpo = json.loads(texto)
        if isinstance(cuerpo, dict) and cuerpo.get("error"):
            return str(cuerpo["error"])[:70]
    except Exception:
        pass
    return "HTTP %d %s" % (estado, " ".join(texto.split())[:60])


def manda_regalo(host, code, datos, cli):
    ruta = SITIOS[host]["regalo"] % urllib.parse.quote(code, safe="")
    ultimo = "?"
    for intento in range(REINTENTOS + 1):
        if intento:
            pasa_puerta()
        try:
            estado, texto, espera = cli.pedir("POST", ruta, datos)
        except Exception as e:
            cli.cerrar()
            ultimo = "red: %s" % str(e)[:50]
            time.sleep(min(0.15 * (intento + 1), 2))
            continue
        if estado in (200, 201):
            return True, "ok"
        ultimo = detalle(estado, texto)
        if estado in (429, 500, 502, 503, 504):
            pausa = 0.15 * (2 ** intento)
            if espera:
                try:
                    pausa = max(pausa, float(espera) * 0.4)
                except ValueError:
                    pass
            cerrojo(min(pausa, 4))
            continue
        if estado == 403 and intento < 2:
            time.sleep(0.3)
            continue
        return False, ultimo
    return False, ultimo


def pedir_arbol():
    while True:
        crudo = input(g(" pega la url del arbol ", "hielo") + c(">", "fuego") + " ").strip()
        primero, code = saca_code(crudo)
        if not code:
            print(c("  eso no es una url de abeto (abeto.me/a/xxxxxxxx)", "fuego"))
            continue
        print(c("  buscando...", "cian"), flush=True)
        host, info, estado = busca(code, primero)
        if info is None:
            print(c("  no encuentro ese arbol (HTTP %d)" % estado, "fuego"))
            continue
        duenio, cuantos, abierto = resumen(info)
        print("  arbol de " + g(duenio, "rosa") + g(" en ", "fuego") + c(host, "cian") +
              " | regalos: " + c(str(cuantos), "verde"))
        if abierto:
            print(" " + c("  ojo: el arbol ya se abrio, quiza no acepte mas regalos", "fuego"))
        return host, code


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
        lista = [n.strip()[:40] for n in crudo.split(",") if n.strip()]
        if lista:
            return lista
        print(c("  vacio, van random: ", "fuego") + c(", ".join(NOMBRES[:4]) + "...", "rosa"))


def pedir_mensaje():
    return input(g(" mensaje fijo (enter = random) ", "lima") + c(">", "fuego") + " ").strip()


def arma(sitio, nombres, bolsa, mensaje):
    if not bolsa:
        bolsa.extend(nombres)
        random.shuffle(bolsa)
    forma = random.choice(sitio["formas"])
    papel = random.choice(sitio["papeles"])
    color = random.choice(sitio["colores"])
    mono = random.choice(sitio["monos"])
    nombre = bolsa.pop()[:sitio["nombre"]]
    texto = (mensaje or random.choice(MENSAJES))[:sitio["mensaje"]]
    k1, k2, k3, k4, k5 = sitio["claves"]
    datos = {k1: forma, k2: papel, k3: color, k4: mono, k5: nombre, "message": texto}
    if sitio["captcha"]:
        datos["captcha"] = ""
        datos["lang"] = "es"
    else:
        datos["clientId"] = os.urandom(12).hex()
    return datos, (forma, papel, color, mono, nombre)


def main():
    pone_titulo()
    banner()
    print(" " + g(DISCORD, "cian"))
    threading.Thread(target=lambda: webbrowser.open(DISCORD), daemon=True).start()
    print()

    host, code = pedir_arbol()
    sitio = SITIOS[host]
    cola = None

    if sitio["captcha"]:
        print(" " + c("ese arbol pide captcha, sin clave no pasa ninguno", "fuego"))
        CLAVE[0] = input(g(" clave de 2captcha (enter = sin captcha) ", "cian") + c(">", "fuego") + " ").strip()
        if CLAVE[0]:
            print(c("  sacando sitekey...", "cian"), flush=True)
            SITEKEY[0] = descubre_sitekey(host, code)
            if SITEKEY[0]:
                print("  sitekey " + c(SITEKEY[0], "lima"))
                cola = Tokens(BUFFER_TOKENS)
            else:
                print(c("  no pude sacar el sitekey, el captcha va a fallar", "fuego"))

    total = pedir_cantidad()
    nombres = pedir_nombres()
    mensaje = pedir_mensaje()

    maximo = 64
    limite = Limite(16, maximo)

    print()
    print(" " + g("dale:", "fuego") + " " + c(str(total), "lima") + g(" regalos a ", "fuego") +
          c(host + "/a/" + code, "morado") + g(" hasta ", "fuego") + c(str(maximo), "cian") + g(" hilos", "fuego"))
    print(g("─" * ANCHO, "morado"))
    print()

    imp = Impresora()
    imp.start()

    pagina = "https://" + host + "/a/" + code
    cuenta = {"ok": 0, "mal": 0, "hechos": 0, "robot": 0}
    bolsa = []
    indice = {"n": 0}
    arranque = time.time()
    corte = {"ok": 0, "mal": 0}

    def siguiente():
        with CANDADO:
            if indice["n"] >= total:
                return None
            indice["n"] += 1
            return indice["n"]

    def productor():
        while cola.vivo:
            if cola.lleno():
                time.sleep(0.2)
                continue
            cola.pon(pide_token(SITEKEY[0], pagina))
            if cola.falla and not cola.lista:
                time.sleep(1)

    def laburante():
        cli = Cliente(host, code)
        cli.calienta()
        restantes = SESION
        try:
            while True:
                if siguiente() is None:
                    return
                limite.entrar()
                try:
                    if restantes <= 0:
                        cli.perfil = random.choice(PERFILES)
                        restantes = SESION
                    restantes -= 1
                    datos, vista = arma(sitio, nombres, bolsa, mensaje)
                    if cola is not None:
                        token = cola.toma()
                        if token.startswith("err"):
                            with CANDADO:
                                cuenta["mal"] += 1
                                cuenta["hechos"] += 1
                                hechos = cuenta["hechos"]
                                ULTIMO[0] = token
                            imp.mete("%s [%5d/%d] %s %s" % (barra(hechos, total), hechos, total,
                                                             c("XX", "fuego"), c("< " + token, "fuego")))
                            continue
                        datos["captcha"] = token
                    ok, motivo = manda_regalo(host, code, datos, cli)
                    if not ok:
                        restantes = 0
                        with CANDADO:
                            ULTIMO[0] = motivo
                    with CANDADO:
                        cuenta["ok" if ok else "mal"] += 1
                        cuenta["hechos"] += 1
                        if "robot" in motivo:
                            cuenta["robot"] += 1
                        hechos = cuenta["hechos"]
                    forma, papel, color, mono, nombre = vista
                    linea = "%s [%5d/%d] %s %s %s %s %s" % (
                        barra(hechos, total), hechos, total,
                        c("OK", "verde") if ok else c("XX", "fuego"),
                        g(forma.ljust(11), "hielo"),
                        g(papel.ljust(11), "verde"),
                        g(color, "fuego") + c("/", "fuego") + g(mono, "rosa"),
                        g(nombre, "lima"))
                    if not ok:
                        linea += " " + c("< " + motivo, "fuego")
                    imp.mete(linea)
                finally:
                    limite.salir()
        finally:
            cli.cerrar()

    def piloto():
        while indice["n"] < total:
            time.sleep(0.3)
            with CANDADO:
                oks = cuenta["ok"] - corte["ok"]
                males = cuenta["mal"] - corte["mal"]
                corte["ok"] = cuenta["ok"]
                corte["mal"] = cuenta["mal"]
            muestra = oks + males
            if muestra < 5:
                limite.subir(4)
                continue
            tasa = males / muestra
            if tasa < 0.05:
                limite.subir(6)
            elif tasa > 0.15:
                limite.bajar(8)

    if cola is not None:
        for _ in range(PRODUCTORES):
            threading.Thread(target=productor, daemon=True).start()

    hilos = [threading.Thread(target=laburante, daemon=True) for _ in range(maximo)]
    for h in hilos:
        h.start()
    threading.Thread(target=piloto, daemon=True).start()
    for h in hilos:
        h.join()

    if cola is not None:
        cola.parar()

    segundos = time.time() - arranque
    imp.parar()
    time.sleep(0.2)

    print()
    print(g("─" * ANCHO, "morado"))
    print(" " + g("listo:", "fuego") + " " + c(str(cuenta["ok"]), "verde") + g(" ok, ", "fuego") +
          c(str(cuenta["mal"]), "rosa") + g(" fallidos en ", "fuego") + c("%.1fs" % segundos, "cian") +
          g(" (", "fuego") + c("%.1f/s" % (cuenta["ok"] / segundos if segundos else 0), "lima") + g(")", "fuego"))
    if cuenta["mal"] and ULTIMO[0]:
        print(" " + g("ultimo error: ", "fuego") + c(ULTIMO[0], "rosa"))
    if cuenta["robot"] and not CLAVE[0]:
        print(" " + c("todos rebotaron por captcha: corre de nuevo con clave de 2captcha", "fuego"))

    time.sleep(1)
    estado, info = trae_arbol(host, code)
    if info is not None:
        print(" " + g("el arbol ahora tiene ", "verde") + c(str(resumen(info)[1]), "lima") + g(" regalos", "verde"))
    print(" " + g(host + "/a/" + code, "morado"))
    print(" " + g(DISCORD, "cian"))
    print()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n " + c("cortado a mano, chau", "fuego"))
        sys.exit(0)