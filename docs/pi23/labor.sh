#!/usr/bin/env bash
# Nur optionaler Pi-Vergleich. Die Abnahme erfolgt auf Home Assistant Green.
set -euo pipefail
umask 077
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd -P)
cd "$root"
ha=${1:-2026.12.2}
case "$ha" in
  2026.11.3|2026.12.2) ;;
  *) echo "Für den Vergleich HA 2026.11.3 oder 2026.12.2 angeben." >&2; exit 2 ;;
esac
test -f tools/check_pi.py && test -f tests/probe_p07_022.py || exit 2
if [[ "$(uname -m)" != aarch64 ]]; then
  echo "Der Pi-Vergleich braucht ein 64-Bit-ARM-System." >&2
  exit 2
fi
running=$(docker ps --format '{{.Names}}')
if grep -Eiq '^(home-assistant|homeassistant|friday-praxis)$' <<<"$running"; then
  echo "Hier läuft Home Assistant. Verwende einen eigenen Test-Pi." >&2
  exit 2
fi
if [[ "$root" == *,* || "$HOME" == *,* ]]; then
  echo "Verwende für die Docker-Pfade Verzeichnisnamen ohne Komma." >&2
  exit 2
fi
out=$(mktemp -d "$HOME/friday-pi23-XXXXXX")
printf 'Ergebnisordner %s\n' "$out"
printf '%s\n' "$ha" > "$out/ha-version.txt"
docker build --file docs/pi23/Dockerfile --build-arg "HA_VERSION=$ha" \
  --iidfile "$out/image-id.txt" tools 2>&1 | tee "$out/build.log"
image=$(cat "$out/image-id.txt")
# Ausschließlich das entpackte Testpaket und den neuen Ergebnisordner einbinden.
# Kein Produktionsvolume, Docker-Socket, Hostnetz, USB-Gerät oder Sprachdienst.
args=(--rm --network=none --cap-drop=ALL --security-opt=no-new-privileges
      --user "$(id -u):$(id -g)" --mount "type=bind,src=$root,dst=/src,readonly"
      --mount "type=bind,src=$out,dst=/out")
docker run "${args[@]}" "$image" cat /build/versions.txt > "$out/versions.txt"
docker run "${args[@]}" "$image" python -c 'from tools.check_pi import digest,ROOT; print(digest(ROOT))' > "$out/quellstand.txt"
test "$(cat "$out/quellstand.txt")" = "$(cat docs/pi23/komponente.sha256)" || {
  echo "Die Komponente stimmt nicht mit der geprüften v0.2.3-Testfassung überein." >&2
  exit 2
}
docker run "${args[@]}" "$image" python -m pytest -qs -p no:cacheprovider -p no:cov \
  tests/test_v022_final.py tests/test_v022_scheduling.py tests/test_v022_admission.py tests/test_v023_meaning.py tests/test_v023_dialog.py \
  2>&1 | tee "$out/vorpruefung.log"
status=0
docker run "${args[@]}" "$image" python tools/check_pi.py --output /out/reihe \
  2>&1 | tee "$out/ablauf.log" || status=$?
printf '%s\n' "$status" > "$out/exit.txt"
if [[ -s "$out/reihe/Ergebnisse.md" ]]; then
  printf 'Bericht %s/reihe/Ergebnisse.md\n' "$out"
else
  echo "Kein auswertbarer Bericht. Build- und Laufprotokolle aufbewahren." >&2
  exit 2
fi
exit "$status"
