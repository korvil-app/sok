#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
S.O.K. — CONTROLADOR UNIVERSAL KORVIL v1
Responsável principal: S.O.K. (Sistema Operacional KORVIL)
Executa dentro da Forja (PC/celular), Ômega executa comandos finais,
K-O.R cuida de câmeras/imagem/HDMI, K-ONVERSA de voz, K-B.D dos protocolos,
K-LONE de recriar o funcionamento de apps originais (sem plágio) e
Alfa guarda os perfis como fonte/backup.

O que ele faz de verdade (sem biblioteca obrigatória, só Python 3):
- Reconhecimento automático: rede Wi-Fi/cabo (ARP + ping local + SSDP/UPnP
  + mDNS se 'zeroconf' estiver instalado), Bluetooth LE (se 'bleak' estiver
  instalado) e dispositivos do sistema operacional: USB, pendrives, cartões
  de memória, discos, monitores/HDMI/placa de vídeo, áudio, rede, portas
  seriais (COM), impressoras, câmeras e demais PnP.
- Impressão digital por portas/serviços conhecidos (RTSP/ONVIF de câmera,
  HTTP de painel, impressora, MQTT, SSH, SMB, etc.) e classificação
  automática do tipo do aparelho.
- Cadastro salvo para sempre em dispositivos-salvos.json (nome que você der,
  MAC/IP/identificador). Se o IP mudar, reconhece pelo MAC.
- Controles reais genéricos: Wake-on-LAN (ligar PC/TV compatível), abrir
  painel web do aparelho, enviar comando HTTP/TCP/UDP que VOCÊ configurar
  para aquele aparelho (o protocolo certo de cada marca entra no perfil).

Limite honesto: nenhum programa controla "qualquer" aparelho só de olhar.
Controlar exige um caminho que o aparelho aceite: rede/API, Bluetooth
pareado, USB/serial com driver, infravermelho, HDMI-CEC, etc. Aparelho
fechado, sem rede e sem porta de dados, só entra pelo controle original,
por um emissor infravermelho ou por uma tomada inteligente. Este programa
encontra tudo que dá para encontrar e usa todos os caminhos abertos.

Uso:
  python controlador_universal.py            -> abre o painel local
  python controlador_universal.py --scan     -> escaneia e imprime JSON
  python controlador_universal.py --scan --rapido
"""
import argparse, concurrent.futures, hashlib, ipaddress, json, os, platform
import re, socket, subprocess, sys, threading, time, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parent
REGISTRO = BASE / "dispositivos-salvos.json"
PORTA_PAINEL = 8765

PORTAS_CONHECIDAS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 80: "Painel web HTTP", 443: "Painel web HTTPS",
    445: "SMB/arquivos", 502: "Modbus industrial", 554: "RTSP câmera/vídeo",
    631: "Impressora IPP", 1883: "MQTT casa inteligente", 3389: "Área de trabalho remota",
    5000: "UPnP/mídia", 5555: "ADB Android", 5900: "VNC tela remota",
    7000: "AirPlay", 8000: "Painel/serviço web", 8008: "Chromecast", 8009: "Chromecast",
    8080: "Painel web alternativo", 8096: "Jellyfin/mídia", 8443: "Painel HTTPS alternativo",
    8883: "MQTT seguro", 8899: "ONVIF/câmera", 9000: "Serviço web", 9100: "Impressora RAW",
    32400: "Plex/mídia", 34567: "DVR/câmera XMeye", 37777: "DVR/câmera Dahua",
    49152: "UPnP", 62078: "iPhone/iPad sincronização",
}

REGRAS_TIPO = [
    ("Bluetooth", ["bluetooth"]),
    ("Serial/COM", ["serial", "ttyusb", "ttyacm"]),
    ("USB", ["usb device", "aparelho usb"]),
    ("Câmera/DVR", ["camera", "câmera", "ipcam", "onvif", "rtsp", "dvr", "nvr", "xmeye", "hikvision", "dahua", "intelbras", "tris home"]),
    ("TV/Tela/HDMI", ["tv", "television", "smart tv", "chromecast", "airplay", "monitor", "display", "hdmi", "samsung", "lg electronics", "tcl", "philips"]),
    ("Impressora", ["printer", "impressora", "epson", "canon", "brother", "hewlett", "hp inc"]),
    ("Áudio/Caixa de som", ["speaker", "caixa de som", "audio", "sound", "headphone", "fone", "echo", "alexa", "google home", "sonos"]),
    ("Roteador/Rede", ["router", "roteador", "gateway", "access point", "tplink", "tp-link", "mikrotik", "ubiquiti", "netgear", "d-link", "huawei"]),
    ("Celular/Tablet", ["iphone", "ipad", "android", "galaxy", "xiaomi", "redmi", "motorola", "adb"]),
    ("Computador", ["pc", "notebook", "desktop", "windows", "linux", "macbook", "smb", "ssh", "rdp", "vnc"]),
    ("Casa inteligente", ["mqtt", "lamp", "lâmpada", "bulb", "smart plug", "tomada", "sonoff", "tuya", "zigbee", "sensor", "fechadura", "lock"]),
    ("Armazenamento", ["pendrive", "usb storage", "mass storage", "sd card", "cartão", "disk", "disco", "ssd", "hdd", "flash"]),
    ("Controle/Jogo", ["gamepad", "controller", "controle", "joystick", "xbox", "playstation", "dualshock", "dualsense"]),
    ("Eletrodoméstico", ["geladeira", "refrigerator", "lavadora", "washer", "ar-condicionado", "air conditioner", "forno", "oven", "micro-ondas", "microwave"]),
]

def agora():
    return time.strftime("%Y-%m-%d %H:%M:%S")

def rodar(cmd, timeout=20):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           encoding="utf-8", errors="ignore")
        return (r.stdout or "") + (r.stderr or "")
    except Exception:
        return ""

def classificar(texto, portas=None):
    t = (texto or "").lower()
    portas = portas or []
    if 554 in portas or 8899 in portas or 34567 in portas or 37777 in portas:
        return "Câmera/DVR"
    if 9100 in portas or 631 in portas:
        return "Impressora"
    if 8008 in portas or 8009 in portas or 7000 in portas:
        return "TV/Tela/HDMI"
    if 1883 in portas or 8883 in portas:
        return "Casa inteligente"
    if 5555 in portas or 62078 in portas:
        return "Celular/Tablet"
    for tipo, palavras in REGRAS_TIPO:
        if any(p in t for p in palavras):
            return tipo
    return "Aparelho detectado"

def controles_para(tipo, portas=None, tem_mac=False, tem_web=False):
    portas = portas or []
    c = []
    if tem_web or 80 in portas or 443 in portas or 8080 in portas:
        c.append("Abrir painel web original do aparelho")
    if 554 in portas:
        c.append("Vídeo RTSP (câmera) — abrir no painel K-O.R/VLC")
    if 8899 in portas:
        c.append("ONVIF: movimento, imagem e configurações da câmera")
    if tem_mac:
        c.append("Wake-on-LAN (ligar, se o aparelho aceitar)")
    c += ["Renomear e salvar para sempre", "Comando HTTP/TCP/UDP personalizado do perfil"]
    return c

def novo_aparelho(nome, origem, identificador="", ip="", mac="", detalhe="", portas=None):
    portas = sorted(set(portas or []))
    base = f"{origem}|{identificador or mac or ip or nome}".lower()
    tipo = classificar(f"{nome} {detalhe} {origem}", portas)
    return {
        "id": hashlib.sha1(base.encode()).hexdigest()[:16],
        "nome": nome or "Aparelho sem nome",
        "tipo": tipo, "origem": origem, "identificador": identificador,
        "ip": ip, "mac": mac.upper(), "detalhe": detalhe[:500],
        "portas": portas,
        "servicos": [PORTAS_CONHECIDAS[p] for p in portas if p in PORTAS_CONHECIDAS],
        "controles": controles_para(tipo, portas, bool(mac), bool(ip)),
        "visto_em": agora(), "online": True,
    }

# ---------- Sistema operacional: USB, HDMI, armazenamento, áudio, serial ----------
def escanear_sistema():
    aparelhos, sistema = [], platform.system()
    if sistema == "Windows":
        script = r"""
$ErrorActionPreference='SilentlyContinue'
function J($x){ if($null -eq $x){@()} elseif($x -is [array]){$x} else {@($x)} }
[pscustomobject]@{
 pnp = J (Get-PnpDevice -PresentOnly | Select-Object FriendlyName,Class,InstanceId,Status)
 discos = J (Get-Disk | Select-Object FriendlyName,BusType,SerialNumber,Size,HealthStatus)
 volumes = J (Get-Volume | Where-Object DriveLetter | Select-Object DriveLetter,FileSystemLabel,FileSystem,Size,SizeRemaining,DriveType)
 video = J (Get-CimInstance Win32_VideoController | Select-Object Name,AdapterRAM,VideoModeDescription,PNPDeviceID)
 monitores = J (Get-CimInstance -Namespace root\wmi WmiMonitorID | ForEach-Object {
   [pscustomobject]@{ Nome=($_.UserFriendlyName | Where-Object {$_} | ForEach-Object {[char]$_}) -join '';
                      Serie=($_.SerialNumberID | Where-Object {$_} | ForEach-Object {[char]$_}) -join '' } })
 audio = J (Get-CimInstance Win32_SoundDevice | Select-Object Name,PNPDeviceID,Status)
 rede = J (Get-NetAdapter | Select-Object Name,InterfaceDescription,MacAddress,Status,LinkSpeed)
 seriais = J ([System.IO.Ports.SerialPort]::GetPortNames())
} | ConvertTo-Json -Depth 5 -Compress
"""
        saida = rodar(["powershell", "-NoProfile", "-Command", script], 60)
        try:
            d = json.loads(saida[saida.index("{"):])
        except Exception:
            d = {}
        for x in d.get("pnp", []):
            nome = x.get("FriendlyName") or "Dispositivo PnP"
            aparelhos.append(novo_aparelho(nome, f"Windows/{x.get('Class') or 'PnP'}",
                                           x.get("InstanceId", ""), detalhe=f"Status: {x.get('Status','')}"))
        for x in d.get("discos", []):
            aparelhos.append(novo_aparelho(x.get("FriendlyName") or "Disco", f"Armazenamento/{x.get('BusType','')}",
                                           str(x.get("SerialNumber") or ""), detalhe=f"Tamanho: {x.get('Size','')} bytes · Saúde: {x.get('HealthStatus','')}"))
        for x in d.get("volumes", []):
            aparelhos.append(novo_aparelho(f"{x.get('DriveLetter')}: {x.get('FileSystemLabel') or ''}".strip(),
                                           "Pendrive/cartão/volume", str(x.get("DriveLetter") or ""),
                                           detalhe=f"{x.get('DriveType','')} · {x.get('FileSystem','')} · livre {x.get('SizeRemaining','')} de {x.get('Size','')} bytes"))
        for x in d.get("video", []):
            aparelhos.append(novo_aparelho(x.get("Name") or "Placa de vídeo", "Vídeo/HDMI",
                                           x.get("PNPDeviceID", ""), detalhe=str(x.get("VideoModeDescription") or "")))
        for x in d.get("monitores", []):
            aparelhos.append(novo_aparelho(x.get("Nome") or "Monitor/TV HDMI", "Monitor/HDMI",
                                           x.get("Serie", ""), detalhe="Tela ligada por HDMI/DisplayPort (EDID)"))
        for x in d.get("audio", []):
            aparelhos.append(novo_aparelho(x.get("Name") or "Áudio", "Áudio", x.get("PNPDeviceID", "")))
        for x in d.get("rede", []):
            aparelhos.append(novo_aparelho(x.get("InterfaceDescription") or x.get("Name") or "Rede",
                                           "Adaptador de rede", x.get("Name", ""), mac=x.get("MacAddress", ""),
                                           detalhe=f"{x.get('Status','')} · {x.get('LinkSpeed','')}"))
        for porta in d.get("seriais", []):
            aparelhos.append(novo_aparelho(f"Porta serial {porta}", "Serial/COM", porta,
                                           detalhe="Arduino, módulo, impressora serial, etc."))
    elif sistema == "Linux":
        comandos = [
            ("USB", ["lsusb"]), ("PCI/HDMI/áudio/rede", ["lspci"]),
            ("Armazenamento", ["lsblk", "-o", "NAME,SIZE,TYPE,MOUNTPOINT,MODEL,TRAN"]),
            ("Telas/HDMI", ["sh", "-c", "xrandr --query 2>/dev/null | grep -E ' connected|disconnected'"]),
            ("Áudio", ["sh", "-c", "aplay -l 2>/dev/null; arecord -l 2>/dev/null"]),
            ("Bluetooth pareado", ["sh", "-c", "bluetoothctl devices 2>/dev/null"]),
            ("Serial", ["sh", "-c", "ls /dev/ttyUSB* /dev/ttyACM* /dev/ttyS* 2>/dev/null"]),
        ]
        for origem, cmd in comandos:
            for linha in rodar(cmd, 15).splitlines():
                linha = linha.strip()
                if linha and not linha.startswith("NAME "):
                    aparelhos.append(novo_aparelho(linha[:90], origem, linha, detalhe=linha))
    elif sistema == "Darwin":
        for tipo in ["SPUSBDataType", "SPDisplaysDataType", "SPAudioDataType",
                     "SPBluetoothDataType", "SPStorageDataType", "SPNetworkDataType"]:
            saida = rodar(["system_profiler", tipo, "-json"], 30)
            try:
                dados = json.loads(saida)
                texto = json.dumps(dados, ensure_ascii=False)
                for nome in re.findall(r'"_name"\s*:\s*"([^"]+)"', texto)[:60]:
                    aparelhos.append(novo_aparelho(nome, f"macOS/{tipo}", nome))
            except Exception:
                pass
    return aparelhos

# ---------- Rede local: ARP, ping, SSDP/UPnP, mDNS, portas ----------
def ips_locais():
    ips = set()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80)); ips.add(s.getsockname()[0]); s.close()
    except Exception:
        pass
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ips.add(info[4][0])
    except Exception:
        pass
    return [i for i in ips if not i.startswith("127.")]

def tabela_arp():
    mapa = {}
    for linha in rodar(["arp", "-a"], 10).splitlines():
        ip = re.search(r"(\d+\.\d+\.\d+\.\d+)", linha)
        mac = re.search(r"([0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}", linha)
        if ip and mac:
            mapa[ip.group(1)] = mac.group(0).replace("-", ":").upper()
    return mapa

def ping(ip):
    cmd = (["ping", "-n", "1", "-w", "250", ip] if platform.system() == "Windows"
           else ["ping", "-c", "1", "-W", "1", ip])
    return subprocess.run(cmd, capture_output=True).returncode == 0

def varrer_rede(rapido=False):
    vivos = {}
    for meu_ip in ips_locais():
        try:
            rede = ipaddress.ip_network(meu_ip + "/24", strict=False)
        except Exception:
            continue
        alvos = [str(h) for h in rede.hosts()]
        if not rapido:
            with concurrent.futures.ThreadPoolExecutor(max_workers=64) as ex:
                for ip, ok in zip(alvos, ex.map(ping, alvos)):
                    if ok:
                        vivos[ip] = ""
        vivos[meu_ip] = vivos.get(meu_ip, "")
    for ip, mac in tabela_arp().items():
        vivos[ip] = mac
    return vivos

def ssdp():
    achados = {}
    msg = ("M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\n"
           'MAN: "ssdp:discover"\r\nMX: 2\r\nST: ssdp:all\r\n\r\n').encode()
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(3)
        s.sendto(msg, ("239.255.255.250", 1900))
        fim = time.time() + 3
        while time.time() < fim:
            try:
                dados, end = s.recvfrom(8192)
            except socket.timeout:
                break
            texto = dados.decode(errors="ignore")
            campos = dict(re.findall(r"^([^:]+):\s*(.+)$", texto, re.M))
            achados[end[0]] = campos
        s.close()
    except Exception:
        pass
    return achados

def mdns():
    achados = []
    try:
        from zeroconf import ServiceBrowser, Zeroconf
    except Exception:
        return achados
    servicos = ["_http._tcp.local.", "_https._tcp.local.", "_rtsp._tcp.local.",
                "_onvif._tcp.local.", "_ipp._tcp.local.", "_printer._tcp.local.",
                "_googlecast._tcp.local.", "_airplay._tcp.local.", "_mqtt._tcp.local.",
                "_ssh._tcp.local.", "_smb._tcp.local.", "_spotify-connect._tcp.local."]
    class Ouvinte:
        def add_service(self, zc, tipo, nome):
            try:
                info = zc.get_service_info(tipo, nome, timeout=1500)
                if info:
                    ips = [socket.inet_ntoa(a) for a in info.addresses] if info.addresses else [""]
                    achados.append({"nome": nome, "tipo": tipo, "ip": ips[0], "porta": info.port})
            except Exception:
                pass
        def remove_service(self, *a): pass
        def update_service(self, *a): pass
    try:
        zc = Zeroconf()
        for s in servicos:
            ServiceBrowser(zc, s, Ouvinte())
        time.sleep(4); zc.close()
    except Exception:
        pass
    return achados

def portas_abertas(ip):
    def testar(porta):
        try:
            with socket.create_connection((ip, porta), timeout=0.35):
                return porta
        except Exception:
            return None
    with concurrent.futures.ThreadPoolExecutor(max_workers=32) as ex:
        return [p for p in ex.map(testar, PORTAS_CONHECIDAS) if p]

def nome_rede(ip):
    try:
        return socket.gethostbyaddr(ip)[0]
    except Exception:
        return ""

def escanear_rede(rapido=False):
    vivos = varrer_rede(rapido)
    upnp = ssdp()
    for ip in upnp:
        vivos.setdefault(ip, "")
    aparelhos = []
    for ip, mac in sorted(vivos.items()):
        portas = [] if rapido else portas_abertas(ip)
        info = upnp.get(ip, {})
        nome = nome_rede(ip) or info.get("SERVER", "") or f"Aparelho {ip}"
        detalhe = " · ".join(v for k, v in info.items() if k.upper() in ("SERVER", "ST", "LOCATION", "USN"))
        aparelhos.append(novo_aparelho(nome, "Rede Wi-Fi/cabo", mac or ip, ip=ip, mac=mac,
                                       detalhe=detalhe, portas=portas))
    for m in mdns():
        aparelhos.append(novo_aparelho(m["nome"], "Rede/mDNS", m["nome"], ip=m["ip"],
                                       detalhe=m["tipo"], portas=[m["porta"]] if m.get("porta") else []))
    return aparelhos

# ---------- Bluetooth LE (opcional: pip install bleak) ----------
def escanear_bluetooth():
    try:
        import asyncio
        from bleak import BleakScanner
    except Exception:
        return [], "Bluetooth LE pela ponte: instale 'bleak' (pip install bleak) ou use o botão Bluetooth do painel no Chrome."
    async def buscar():
        return await BleakScanner.discover(timeout=6.0)
    try:
        encontrados = asyncio.run(buscar())
    except Exception as e:
        return [], f"Bluetooth não respondeu: {e}"
    return [novo_aparelho(d.name or "Bluetooth sem nome", "Bluetooth LE", d.address,
                          mac=d.address, detalhe=f"Sinal: {getattr(d, 'rssi', '')} dBm")
            for d in encontrados], ""

# ---------- Registro salvo para sempre ----------
def carregar_registro():
    try:
        return json.loads(REGISTRO.read_text(encoding="utf-8"))
    except Exception:
        return {}

def salvar_registro(reg):
    REGISTRO.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")

def mesclar(aparelhos):
    reg = carregar_registro()
    vistos = set()
    for a in aparelhos:
        chave = a["mac"] or a["identificador"] or a["id"]
        antigo = reg.get(chave, {})
        if antigo.get("nome_personalizado"):
            a["nome"] = antigo["nome_personalizado"]
        a["nome_personalizado"] = antigo.get("nome_personalizado", "")
        a["comandos"] = antigo.get("comandos", [])
        reg[chave] = {**antigo, **a, "nome_personalizado": a["nome_personalizado"],
                      "comandos": a["comandos"], "primeiro_visto": antigo.get("primeiro_visto", agora())}
        vistos.add(chave)
    for chave, a in reg.items():
        if chave not in vistos:
            a["online"] = False
    salvar_registro(reg)
    return sorted(reg.values(), key=lambda x: (not x.get("online"), x.get("tipo", ""), x.get("nome", "")))

def escanear_tudo(rapido=False):
    avisos = []
    aparelhos = []
    aparelhos += escanear_sistema()
    aparelhos += escanear_rede(rapido)
    bt, aviso = escanear_bluetooth()
    aparelhos += bt
    if aviso:
        avisos.append(aviso)
    # remove duplicados exatos mantendo o mais completo
    unicos = {}
    for a in aparelhos:
        chave = (a["origem"], a["identificador"] or a["nome"])
        if chave not in unicos or len(a["portas"]) > len(unicos[chave]["portas"]):
            unicos[chave] = a
    return {"ok": True, "quando": agora(), "avisos": avisos,
            "aparelhos": mesclar(list(unicos.values()))}

# ---------- Controles genéricos reais ----------
def wake_on_lan(mac):
    limpo = re.sub(r"[^0-9a-fA-F]", "", mac or "")
    if len(limpo) != 12:
        return {"ok": False, "erro": "MAC inválido para Wake-on-LAN."}
    pacote = b"\xff" * 6 + bytes.fromhex(limpo) * 16
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    s.sendto(pacote, ("255.255.255.255", 9)); s.close()
    return {"ok": True, "resultado": "Pacote Wake-on-LAN enviado. Se o aparelho aceita, ele liga em segundos."}

def comando_http(url, metodo="GET", corpo=""):
    req = urllib.request.Request(url, method=metodo,
                                 data=corpo.encode() if corpo else None)
    with urllib.request.urlopen(req, timeout=8) as r:
        return {"ok": True, "resultado": f"HTTP {r.status}: " + r.read(500).decode(errors="ignore")}

def comando_tcp_udp(ip, porta, texto, udp=False):
    dados = texto.encode()
    if udp:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.settimeout(4)
        s.sendto(dados, (ip, int(porta)))
        try:
            resp = s.recvfrom(2048)[0].decode(errors="ignore")
        except Exception:
            resp = "(sem resposta — normal em UDP)"
        s.close()
    else:
        with socket.create_connection((ip, int(porta)), timeout=5) as s:
            s.sendall(dados); s.settimeout(3)
            try:
                resp = s.recv(2048).decode(errors="ignore")
            except Exception:
                resp = "(sem resposta)"
    return {"ok": True, "resultado": resp}

PAINEL_HTML = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>S.O.K. — Controlador Universal KORVIL</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
:root{--bg:#05010f;--roxo:#7b2fff;--azul:#00c8ff;--texto:#eef2ff;--muted:#9aa7d4;--card:rgba(20,12,45,.88);--borda:rgba(123,47,255,.45)}
body{background:radial-gradient(900px 500px at 80% -10%,rgba(0,200,255,.18),transparent),radial-gradient(800px 500px at 0% 110%,rgba(123,47,255,.25),transparent),var(--bg);color:var(--texto);font-family:system-ui,Segoe UI,Roboto,Arial,sans-serif;min-height:100dvh;padding:16px}
header,main,footer{max-width:1200px;margin:0 auto}header{margin-bottom:12px}
h1{font-size:clamp(20px,4vw,32px)}h1 .raio{color:var(--azul);text-shadow:0 0 14px var(--azul)}
.sub{color:var(--muted);font-size:14px;line-height:1.5;margin-top:5px;max-width:820px}
.acoes,.filtros{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}
button{background:linear-gradient(135deg,var(--roxo),#3b0f8f);color:#fff;border:1px solid var(--borda);border-radius:12px;padding:11px 14px;font-size:14px;font-weight:600;cursor:pointer}
button:hover{filter:brightness(1.2)}button.sec{background:rgba(0,200,255,.12);border-color:rgba(0,200,255,.5)}
#status{background:var(--card);border:1px solid var(--borda);border-radius:14px;padding:12px 14px;font-size:14px;line-height:1.55;white-space:pre-wrap;word-break:break-word}
.filtros button{padding:7px 12px;font-size:13px;border-radius:999px;background:rgba(255,255,255,.06)}
.filtros button.ativo{background:linear-gradient(135deg,var(--azul),var(--roxo))}
#lista{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px;padding-bottom:26px}
.card{background:var(--card);border:1px solid var(--borda);border-radius:16px;padding:14px;box-shadow:0 0 24px rgba(123,47,255,.15)}
.tipo{font-size:11px;text-transform:uppercase;letter-spacing:1.2px;color:var(--azul)}
.card h3{font-size:17px;margin:5px 0;word-break:break-word}
.card p{font-size:13px;color:var(--muted);line-height:1.55;word-break:break-word}
.online{color:#3dff8e}.offline{color:#ff7b7b}
.botoes{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}.botoes button{padding:7px 10px;font-size:12.5px}
video{width:100%;max-width:520px;border-radius:14px;border:1px solid var(--borda);margin-top:12px;display:none}
footer{color:var(--muted);font-size:12.5px;line-height:1.65;padding-bottom:24px}
</style></head><body>
<header><h1><span class="raio">⚡</span> S.O.K. — Controlador Universal</h1>
<p class="sub">Responsável: <b>S.O.K.</b> (Sistema Operacional KORVIL), rodando na <b>Forja</b> (PC e celular).
Reconhece automaticamente aparelhos por Wi-Fi/cabo, Bluetooth, USB, serial, HID, HDMI/telas, pendrives e cartões.
Ômega executa os comandos, K-O.R cuida de câmeras/imagem, K-ONVERSA da voz, K-B.D dos protocolos e Alfa guarda os perfis.</p>
<div class="acoes"><button class="sec" id="btnBaixar">⬇ Baixar este painel</button>
<button class="sec" id="btnCopiar">⧉ Copiar código completo</button></div></header>
<main>
<div class="acoes">
<button id="btnTudo">🔎 Escanear tudo (ponte no PC/notebook)</button>
<button class="sec" id="btnBluetooth">Bluetooth</button>
<button class="sec" id="btnUsb">USB</button>
<button class="sec" id="btnSerial">Serial / COM / Arduino</button>
<button class="sec" id="btnHid">HID (controle/teclado especial)</button>
<button class="sec" id="btnGamepad">Controle de jogo</button>
<button class="sec" id="btnCamera">Câmera e microfone</button>
<button class="sec" id="btnArquivos">Pendrive / cartão de memória</button>
<button class="sec" id="btnNfc">NFC</button></div>
<div id="status">Pronto. Toque em “Escanear tudo” para o S.O.K. reconhecer rede, USB, HDMI, pendrives, cartões, áudio, serial e Bluetooth.
Os botões Bluetooth/USB/Serial/HID conectam direto pelo navegador (Chrome), sempre com a sua permissão.</div>
<video id="video" autoplay playsinline muted></video>
<div class="filtros" id="filtros"></div><section id="lista"></section></main>
<footer>Verdade sem enfeite: controlar de verdade exige um caminho que o aparelho aceite — rede/API, Bluetooth pareado,
USB/serial com driver, infravermelho ou HDMI-CEC. HDMI sozinho é imagem/som (e CEC em TV compatível); pendrive/cartão é
armazenamento de arquivos. Aparelho fechado, sem rede e sem porta de dados, só entra por emissor infravermelho,
tomada inteligente ou o controle original. Este painel encontra tudo que dá para encontrar e usa todos os caminhos abertos.</footer>
<script>
const $=s=>document.querySelector(s),statusEl=$('#status'),listaEl=$('#lista'),filtrosEl=$('#filtros');
let aparelhos=JSON.parse(localStorage.getItem('sok-controlador-aparelhos')||'[]'),filtro='Todos';
const PONTE=location.protocol.startsWith('http')?location.origin:'http://127.0.0.1:8765';
const dizer=t=>statusEl.textContent=t;
const salvar=()=>localStorage.setItem('sok-controlador-aparelhos',JSON.stringify(aparelhos));
const chave=a=>a.mac||a.identificador||a.id||a.nome;
function adicionar(novos){for(const n of novos){const i=aparelhos.findIndex(a=>chave(a)===chave(n));
 if(i>=0)aparelhos[i]={...aparelhos[i],...n,nome_personalizado:aparelhos[i].nome_personalizado||n.nome_personalizado};
 else aparelhos.push(n);}salvar();desenhar();}
function desenhar(){
 const tipos=['Todos',...new Set(aparelhos.map(a=>a.tipo||'Aparelho detectado'))];filtrosEl.innerHTML='';
 for(const t of tipos){const b=document.createElement('button');b.textContent=t;if(t===filtro)b.className='ativo';
  b.onclick=()=>{filtro=t;desenhar();};filtrosEl.appendChild(b);}
 listaEl.innerHTML='';const vis=aparelhos.filter(a=>filtro==='Todos'||a.tipo===filtro);
 if(!vis.length){listaEl.innerHTML='<p style="color:var(--muted)">Nenhum aparelho ainda. Escaneie para o S.O.K. reconhecer.</p>';return;}
 for(const a of vis){const card=document.createElement('article');card.className='card';const nome=a.nome_personalizado||a.nome;
  card.innerHTML='<div class="tipo"></div><h3></h3><p class="linha1"></p><p class="det"></p><p class="ctrl"></p><div class="botoes"></div>';
  card.querySelector('.tipo').textContent=(a.tipo||'Aparelho')+' · '+(a.origem||'');
  card.querySelector('h3').textContent=nome;
  card.querySelector('.linha1').innerHTML='<span class="'+(a.online===false?'offline':'online')+'">'+(a.online===false?'● offline (salvo)':'● online')+'</span>'
   +(a.ip?' · IP '+a.ip:'')+(a.mac?' · MAC '+a.mac:'')
   +(a.servicos&&a.servicos.length?'<br>Serviços: '+a.servicos.join(', '):'')
   +(a.portas&&a.portas.length?'<br>Portas abertas: '+a.portas.join(', '):'');
  card.querySelector('.det').textContent=a.detalhe||'';
  card.querySelector('.ctrl').textContent=a.controles&&a.controles.length?'Controles: '+a.controles.join(' · '):'';
  const botoes=card.querySelector('.botoes');
  const botao=(r,fn)=>{const b=document.createElement('button');b.textContent=r;b.onclick=fn;botoes.appendChild(b);};
  if(a.ip)botao('Abrir painel do aparelho',()=>window.open('http://'+a.ip,'_blank'));
  if(a.ip&&(a.portas||[]).includes(554))botao('Copiar vídeo RTSP',async()=>{await navigator.clipboard.writeText('rtsp://'+a.ip+':554/');
   dizer('Link RTSP copiado: rtsp://'+a.ip+':554/ (o caminho exato depende da marca; o K-O.R confirma no perfil da câmera).');});
  if(a.mac)botao('Ligar (Wake-on-LAN)',()=>controle({acao:'wol',mac:a.mac}));
  botao('Renomear e salvar',async()=>{const novo=prompt('Nome deste aparelho (ex.: ENTRADA, VARANDA, TV da sala):',nome);if(!novo)return;
   a.nome_personalizado=novo.trim();salvar();desenhar();
   try{await fetch(PONTE+'/api/renomear',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({chave:chave(a),nome:a.nome_personalizado})});}catch(e){}
   dizer('Salvo para sempre: '+a.nome_personalizado);});
  if(a.ip)botao('Comando personalizado',()=>{const url=prompt('URL de comando HTTP deste aparelho (do perfil/manual dele):','http://'+a.ip+'/');
   if(url)controle({acao:'http',url});});
  listaEl.appendChild(card);}}
async function controle(corpo){try{const r=await fetch(PONTE+'/api/controle',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(corpo)});
 const d=await r.json();dizer(d.ok?'Feito: '+d.resultado:'Não deu: '+d.erro);}
 catch(e){dizer('A ponte não está ligada. Rode INICIAR-CONTROLADOR no PC/notebook da mesma rede.');}}
$('#btnTudo').onclick=async()=>{dizer('S.O.K. escaneando rede Wi-Fi/cabo, USB, HDMI/telas, pendrives, cartões, áudio, serial e Bluetooth… pode levar até 1 minuto.');
 try{const r=await fetch(PONTE+'/api/escanear',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});
  const d=await r.json();if(!d.ok)throw new Error(d.erro||'falhou');
  aparelhos=[];adicionar(d.aparelhos);
  dizer('Reconhecimento pronto: '+d.aparelhos.filter(a=>a.online).length+' online, '+d.aparelhos.length+' salvos no total ('+d.quando+').'
   +(d.avisos&&d.avisos.length?'\n'+d.avisos.join('\n'):''));}
 catch(e){dizer('Não achei a ponte do Controlador neste endereço.\n1) No PC/notebook, rode INICIAR-CONTROLADOR.bat (Windows) ou iniciar-controlador.sh.\n2) Ele abre este painel em http://127.0.0.1:8765 — escaneie por lá.\nEnquanto isso, Bluetooth/USB/Serial/HID deste navegador funcionam direto.');}};
const semSuporte=n=>dizer(n+' não é liberado neste navegador. Use o Chrome no PC/Android, ou a ponte do Controlador no PC/notebook.');
$('#btnBluetooth').onclick=async()=>{if(!navigator.bluetooth)return semSuporte('Bluetooth');
 try{dizer('Escolha o aparelho Bluetooth na janela do navegador…');
  const d=await navigator.bluetooth.requestDevice({acceptAllDevices:true,optionalServices:['battery_service','device_information']});
  let detalhe='Bluetooth pareado pelo navegador';
  try{const s=await d.gatt.connect();const sv=await s.getPrimaryServices();detalhe='Serviços Bluetooth: '+sv.map(x=>x.uuid).join(', ');}catch(e){}
  adicionar([{nome:d.name||'Bluetooth sem nome',tipo:'Bluetooth',origem:'Bluetooth (navegador)',identificador:d.id,detalhe,online:true,
   controles:['Conectar e ler serviços permitidos','Comandos do perfil do aparelho']}]);
  dizer('Bluetooth reconhecido e salvo: '+(d.name||d.id));}catch(e){dizer('Bluetooth cancelado ou aparelho fora de alcance.');}};
$('#btnUsb').onclick=async()=>{if(!navigator.usb)return semSuporte('USB');
 try{const d=await navigator.usb.requestDevice({filters:[]});
  adicionar([{nome:d.productName||'Aparelho USB',tipo:'USB',origem:'USB (navegador)',
   identificador:d.vendorId+':'+d.productId+':'+(d.serialNumber||''),
   detalhe:'Fabricante: '+(d.manufacturerName||'?')+' · VID '+d.vendorId+' · PID '+d.productId,online:true,
   controles:['Comandos USB do perfil do aparelho']}]);
  dizer('USB reconhecido e salvo: '+(d.productName||'aparelho USB'));}
 catch(e){dizer('USB cancelado. Pendrive comum aparece melhor pelo botão Pendrive/cartão ou pela ponte.');}};
$('#btnSerial').onclick=async()=>{if(!navigator.serial)return semSuporte('Serial');
 try{const porta=await navigator.serial.requestPort();const info=porta.getInfo();
  adicionar([{nome:'Aparelho serial/COM',tipo:'Serial/COM',origem:'Serial (navegador)',
   identificador:(info.usbVendorId||'')+':'+(info.usbProductId||''),
   detalhe:'Arduino, módulo, impressora serial, etc. Comandos pelo perfil (velocidade e texto).',online:true,
   controles:['Enviar/receber texto serial pelo perfil']}]);
  dizer('Porta serial reconhecida e salva.');}catch(e){dizer('Serial cancelado.');}};
$('#btnHid').onclick=async()=>{if(!navigator.hid)return semSuporte('HID');
 try{const ds=await navigator.hid.requestDevice({filters:[]});
  adicionar(ds.map(d=>({nome:d.productName||'Aparelho HID',tipo:'Controle/Jogo',origem:'HID (navegador)',
   identificador:d.vendorId+':'+d.productId,detalhe:'Controle, teclado especial, leitor, etc.',online:true,
   controles:['Ler botões/relatórios HID pelo perfil']})));
  dizer(ds.length?'HID reconhecido e salvo.':'Nenhum HID escolhido.');}catch(e){dizer('HID cancelado.');}};
$('#btnGamepad').onclick=()=>{const gs=[...navigator.getGamepads()].filter(Boolean);
 if(!gs.length)return dizer('Nenhum controle de jogo visto ainda. Conecte por USB/Bluetooth, aperte um botão dele e toque aqui de novo.');
 adicionar(gs.map(g=>({nome:g.id,tipo:'Controle/Jogo',origem:'Gamepad',identificador:g.id,
  detalhe:g.buttons.length+' botões · '+g.axes.length+' eixos',online:g.connected,
  controles:['Usar como controle dos aparelhos/apps KORVIL']})));
 dizer('Controle reconhecido e salvo.');};
$('#btnCamera').onclick=async()=>{try{const stream=await navigator.mediaDevices.getUserMedia({video:true,audio:true});
  const v=$('#video');v.srcObject=stream;v.style.display='block';
  const ds=await navigator.mediaDevices.enumerateDevices();
  adicionar(ds.filter(d=>d.deviceId).map(d=>({nome:d.label||d.kind,tipo:d.kind==='videoinput'?'Câmera/DVR':'Áudio',
   origem:'Câmera/microfone do aparelho',identificador:d.deviceId,detalhe:d.kind,online:true,
   controles:['Vídeo/áudio ao vivo no K-O.R e K-ONVERSA']})));
  dizer('Câmera e microfone ligados e reconhecidos (K-O.R imagem, K-ONVERSA voz).');}
 catch(e){dizer('Câmera/microfone não liberados neste navegador.');}};
$('#btnArquivos').onclick=async()=>{try{
  if(window.showDirectoryPicker){const pasta=await showDirectoryPicker();let n=0;for await(const _ of pasta.values())n++;
   adicionar([{nome:pasta.name,tipo:'Armazenamento',origem:'Pendrive/cartão/pasta',identificador:'pasta:'+pasta.name,
    detalhe:n+' itens na raiz (leitura só com sua permissão)',online:true,
    controles:['Listar, abrir e copiar arquivos com sua permissão']}]);
   dizer('Armazenamento reconhecido: '+pasta.name+' ('+n+' itens na raiz).');}
  else{const input=document.createElement('input');input.type='file';input.multiple=true;
   input.onchange=()=>dizer(input.files.length+' arquivo(s) escolhido(s) do pendrive/cartão.');input.click();}}
 catch(e){dizer('Escolha de pendrive/cartão cancelada.');}};
$('#btnNfc').onclick=async()=>{if(!('NDEFReader' in window))return semSuporte('NFC');
 try{const leitor=new NDEFReader();await leitor.scan();dizer('NFC ligado: aproxime a etiqueta/cartão do celular…');
  leitor.onreading=e=>{adicionar([{nome:'Etiqueta NFC',tipo:'NFC',origem:'NFC',identificador:e.serialNumber||'nfc',
   detalhe:'Etiqueta/cartão NFC lido',online:true,controles:['Disparar ação KORVIL ao encostar']}]);
   dizer('NFC reconhecido e salvo: '+(e.serialNumber||''));};}
 catch(e){dizer('NFC não liberado neste aparelho/navegador.');}};
$('#btnBaixar').onclick=()=>{const blob=new Blob(['<!DOCTYPE html>\n'+document.documentElement.outerHTML],{type:'text/html'});
 const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='sok-controlador-universal.html';a.click();URL.revokeObjectURL(a.href);};
$('#btnCopiar').onclick=async()=>{await navigator.clipboard.writeText('<!DOCTYPE html>\n'+document.documentElement.outerHTML);
 dizer('Código completo do painel copiado.');};
desenhar();
</script></body></html>
"""

# ---------- Painel local ----------
class Painel(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass
    def responder(self, dados, tipo="application/json; charset=utf-8", codigo=200):
        corpo = dados if isinstance(dados, bytes) else json.dumps(dados, ensure_ascii=False).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers(); self.wfile.write(corpo)
    def do_OPTIONS(self):
        self.responder({"ok": True})
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            arquivo = BASE / "index.html"
            if arquivo.exists():
                return self.responder(arquivo.read_bytes(), "text/html; charset=utf-8")
            return self.responder(PAINEL_HTML.encode("utf-8"), "text/html; charset=utf-8")
        if self.path == "/api/aparelhos":
            return self.responder({"ok": True, "aparelhos": sorted(carregar_registro().values(),
                                        key=lambda x: x.get("nome", ""))})
        return self.responder({"ok": False, "erro": "Rota não encontrada."}, codigo=404)
    def do_POST(self):
        try:
            corpo = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except Exception:
            corpo = {}
        try:
            if self.path == "/api/escanear":
                return self.responder(escanear_tudo(bool(corpo.get("rapido"))))
            if self.path == "/api/renomear":
                reg = carregar_registro(); chave = corpo.get("chave", "")
                if chave in reg:
                    reg[chave]["nome_personalizado"] = corpo.get("nome", "").strip()
                    reg[chave]["nome"] = reg[chave]["nome_personalizado"] or reg[chave]["nome"]
                    salvar_registro(reg)
                    return self.responder({"ok": True})
                return self.responder({"ok": False, "erro": "Aparelho não encontrado no registro."})
            if self.path == "/api/controle":
                acao = corpo.get("acao")
                if acao == "wol":
                    return self.responder(wake_on_lan(corpo.get("mac", "")))
                if acao == "http":
                    return self.responder(comando_http(corpo["url"], corpo.get("metodo", "GET"), corpo.get("corpo", "")))
                if acao in ("tcp", "udp"):
                    return self.responder(comando_tcp_udp(corpo["ip"], corpo["porta"], corpo.get("texto", ""), acao == "udp"))
                return self.responder({"ok": False, "erro": "Ação desconhecida."})
        except Exception as e:
            return self.responder({"ok": False, "erro": str(e)})
        return self.responder({"ok": False, "erro": "Rota não encontrada."}, codigo=404)

def main():
    ap = argparse.ArgumentParser(description="S.O.K. Controlador Universal KORVIL")
    ap.add_argument("--scan", action="store_true", help="escaneia e imprime JSON")
    ap.add_argument("--rapido", action="store_true", help="sem varredura de ping/portas")
    ap.add_argument("--porta", type=int, default=PORTA_PAINEL)
    ap.add_argument("--exportar-painel", action="store_true",
                    help="grava o index.html do painel ao lado do programa e sai")
    args = ap.parse_args()
    if args.exportar_painel:
        destino = BASE / "index.html"
        destino.write_text(PAINEL_HTML, encoding="utf-8")
        print(f"Painel gravado em {destino}")
        return
    if args.scan:
        print(json.dumps(escanear_tudo(args.rapido), ensure_ascii=False, indent=2))
        return
    servidor = ThreadingHTTPServer(("127.0.0.1", args.porta), Painel)
    url = f"http://127.0.0.1:{args.porta}/"
    print(f"S.O.K. Controlador Universal ligado em {url}  (Ctrl+C para parar)")
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nDesligado. Os aparelhos continuam salvos em dispositivos-salvos.json")

if __name__ == "__main__":
    main()
