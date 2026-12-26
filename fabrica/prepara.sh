#!/bin/sh
# Prepara uma sessao nova para rodar a fabrica do Infinito_X.
# Rode na raiz do clone:  sh fabrica/prepara.sh
# Idempotente: pode rodar de novo sem estragar nada.
set -e
cd "$(dirname "$0")/.."
RAIZ="$(pwd)"
echo "== repositorio em $RAIZ"

# 1. O clone tem de estar em /home/claude/canal-dark: os motores leem esse caminho.
if [ "$RAIZ" != "/home/claude/canal-dark" ]; then
  echo "!! clone o repositorio em /home/claude/canal-dark (os motores usam esse caminho)"; exit 1
fi

# 2. Pacotes. numpy, scipy, opencv e Pillow costumam vir prontos.
python3 - <<'P' || pip install -q --break-system-packages soundfile cairocffi spylls
import soundfile, cairocffi, spylls, numpy, scipy, cv2, PIL
P
for p in ffmpeg gcc; do command -v $p >/dev/null || echo "!! falta $p"; done

# 3. Os motores nasceram em /home/claude/factory/<apelido>. Aponta cada um para a copia do repositorio.
mkdir -p /home/claude/factory
liga() { [ -e "/home/claude/factory/$2" ] || ln -s "$RAIZ/$1" "/home/claude/factory/$2"; }
liga motor3d      m3d
liga motor-agua   agua
liga motor-espaco espaco
liga motor-jan3d  jan3d
liga motor-nino   nino
liga fabrica/solto solto
for f in "$RAIZ"/fabrica/solto/*.py; do [ -e "$f" ] && { [ -e "/home/claude/factory/$(basename "$f")" ] || ln -s "$f" "/home/claude/factory/$(basename "$f")"; }; done

# 4. Dados que nao cabem no repositorio, guardados no ramo "dados".
if [ ! -d /home/claude/work/refaz/ne ] || [ ! -d /home/claude/work/jan3d/mapas2 ]; then
  echo "== trazendo os dados (mapas, geojson, fontes, dicionario)"
  git fetch -q --depth 1 origin dados
  TMP="$(mktemp -d)"; git archive FETCH_HEAD | tar -x -C "$TMP"
  mkdir -p /home/claude/work/refaz /home/claude/work/jan3d /home/claude/assets /root/.fonts
  [ -d "$TMP/ne" ]      && cp -rn "$TMP/ne"      /home/claude/work/refaz/   || true
  [ -d "$TMP/mapas2" ]  && cp -rn "$TMP/mapas2"  /home/claude/work/jan3d/   || true
  [ -d "$TMP/dic" ]     && cp -rn "$TMP/dic"     /home/claude/assets/       || true
  [ -d "$TMP/fluent" ]  && cp -rn "$TMP/fluent"  /home/claude/assets/       || true
  [ -d "$TMP/fontes" ]  && cp -n  "$TMP"/fontes/*.ttf /root/.fonts/         || true
  fc-cache -f >/dev/null 2>&1 || true
  rm -rf "$TMP"
fi

# 5. Sons do VanHalen (uns 82 MB, ramo "acervo-som").
[ -f vanhalen/acervo/catalogo.json ] || sh vanhalen/trazer_acervo.sh

# 6. Confere que o essencial carrega.
python3 - <<'P'
import sys, os
sys.path[:0] = ['/home/claude/factory/m3d', '/home/claude/canal-dark/vangogh']
import numpy, cv2, scipy, soundfile, cairocffi
faltam = [c for c in ('/home/claude/work/refaz/ne/estados.geojson', '/home/claude/work/jan3d/mapas2',
                      '/home/claude/assets/dic', '/home/claude/canal-dark/vanhalen/acervo/catalogo.json',
                      '/root/.fonts/IMFeENrm28P.ttf') if not os.path.exists(c)]
print('FALTA:', faltam) if faltam else print('== tudo no lugar')
P
echo "== pronto. Leia FABRICA.md e fabrica/agenda.json."
