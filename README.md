# DIALux evo en Mac (Apple Silicon), sin Windows

Instala y abre **DIALux evo 14.1** en un Mac con chip M1 o posterior. No necesita Windows, Parallels, Homebrew ni Docker.

> Proyecto no oficial, sin relación con DIAL GmbH, que no da soporte a este montaje. Aquí **no hay archivos de DIALux**: usas tu propio instalador oficial.

## Qué necesitas

- Mac con Apple Silicon y macOS 13 o posterior (probado en un M4 Pro con macOS 26.5).
- 8 GB de memoria como mínimo; 16 GB o más, recomendado.
- 15 GB libres e internet.
- El instalador **DIALux evo 14.1** en tu carpeta Descargas: [página oficial](https://www.dialux.com/es-ES/download).
- Python 3. Si macOS ofrece instalar las «herramientas de línea de comandos», acepta.

## Instalar

En la app **Terminal**:

```bash
git clone https://github.com/efloresaraya/dialux-mac.git ~/dialux-mac
cd ~/dialux-mac
./dialux instalar
```

Descarga unos 2 GB y tarda varios minutos. Si se corta, continúa con `./dialux instalar --reanudar`.

## Usar

| Quiero… | Con doble clic | En Terminal |
|---|---|---|
| Abrir DIALux | **DIALux** en `~/Applications`, o `2 Abrir DIALux` | `./dialux abrir` |
| Cambiar la memoria | `3 Ajustar memoria` | `./dialux memoria 8` |
| Apagar y liberar memoria | `4 Apagar DIALux` | `./dialux apagar` |

1. Al abrir aparece **Compartir Pantalla** y pide una clave: ya está copiada, pégala con **⌘V**. Si pide usuario, déjalo vacío. Guárdala en el llavero y no volverá a pedirla.
2. DIALux tarda entre 1 y 2 minutos en cargar.
3. Entra con tu **DIALux ID** o pulsa *Create account*.

**Cerrar la ventana no apaga DIALux.** Guarda tu proyecto y usa `4 Apagar DIALux`.

## Memoria

Por defecto usa la mitad de la memoria del Mac, entre 4 y 16 GB. Siempre se reservan al menos 3 GB para macOS.

| Memoria del Mac | Automático | Para proyectos grandes |
|---|---|---|
| 8 GB | 4 GB | 5 GB |
| 16 GB | 8 GB | 10–12 GB |
| 24 GB | 12 GB | 16 GB |
| 32 GB o más | 16 GB | 20 GB o más |

```bash
./dialux memoria          # ver y elegir
./dialux memoria 10       # fijar 10 GB
./dialux memoria auto     # valor recomendado
./dialux nucleos 6        # más núcleos = cálculos más rápidos
./dialux resolucion 2560x1440
```

Para cambiar memoria o núcleos hay que apagar DIALux; el programa te avisa antes.

## Tus proyectos

Guárdalos en **Documentos** dentro de DIALux: es la carpeta **`DIALux`** de tu usuario en el Mac. Pon ahí también los planos (DWG, PDF) y luminarias (LDT, IES) que quieras importar. DIALux no ve ninguna otra carpeta del Mac.

Lo que guardes en otro sitio queda dentro de la máquina virtual y se pierde al desinstalar.

## Luminarias

El botón *Luminaire Finder* de DIALux no abre nada, porque dentro no hay navegador. Hazlo desde el Mac:

1. Abre [luminaires.dialux.com](https://luminaires.dialux.com) y descarga la luminaria (ULD, LDT o IES).
2. Guárdala en la carpeta **`DIALux`** de tu usuario.
3. En DIALux: **File → Import → Luminaire file…** y búscala en Documentos.

La versión gratuita de DIALux solo admite luminarias de fabricantes miembros de DIALux; las demás requieren su versión de pago.

## Si algo falla

| Problema | Solución |
|---|---|
| No acepta la clave | `./dialux clave` y pega con ⌘V |
| No sale la @ | Se escribe igual que en el Mac (⌥2 en teclado español). Si no sale, actualiza con `git pull`, apaga y vuelve a abrir |
| Pantalla negra | Espera 2 minutos mientras carga |
| Se cerró o no responde | `./dialux apagar` y vuelve a abrir |
| macOS bloquea un `.command` | Pasa si bajaste el ZIP: usa `git clone`, o clic derecho → Abrir |
| Moviste la carpeta del repo | `./dialux acceso` |
| El cálculo se queda en 0 % | Actualiza con `git pull`, apaga y vuelve a abrir |
| Quiero DIALux en otro idioma | **File → Settings → General settings → Common → Language** |
| Otra cosa | `./dialux diagnostico` y envía el resultado |

Desinstalar (no borra la carpeta `DIALux`): `./dialux desinstalar`

## Límites conocidos

- **Estado de las pruebas:** comprobados la instalación limpia, el inicio de sesión, las vistas 2D y 3D, un cálculo sencillo de luz natural, la carpeta compartida y el cambio de memoria. **Sin probar aún:** cálculos con luminarias, proyectos grandes, y guardar, exportar o imprimir.
- El 3D lo dibuja el procesador, no la GPU: los proyectos grandes pueden ir lentos.
- Hangover 12.0-rc3 es una versión preliminar. Guarda copias de lo importante.
- Solo se ha probado el instalador 14.1 (5.14.1.2). Con otra versión, el extractor avisa y puede detenerse. No uses el actualizador interno de DIALux.
- La tecla Option (⌥) funciona como AltGr para escribir símbolos, así que los atajos con Alt no están disponibles.
- La extensión del explorador de Windows y los complementos de fabricantes no se instalan.

## Cómo funciona

```
Mac → Lima (máquina virtual) → Ubuntu ARM → Hangover (Wine + FEX) → DIALux evo
```

1. `dialux` descarga [Lima](https://github.com/lima-vm/lima) y crea una máquina virtual Ubuntu.
2. `vm/preparar.sh` instala [Hangover](https://github.com/AndreRH/hangover), que ejecuta programas de Windows x86 en ARM.
3. `vm/extraer.py` abre el instalador sin ejecutarlo y comprueba cada archivo con su CRC.
4. `vm/instalar.sh` coloca DIALux, .NET 8 y Visual C++, y ejecuta el instalador de licencia que trae el propio DIALux. No se modifica ningún archivo de DIALux.

**Qué se descartó y por qué**

- *Wine con Rosetta*: Rosetta falla al cargar el componente de licencias (error interno de AVX).
- *Hangover 11.16*: le falta el cifrado 3DES que pide DIALux.
- *`msiexec`*: se quedaba colgado con Rosetta; los MSI se extraen con `msitools`.
- *Sin Arial*: .NET cierra el programa al escribir en un campo; se sustituye por Liberation Sans.
- *Cálculo con ZeroMQ*: usa sockets AF_UNIX, que Wine no admite; se activa el modo de tuberías con nombre que trae DIALux.
- *Idiomas por ICU*: falla la lista de idiomas; se usa `DOTNET_SYSTEM_GLOBALIZATION_USENLS=1`.

## Seguridad

- Lima y Hangover se comprueban con su huella SHA-256 antes de instalarse.
- DIALux corre con un usuario sin permisos de administrador y solo ve la carpeta de proyectos.
- Puede usar la web (puertos 80 y 443), pero no alcanza tu Mac ni tu red local. Sin internet: `./dialux abrir --sin-red`.
- La pantalla solo escucha en este Mac (`127.0.0.1`) y tiene una clave aleatoria.

## Desarrollo

```bash
python3 -m unittest discover tests
```
