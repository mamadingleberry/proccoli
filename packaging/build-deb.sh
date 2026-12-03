#!/bin/sh
# Build Proccoli's .debs with nothing but dpkg-deb:
#
#   proccoli       the background collector and the library; no GTK
#   proccoli-gui   the window; needs proccoli of the same version
#
# Installing proccoli-gui brings proccoli with it.
set -eu

cd "$(dirname "$0")/.."
# The tagged release is __version__; any other build gets its own version
# (0.6.0+dev.<time>.<commit>), so apt replaces both packages together.
VERSION=$(python3 packaging/deb_version.py)
# Reproducible: the same commit builds the same bytes. Every file's time
# is the commit's (dpkg-deb also reads SOURCE_DATE_EPOCH), and every file
# is owned by root (--root-owner-group).
SOURCE_DATE_EPOCH=${SOURCE_DATE_EPOCH:-$(git log -1 --format=%ct 2>/dev/null || echo 0)}
export SOURCE_DATE_EPOCH
# Where the packages go: dist/, or PROCCOLI_DEB_DIST (the tests use a
# folder of their own, so a test run never replaces a release's packages).
if [ -n "${PROCCOLI_DEB_DIST:-}" ]; then
    DIST=$PROCCOLI_DEB_DIST BUILD=$PROCCOLI_DEB_DIST/stage
else
    DIST=dist BUILD=build/deb
fi
case $DIST in /*) SHOW=$DIST ;; *) SHOW=./$DIST ;; esac
MAINTAINER="mamadingleberry <maintainers@example.invalid>"
# The single package before the split: these take its files over.
# Before 0.5.0 the collector was the proccoli-metrics package and its
# program, /usr/bin/proccoli was the window, and "proccoli" only pulled
# in both. The new proccoli package takes their files over and removes
# proccoli-metrics; its upgrade from the old proccoli is an ordinary one.
COLLECTOR_TAKES_OVER="Conflicts: proccoli-metrics
Replaces: proccoli-metrics, proccoli-gui (<< 0.5.0)
Breaks: proccoli-gui (<< 0.5.0)"

rm -rf "$BUILD"
mkdir -p "$BUILD" "$DIST"

stage() {                       # stage DIR PART...: install.sh into DIR
    dir=$1; shift
    flags=""
    for part in "$@"; do flags="$flags --$part"; done
    case $dir in /*) dest=$dir ;; *) dest=$PWD/$dir ;; esac
    # shellcheck disable=SC2086
    DESTDIR="$dest" PREFIX=/usr packaging/install.sh $flags >/dev/null
}

control() {                     # control DIR PACKAGE SECTION DEPENDS RECOMMENDS EXTRA DESCRIPTION
    dir=$1 package=$2 section=$3 depends=$4 recommends=$5 extra=$6 description=$7
    install -Dm 644 LICENSE "$dir/usr/share/doc/$package/copyright"
    size=$(du -sk "$dir/usr" | cut -f1)
    mkdir -p "$dir/DEBIAN"
    {
        echo "Package: $package"
        echo "Version: $VERSION"
        echo "Section: $section"
        echo "Priority: optional"
        echo "Architecture: all"
        echo "Installed-Size: $size"
        echo "Maintainer: $MAINTAINER"
        echo "Depends: $depends"
        [ -z "$recommends" ] || echo "Recommends: $recommends"
        [ -z "$extra" ] || echo "$extra"
        echo "Description: $description"
    } > "$dir/DEBIAN/control"
}

build() {                       # build DIR PACKAGE
    out="$DIST/${2}_${VERSION}_all.deb"
    find "$1" -exec touch -h -d "@$SOURCE_DATE_EPOCH" {} +
    dpkg-deb --root-owner-group --build "$1" "$out" >/dev/null
    echo "Built $out"
}

# The shared library both programs import (mamadingleberry_app), its own
# package; the oldest version that works is in packaging/app-library-version.
APP_LIBRARY="mamadingleberry-app (>= $(cat packaging/app-library-version))"

# -- proccoli ------------------------------------------------------------
M="$BUILD/metrics"
stage "$M" metrics
control "$M" proccoli utils \
    "python3 (>= 3.10), python3-gi, gir1.2-glib-2.0, adduser, $APP_LIBRARY" \
    "network-manager, gir1.2-soup-3.0" \
    "$COLLECTOR_TAKES_OVER" \
    "system resource history for Proccoli, without a display
 Reads every device Proccoli shows (processors, memory, GPUs, drives,
 network interfaces, batteries), records the readings in a history
 database and serves them to Proccoli's window, from a systemd user
 service that runs without a window, on for every user. Needs no GTK,
 so it suits a machine without a screen."
# Before removing it: stop each logged-in user's collector (their history
# stays). Best effort; a user's systemd may not be reachable.
cat > "$M/DEBIAN/prerm" <<'PRERM'
#!/bin/sh
set -e
if [ "$1" = remove ]; then
    systemctl --global disable proccoli.service >/dev/null 2>&1 || true
    # The machine's recorder, if an administrator turned it on.
    systemctl disable --now proccoli-system.service >/dev/null 2>&1 || true
fi
if [ "$1" = remove ] && command -v loginctl >/dev/null 2>&1; then
    loginctl list-users --no-legend 2>/dev/null | while read -r _uid user _rest; do
        [ -n "$user" ] || continue
        systemctl --user -M "$user@" stop proccoli.service >/dev/null 2>&1 || true
    done
fi
exit 0
PRERM
chmod 755 "$M/DEBIAN/prerm"
# After installing: on for every user (the window shows what it
# reads), and started now for anyone logged in. Best effort.
cat > "$M/DEBIAN/postinst" <<'POSTINST'
#!/bin/sh
set -e
if [ "$1" = configure ]; then
    # The machine recorder's user and group (the unit stays off until an
    # administrator enables it; members of the group see its history).
    if ! getent passwd proccoli >/dev/null 2>&1; then
        adduser --system --group --home /var/lib/proccoli --no-create-home \
            --gecos "Proccoli recorder" proccoli >/dev/null 2>&1 || true
    fi
    systemctl daemon-reload >/dev/null 2>&1 || true
    systemctl reload dbus.service >/dev/null 2>&1 || true
    if systemctl is-active --quiet proccoli-system.service 2>/dev/null; then
        systemctl restart proccoli-system.service >/dev/null 2>&1 || true
    fi
    # The unit's name before 0.5.0; its package is gone with it.
    systemctl --global disable proccoli-metrics.service >/dev/null 2>&1 || true
    systemctl --global enable proccoli.service >/dev/null 2>&1 || true
    if command -v loginctl >/dev/null 2>&1; then
        loginctl list-users --no-legend 2>/dev/null | while read -r _uid user _rest; do
            [ -n "$user" ] || continue
            systemctl --user -M "$user@" daemon-reload >/dev/null 2>&1 || true
            systemctl --user -M "$user@" restart proccoli.service >/dev/null 2>&1 || true
        done
    fi
fi
exit 0
POSTINST
chmod 755 "$M/DEBIAN/postinst"
echo /etc/proccoli/recorder.conf > "$M/DEBIAN/conffiles"
build "$M" proccoli

# -- proccoli-gui: the window's files only ---------------------------------------
G="$BUILD/gui"
mkdir -p "$G"
cp -a "$M/usr" "$G/"
rm -rf "$G/usr/share/doc"
stage "$G" gui
( cd "$M" && find usr -type f ) | while read -r f; do rm -f "$G/$f"; done
find "$G/usr" -depth -type d -empty -delete
control "$G" proccoli-gui utils \
    "proccoli (= $VERSION), $APP_LIBRARY, python3-gi-cairo, gir1.2-gtk-4.0 (>= 4.10), gir1.2-adw-1 (>= 1.5), pkexec" \
    "intel-gpu-tools, dmidecode" \
    "" \
    "system resource monitor with detailed GPU statistics (the window)
 A GTK 4 / libadwaita system monitor for processors, memory, GPUs,
 drives, network interfaces and batteries, with tables of running apps
 and processes, and per-engine statistics on Intel, NVIDIA and AMD GPUs."
build "$G" proccoli-gui

# Checksums, published with the release, so people can check what they
# install as root: sha256sum -c proccoli_X.Y.Z_SHA256SUMS
( cd "$DIST" && sha256sum "proccoli_${VERSION}_all.deb" "proccoli-gui_${VERSION}_all.deb" \
    > "proccoli_${VERSION}_SHA256SUMS" )
echo "Checksums in $DIST/proccoli_${VERSION}_SHA256SUMS"
echo "Install with:  sudo apt install $SHOW/proccoli_${VERSION}_all.deb" \
     "$SHOW/proccoli-gui_${VERSION}_all.deb"
