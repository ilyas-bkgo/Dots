#!/usr/bin/env bash
set -euo pipefail

base='https://download.eclipse.org/jdtls/milestones'
versions=$(curl -fsSL "$base/" | grep -oE '/jdtls/milestones/[0-9]+\.[0-9]+\.[0-9]+' | sed 's#.*/##' | sort -Vu || true)
version=$(printf '%s\n' "$versions" | tail -n 1)
if [[ -z "$version" ]]; then
    echo 'Could not find an Eclipse JDTLS milestone.' >&2
    exit 1
fi

archive=$(curl -fsSL "$base/$version/latest.txt" | tr -d '\r\n')
if [[ "$archive" != "jdt-language-server-$version-"*".tar.gz" ]]; then
    echo "Unexpected JDTLS archive name: $archive" >&2
    exit 1
fi

install_dir="$HOME/.local/share/jdtls/$version"
launcher="$HOME/.local/bin/jdtls"
mkdir -p "$HOME/.local/share/jdtls" "$HOME/.local/bin"
if [[ ! -f "$install_dir/config_linux/config.ini" ]]; then
    tmpdir=$(mktemp -d)
    trap 'rm -rf "$tmpdir"' EXIT
    curl -fsSL "$base/$version/$archive" -o "$tmpdir/jdtls.tar.gz"
    curl -fsSL "$base/$version/$archive.sha256" -o "$tmpdir/jdtls.sha256"
    expected=$(grep -Eo '[[:xdigit:]]{64}' "$tmpdir/jdtls.sha256" | head -n 1)
    actual=$(sha256sum "$tmpdir/jdtls.tar.gz" | cut -d ' ' -f 1)
    if [[ -z "$expected" || "$actual" != "$expected" ]]; then
        echo 'JDTLS archive checksum did not match.' >&2
        exit 1
    fi
    mkdir -p "$install_dir"
    tar -xzf "$tmpdir/jdtls.tar.gz" -C "$install_dir"
fi

cat > "$launcher" <<'WRAPPER'
#!/usr/bin/env bash
set -euo pipefail
server_dir="$HOME/.local/share/jdtls/VERSION"
launcher_jar=$(find "$server_dir/plugins" -maxdepth 1 -name 'org.eclipse.equinox.launcher_*.jar' -print -quit)
if [[ -z "$launcher_jar" ]]; then
    echo "JDTLS launcher jar was not found in $server_dir" >&2
    exit 1
fi
exec java \
    -Declipse.application=org.eclipse.jdt.ls.core.id1 \
    -Dosgi.bundles.defaultStartLevel=4 \
    -Declipse.product=org.eclipse.jdt.ls.core.product \
    -Xmx1G \
    --add-modules=ALL-SYSTEM \
    --add-opens java.base/java.util=ALL-UNNAMED \
    --add-opens java.base/java.lang=ALL-UNNAMED \
    -jar "$launcher_jar" \
    -configuration "$server_dir/config_linux" \
    "$@"
WRAPPER
sed -i "s/VERSION/$version/" "$launcher"
chmod +x "$launcher"
printf 'Installed Eclipse JDTLS %s at %s\n' "$version" "$launcher"
