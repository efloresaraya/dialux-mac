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
./dialux resolucion auto     # forma de la pantalla de tu Mac (de fábrica)
./dialux resolucion 1280x800 # más chica = 3D más rápido
```

Para cambiar memoria o núcleos hay que apagar DIALux; el programa te avisa antes. La resolución se aplica al cerrar DIALux y volver a abrirlo.

## Tus proyectos

Guárdalos en **Documentos** dentro de DIALux: es la carpeta **`DIALux`** de tu usuario en el Mac. Pon ahí también los planos (DWG, PDF) y luminarias (LDT, IES) que quieras importar. DIALux no ve ninguna otra carpeta del Mac: por eso al guardar un informe no aparecen Escritorio, Descargas ni las demás del Finder. En las ventanas de abrir y guardar, elige **Carpeta del Mac** (o *Documents*, es la misma) y luego ábrelo desde el Mac con `./dialux proyectos`.

Para el informe en PDF: **Documentation → Show entire documentation → Save as… → PDF**.

¿Prefieres otra carpeta? Elige una (DIALux podrá leerla y cambiarla):

```bash
./dialux carpeta ~/Documents/Proyectos
```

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
| A veces no abre | Actualiza con `git pull`: ahora limpia lo que quedó a medio cerrar y reintenta |
| No calza con la pantalla | `./dialux resolucion auto`, cierra DIALux y vuelve a abrirlo |
| El 3D va lento | `./dialux nucleos 8` (o los que tenga tu Mac) y `./dialux resolucion 1280x800` |
| Se cerró o no responde | `./dialux apagar` y vuelve a abrir |
| macOS bloquea un `.command` | Pasa si bajaste el ZIP: usa `git clone`, o clic derecho → Abrir |
| Moviste la carpeta del repo | `./dialux acceso` |
| El informe sale en blanco o le faltan líneas | Actualiza con `git pull`, deja el instalador de DIALux 14.1 en Descargas, `./dialux apagar` y vuelve a abrir: se añade solo lo que falta |
| El cálculo se queda en 0 % | Actualiza con `git pull`, apaga y vuelve a abrir |
| Quiero DIALux en otro idioma | **File → Settings → General settings → Common → Language** |
| Otra cosa | `./dialux diagnostico` y envía el resultado |

Desinstalar (no borra la carpeta `DIALux`): `./dialux desinstalar`

## Límites conocidos

- **Estado de las pruebas:** comprobados la instalación limpia, el inicio de sesión, las vistas 2D y 3D, un cálculo con 10 luminarias (24 s), la carpeta compartida, el cambio de memoria y el informe en PDF. Un informe de 28 páginas se comparó con el que generó Windows del mismo proyecto: mismas páginas y mismas líneas de texto; algún resultado cambia en 1 lx o 0,01 por recalcularlo, y la etiqueta del plano de trabajo sale algo cortada en el dibujo. **Sin probar aún:** imprimir y exportar a otros formatos.
- El 3D lo dibuja el procesador, no la GPU. Medido en un M4 Pro a 1920x1080 con un gimnasio de 10 luminarias y máquinas: 28 imágenes por segundo con 8 núcleos, 18 con 4 y 10 con 2.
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
4. `vm/instalar.sh` coloca DIALux, .NET 8 y Visual C++, y ejecuta los instaladores de la licencia y del servicio *DIAL Communication Framework* que trae el propio DIALux. No se modifica ningún archivo de DIALux.
5. `vm/gdiplus/` corrige dos funciones de texto de Wine (código en `medir.c`, se recompila con `compilar.sh`).

**Qué se descartó y por qué**

- *Wine con Rosetta*: Rosetta falla al cargar el componente de licencias (error interno de AVX).
- *Hangover 11.16*: le falta el cifrado 3DES que pide DIALux.
- *`msiexec`*: se quedaba colgado con Rosetta; los MSI se extraen con `msitools`.
- *Sin Arial*: .NET cierra el programa al escribir en un campo; se sustituye por Liberation Sans.
- *Cálculo con ZeroMQ*: usa sockets AF_UNIX, que Wine no admite; se activa el modo de tuberías con nombre que trae DIALux.
- *Informes sin el servicio DIAL Communication Framework*: DIALux le pide la lista de fabricantes y, si no responde, deja el informe en blanco sin avisar.
- *El servicio cuenta los cierres bruscos*: con 10 (apagar la máquina con DIALux abierto, por ejemplo) se niega a arrancar y el informe sale en blanco; `vm/ejecutar.sh` pone la cuenta a cero al abrir.
- *Etiquetas cortadas en los planos* (WP1, X, Y): FreeType deformaba la Tahoma de Wine a tamaños mínimos; lo corrige `vm/tahoma.py`.
- *Medida de texto de Wine* (`GdipMeasureString`): reserva menos altura que Windows y el PDF perdía la última línea de cada texto; lo corrige `vm/gdiplus/`.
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
