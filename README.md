<div align="center">

![NetRunner Linux](docs/wallpaper.png)

# NETRUNNER LINUX

**`// jack in`** — una distro live basada en **Arch Linux** con **KDE Plasma** y estética cyberpunk.

![Base](https://img.shields.io/badge/base-Arch%20Linux-00f0ff?style=for-the-badge&logo=archlinux&logoColor=00f0ff&labelColor=0d0818)
![Escritorio](https://img.shields.io/badge/escritorio-KDE%20Plasma-ff2a6d?style=for-the-badge&logo=kde&logoColor=ff2a6d&labelColor=0d0818)
![Licencia](https://img.shields.io/badge/licencia-MIT-f9f002?style=for-the-badge&labelColor=0d0818)

</div>

---

## ░▒▓ Qué es

NetRunner Linux es un perfil de [archiso](https://gitlab.archlinux.org/archlinux/archiso) que genera una ISO arrancable (USB o máquina virtual) con:

- **KDE Plasma 6** en Wayland, con inicio de sesión automático
- **Tema cyberpunk propio**: paleta neón (cian `#00f0ff`, magenta `#ff2a6d`, amarillo `#f9f002`) en KDE, Konsole, el menú de arranque y la pantalla de login
- **Wallpaper generado por código**: una calle cyberpunk bajo la lluvia, con carteles de neón, niebla, un vehículo volador y la pasarela iluminada ([`tema/arte/generar-arte.py`](tema/arte/generar-arte.py))
- **Terminal tuneada**: prompt neón y `fastfetch` con logo propio
- **Listo para usar**: Firefox, Dolphin, Kate, NetworkManager, PipeWire, drivers Mesa para AMD e Intel
- **En español**: locale `es_AR` y teclado latinoamericano
- Instalación en disco con `archinstall`

## ░▒▓ Paleta

| Color | Hex | Uso |
|---|---|---|
| ![](https://placehold.co/16x16/00f0ff/00f0ff.png) Cian | `#00f0ff` | foco, enlaces, títulos |
| ![](https://placehold.co/16x16/ff2a6d/ff2a6d.png) Magenta | `#ff2a6d` | selección, grilla, alertas |
| ![](https://placehold.co/16x16/f9f002/f9f002.png) Amarillo | `#f9f002` | avisos, sol |
| ![](https://placehold.co/16x16/05ffa1/05ffa1.png) Verde | `#05ffa1` | éxito |
| ![](https://placehold.co/16x16/7b2cbf/7b2cbf.png) Violeta | `#7b2cbf` | acentos |
| ![](https://placehold.co/16x16/0d0818/0d0818.png) Fondo | `#0d0818` | ventanas |

## ░▒▓ Construir la ISO

Se necesita un sistema Arch (o derivado: CachyOS, EndeavourOS, Manjaro…) y ~15 GB libres.

```bash
sudo pacman -S --needed archiso librsvg python qemu-desktop edk2-ovmf
git clone https://github.com/nahux1/netrunner-linux.git
cd netrunner-linux

./preparar-perfil.sh      # arma ./perfil desde releng + el tema
sudo ./construir.sh       # genera la ISO en ./salida/
./probar-vm.sh            # la prueba en QEMU con UEFI
```

Para grabarla en un USB (reemplazá `/dev/sdX` por tu pendrive — **borra todo su contenido**):

```bash
sudo dd if=salida/netrunner-*.iso of=/dev/sdX bs=4M status=progress oflag=sync
```

**Usuario live:** `runner` · **contraseña:** `runner`

## ░▒▓ Estructura

```
netrunner-linux/
├── preparar-perfil.sh        # copia releng y aplica paquetes, servicios, usuario y tema
├── construir.sh              # corre mkarchiso
├── probar-vm.sh              # arranca la ISO en QEMU
└── tema/
    ├── arte/generar-arte.py  # escena de la calle → wallpaper, login y splash (SVG → PNG)
    └── airootfs/             # archivos que se copian tal cual al sistema live
        ├── etc/xdg/          # konsolerc, kxkbrc, fastfetch, autostart
        ├── usr/share/        # esquema de colores KDE, perfil de Konsole, wallpaper
        └── usr/local/bin/netrunner-tema   # aplica el tema en el primer login
```

## ░▒▓ Personalizar

- **Nombre, usuario y contraseña**: variables al principio de `preparar-perfil.sh`.
- **Paquetes**: la lista dentro de `preparar-perfil.sh` (sección `paquetes`).
- **Colores**: `tema/airootfs/usr/share/color-schemes/NetRunner.colors` y `…/konsole/NetRunner.colorscheme`.
- **Arte**: editá `tema/arte/generar-arte.py` y volvé a correr `preparar-perfil.sh` (borrando antes `./perfil`).
- **Reaplicar el tema** dentro del sistema: `netrunner-tema --forzar`.

## ░▒▓ Roadmap

- [ ] Instalador gráfico (Calamares)
- [ ] Tema de Plasma y decoración de ventanas propios
- [ ] Animación de arranque con Plymouth
- [ ] Repositorio de paquetes `netrunner`

## ░▒▓ Licencia

[MIT](LICENSE). NetRunner Linux no está afiliado a Arch Linux ni a KDE; ambos son marcas de sus respectivos dueños.
