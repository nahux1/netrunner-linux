#!/usr/bin/env bash
# NetRunner Linux — crea ./perfil a partir del perfil "releng" de archiso
# y lo personaliza con KDE Plasma y el tema cyberpunk de ./tema.
# Ejecutar como usuario normal (no hace falta sudo).
# Requiere: archiso, python3, librsvg (rsvg-convert), openssl.
set -euo pipefail

NOMBRE="netrunner"          # nombre de la ISO y del equipo
TITULO="NetRunner Linux"    # nombre visible en el menú de arranque
USUARIO="runner"            # usuario del sistema live
CLAVE="runner"              # contraseña del usuario live (también para sudo)

cd "$(dirname "$0")"
RELENG=${RELENG:-/usr/share/archiso/configs/releng}
[[ -d $RELENG ]] || { echo "Falta archiso: sudo pacman -S archiso"; exit 1; }
command -v rsvg-convert >/dev/null || { echo "Falta rsvg-convert: sudo pacman -S librsvg"; exit 1; }

if [[ -d perfil ]]; then
    echo "Ya existe ./perfil. Bórralo si quieres regenerarlo."; exit 1
fi
cp -r "$RELENG" perfil
P=perfil
R=$P/airootfs

# ---------- profiledef.sh ----------
sed -i \
    -e "s/^iso_name=.*/iso_name=\"$NOMBRE\"/" \
    -e "s/^iso_label=.*/iso_label=\"${NOMBRE^^}_\$(date --date=\"@\${SOURCE_DATE_EPOCH:-\$(date +%s)}\" +%Y%m)\"/" \
    -e "s/^iso_publisher=.*/iso_publisher=\"$NOMBRE\"/" \
    -e "s/^iso_application=.*/iso_application=\"$TITULO Live (KDE Plasma)\"/" \
    $P/profiledef.sh
sed -i "/^file_permissions=(/a\\
  [\"/etc/sudoers.d/wheel\"]=\"0:0:0440\"\\
  [\"/home/$USUARIO/\"]=\"1000:1000:0750\"\\
  [\"/usr/local/bin/netrunner-tema\"]=\"0:0:0755\"" $P/profiledef.sh

# ---------- paquetes ----------
cat >> $P/packages.x86_64 <<'EOF'

# ===== Escritorio KDE Plasma =====
plasma-meta
sddm
konsole
dolphin
kate
ark
spectacle
gwenview
okular
kcalc
partitionmanager
plasma-nm
plasma-pa
xdg-desktop-portal-kde
xorg-xwayland
# ===== Gráficos (AMD/Intel/genérico) =====
mesa
vulkan-radeon
vulkan-intel
libva-mesa-driver
# ===== Audio =====
pipewire
pipewire-alsa
pipewire-pulse
wireplumber
# ===== Red =====
networkmanager
# ===== Apps y utilidades =====
firefox
sudo
git
fastfetch
htop
noto-fonts
noto-fonts-emoji
noto-fonts-cjk
ttf-dejavu
ttf-jetbrains-mono
EOF

# ---------- servicios ----------
W=$R/etc/systemd/system
# releng usa iwd + systemd-networkd; los cambiamos por NetworkManager
rm -f $W/multi-user.target.wants/iwd.service \
      $W/multi-user.target.wants/systemd-networkd.service \
      $W/network-online.target.wants/systemd-networkd-wait-online.service \
      $W/sockets.target.wants/systemd-networkd.socket \
      $W/systemd-networkd-wait-online.service.wants/* 2>/dev/null || true
mkdir -p $W/multi-user.target.wants
ln -sf /usr/lib/systemd/system/NetworkManager.service $W/multi-user.target.wants/NetworkManager.service
ln -sf /usr/lib/systemd/system/sddm.service $W/display-manager.service
ln -sf /usr/lib/systemd/system/graphical.target $W/default.target

# ---------- usuario live ----------
HASH=$(openssl passwd -6 "$CLAVE")
cat > $R/etc/passwd <<EOF
root:x:0:0:root:/root:/usr/bin/bash
$USUARIO:x:1000:1000:$USUARIO:/home/$USUARIO:/usr/bin/bash
EOF
cat > $R/etc/shadow <<EOF
root::14871::::::
$USUARIO:$HASH:14871::::::
EOF
cat > $R/etc/group <<EOF
root:x:0:root
wheel:x:998:$USUARIO
$USUARIO:x:1000:
EOF
cat > $R/etc/gshadow <<EOF
root:::root
wheel:!*::$USUARIO
$USUARIO:!*::
EOF
mkdir -p $R/etc/sudoers.d $R/home/$USUARIO
echo '%wheel ALL=(ALL:ALL) ALL' > $R/etc/sudoers.d/wheel

# ---------- inicio de sesión automático en Plasma ----------
mkdir -p $R/etc/sddm.conf.d
cat > $R/etc/sddm.conf.d/autologin.conf <<EOF
[Autologin]
User=$USUARIO
Session=plasma
EOF

# ---------- idioma y teclado (español latinoamericano) ----------
echo "LANG=es_AR.UTF-8" > $R/etc/locale.conf
echo "KEYMAP=la-latin1" > $R/etc/vconsole.conf
mkdir -p $R/etc/X11/xorg.conf.d
cat > $R/etc/X11/xorg.conf.d/00-keyboard.conf <<'EOF'
Section "InputClass"
    Identifier "system-keyboard"
    MatchIsKeyboard "on"
    Option "XkbLayout" "latam"
EndSection
EOF
# los locales se generan al arrancar (sin tocar /etc/locale.gen, que pertenece a glibc)
mkdir -p $W/multi-user.target.wants
cat > $W/generar-locales.service <<'EOF'
[Unit]
Description=Generar locales
Before=display-manager.service

[Service]
Type=oneshot
ExecStart=/usr/bin/localedef -c -i es_AR -f UTF-8 es_AR.UTF-8
ExecStart=/usr/bin/localedef -c -i en_US -f UTF-8 en_US.UTF-8

[Install]
WantedBy=multi-user.target
EOF
ln -sf ../generar-locales.service $W/multi-user.target.wants/generar-locales.service

echo "$NOMBRE" > $R/etc/hostname

# ---------- tema cyberpunk ----------
cp -a tema/airootfs/. $R/
cp tema/airootfs/usr/share/netrunner/bashrc $R/home/$USUARIO/.bashrc
# releng trae el alias de systemd-networkd, que ya no usamos
rm -f $W/dbus-org.freedesktop.network1.service

# arte: wallpaper, fondo de login y splash de arranque
ARTE=$(mktemp -d)
python3 tema/arte/generar-arte.py "$ARTE" >/dev/null
IMG=$R/usr/share/wallpapers/NetRunner/contents/images
mkdir -p "$IMG"
rsvg-convert "$ARTE/wallpaper-3840x2160.svg" -o "$IMG/3840x2160.png"
rsvg-convert "$ARTE/wallpaper-1920x1080.svg" -o "$IMG/1920x1080.png"
rsvg-convert "$ARTE/login-1920x1080.svg"     -o "$IMG/login-1920x1080.png"
rsvg-convert "$ARTE/splash-640x480.svg"      -o "$P/syslinux/splash.png"
rm -r -- "$ARTE"

# menú de arranque: nombre y colores neón
sed -i "s/Arch Linux/$TITULO/g" $P/grub/*.cfg $P/syslinux/*.cfg $P/efiboot/loader/entries/*.conf
sed -i "1i set color_normal=light-cyan/black\\nset menu_color_normal=light-cyan/black\\nset menu_color_highlight=black/light-magenta" $P/grub/grub.cfg
sed -i -e 's/^MENU COLOR sel .*/MENU COLOR sel     7;37;40    #ff000000 #f0ff2a6d all/' \
       -e 's/^MENU COLOR title .*/MENU COLOR title   1;36;44    #ff00f0ff #00000000 std/' \
       -e 's/^MENU COLOR unsel .*/MENU COLOR unsel   37;44      #ffe0e6ff #00000000 std/' $P/syslinux/archiso_head.cfg

echo ">> NetRunner Linux: perfil listo en $(pwd)/perfil"
echo "Usuario live: $USUARIO / contraseña: $CLAVE"
