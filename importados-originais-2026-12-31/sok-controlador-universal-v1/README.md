# ⚡ S.O.K. — Controlador Universal KORVIL v1

## Qual IA é a responsável?

**S.O.K. — Sistema Operacional KORVIL.**

É a única IA cuja função já é *controlar tudo funcionando* como sistema
operacional. Controlador universal é, no fundo, um sistema de
reconhecimento + controladores (drivers) + comandos — exatamente o papel
do S.O.K. As outras entram sem duplicar função:

| IA | Papel neste sistema |
|---|---|
| **S.O.K.** | **Dono/responsável**: reconhece, cadastra, guarda os controladores e manda nos aparelhos |
| **Forja** | O programa único onde ele roda (PC completo + celular leve, mesma conta) |
| **Ômega** | Executa e conclui os comandos finais |
| **K-O.R** | Câmeras, imagem, telas/HDMI, scanner visual e gestos de mão |
| **K-ONVERSA** | Voz: chamar o aparelho pelo nome, conversar e responder |
| **K-B.D** | Protocolos, lógica e regras de cada tipo de aparelho |
| **K-LONE** | Recria o funcionamento do app original de cada aparelho, personalizado, sem plágio |
| **Alfa** | Fonte/backup dos perfis e do cadastro de aparelhos |

Nome falado: **SOK** (nunca "S ponto O ponto K").

## Como usar

1. No PC/notebook (mesma rede dos aparelhos), abra
   **`INICIAR-CONTROLADOR.bat`** (Windows) ou **`iniciar-controlador.sh`**
   (Linux/Mac). Precisa só do Python 3 — nenhuma biblioteca obrigatória.
2. O painel abre sozinho em `http://127.0.0.1:8765`.
3. Toque em **“Escanear tudo”**. O S.O.K. reconhece automaticamente:
   - **Rede Wi-Fi/cabo**: varredura local, tabela ARP (IP + MAC),
     SSDP/UPnP, mDNS (se `zeroconf` estiver instalado) e impressão
     digital por portas/serviços (RTSP/ONVIF de câmera, painel web,
     impressora, MQTT, Chromecast/AirPlay, ADB, SSH, SMB…);
   - **Bluetooth LE** (se `bleak` estiver instalado) e pareados do sistema;
   - **USB, pendrives, cartões de memória, discos e volumes**;
   - **Monitores/TVs por HDMI** (EDID), placa de vídeo e áudio;
   - **Portas seriais COM** (Arduino, módulos, impressoras seriais);
   - demais dispositivos PnP do sistema (Windows/Linux/Mac).
4. Cada aparelho vira um cartão com tipo reconhecido, IP/MAC, serviços e
   controles possíveis. **Renomeie** (ENTRADA, VARANDA, TV da sala…) — fica
   salvo para sempre em `dispositivos-salvos.json`; se o IP mudar, ele
   reconhece pelo MAC.
5. No celular/Chrome, os botões **Bluetooth, USB, Serial, HID, controle de
   jogo, câmera/microfone, pendrive/cartão e NFC** conectam direto pelo
   navegador, sempre com a sua permissão.

Reforços opcionais: `pip install -r requirements-opcionais.txt`
(`bleak` = Bluetooth pela ponte; `zeroconf` = mDNS; `pyserial` = serial avançado).

Comandos de terminal:

```bash
python controlador_universal.py              # abre o painel
python controlador_universal.py --scan       # escaneia e imprime JSON
python controlador_universal.py --exportar-painel   # grava o index.html ao lado
```

## O que controla de verdade

- Abrir o **painel web original** de cada aparelho de rede;
- **Vídeo RTSP** de câmeras (link pronto para o painel do K-O.R/VLC) e
  identificação **ONVIF** (movimento/imagem/configurações);
- **Wake-on-LAN**: ligar PC/TV compatível pelo MAC;
- **Comando HTTP/TCP/UDP personalizado** do perfil de cada aparelho
  (o protocolo de cada marca entra em `perfis-dispositivos.json`,
  sem mexer no programa);
- Leitura de **arquivos** de pendrive/cartão com a sua permissão;
- Conexão **Bluetooth/USB/Serial/HID** pelo navegador e leitura dos
  serviços permitidos.

## Limites honestos (sem vender ilusão)

- Nenhum programa controla *qualquer* aparelho só de olhar. Controlar exige
  um caminho que o aparelho aceite: rede/API, Bluetooth pareado,
  USB/serial com driver, infravermelho ou HDMI-CEC — e, quando ele pede,
  pareamento/senha do dono.
- **HDMI sozinho é imagem/som.** Controle por HDMI só via **CEC**, quando a
  TV e o adaptador aceitam. O programa reconhece a tela pelo EDID.
- **Pendrive/cartão é armazenamento**: dá para listar/abrir/copiar arquivos,
  não é aparelho de comando.
- Aparelho fechado, sem rede e sem porta de dados, só entra por **emissor
  infravermelho**, **tomada inteligente** ou o controle original. Esses dois
  acessórios são o próximo passo para fechar 100% da casa.

## Arquivos

- `controlador_universal.py` — programa completo (ponte + painel embutido)
- `INICIAR-CONTROLADOR.bat` / `iniciar-controlador.sh` — abrir com 1 clique
- `perfis-dispositivos.json` — perfis de controle por tipo de aparelho
- `requirements-opcionais.txt` — reforços opcionais
- `dispositivos-salvos.json` — criado ao usar; cadastro salvo para sempre
