#!/usr/bin/env bash
# Réinstalle l'environnement du kit Boussole (skill montage-cloud) dans une nouvelle session cloud.
# Usage : bash installer.sh   (depuis la racine du repo ; face cam comprise)
set -e
cd "$(dirname "$0")"
K="$PWD/kit"

# nettoyage des fichiers livrés (kit/outils/nettoie.py)
command -v exiftool >/dev/null && command -v qpdf >/dev/null || { apt-get update -qq; apt-get install -y -qq libimage-exiftool-perl qpdf; }

pip install --break-system-packages -q torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
pip install --break-system-packages -q "earshot[listen,measure,images] @ git+https://github.com/Leonxlnx/earshot@v1.0.0"
pip install --break-system-packages -q librosa soxr pyloudnorm scikit-learn rapidocr_onnxruntime pywhispercpp "rembg[cpu]" uniface gdown pyshp pillow-heif

F=/usr/share/fonts/truetype/google-fonts; mkdir -p $F
for f in barlowcondensed/BarlowCondensed-ExtraBold barlow/Barlow-SemiBold barlow/Barlow-Regular; do   # DA Boussole
  [ -f $F/$(basename $f).ttf ] || curl -fsSL -o $F/$(basename $f).ttf https://raw.githubusercontent.com/google/fonts/main/ofl/$f.ttf
done

python3 "$K/outils/real-sfx/scripts/setup.py" add-library kit "$K/sons" --tier main --index
# modèle qui décrit un son en mots (MiDashengLM-0.6B, ~3 Go, hors du repo)
[ -d "$K/outils/real-sfx/vendor/models/midashenglm-0.6b" ] || python3 "$K/outils/real-sfx/scripts/hear.py" install --yes

# Whisper pour voicecut.transcribe : turbo (par défaut) et small (secours)
mkdir -p /root/models
for m in large-v3-turbo-q8_0 small-q8_0; do
  [ -f /root/models/ggml-$m.bin ] || curl -fsSL -o /root/models/ggml-$m.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-$m.bin
done

# cartes réelles (kit/code/osm.py) : terres OSM (ODbL, mention en description) et fleuves/lacs Natural Earth (domaine public)
mkdir -p /root/cartes
if [ ! -d /root/cartes/simplified-land-polygons-complete-3857 ]; then
  curl -fsSL -o /tmp/land.zip https://osmdata.openstreetmap.de/download/simplified-land-polygons-complete-3857.zip
  unzip -oq /tmp/land.zip -d /root/cartes && rm /tmp/land.zip
fi
for f in ne_10m_rivers_lake_centerlines ne_10m_lakes; do
  [ -d /root/cartes/$f ] || { curl -fsSL -o /tmp/$f.zip https://naciscdn.org/naturalearth/10m/physical/$f.zip && unzip -oq /tmp/$f.zip -d /root/cartes/$f && rm /tmp/$f.zip; }
done

# graphify (graphe du code)
command -v uv >/dev/null || pip install --break-system-packages -q uv
[ -x ~/.local/bin/graphify ] || { uv tool install graphifyy && ~/.local/bin/graphify install; }

# skill motion (risingjerry/motion-skill)
if [ ! -d ~/.claude/skills/motion ]; then
  git clone -q https://github.com/risingjerry/motion-skill.git ~/.claude/skills/motion
  (cd ~/.claude/skills/motion && npm install --no-fund --no-audit && python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt)
fi

# Lemo-Opuscar (encarts illustrés) : bibliothèque, skill, paquets du cœur, et ffmpeg 7 à part (le kit garde l'ffmpeg du système)
if [ ! -x /opt/ffmpeg7/ffmpeg ]; then
  mkdir -p /opt/ffmpeg7 && curl -fsSL -o /tmp/ff7.tar.xz https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz
  tar -xJf /tmp/ff7.tar.xz -C /tmp && cp /tmp/ffmpeg-*-amd64-static/ffmpeg /tmp/ffmpeg-*-amd64-static/ffprobe /opt/ffmpeg7/
  rm -rf /tmp/ff7.tar.xz /tmp/ffmpeg-*-amd64-static
fi
[ -d ~/lemo-opuscar ] || git clone -q --depth 1 https://github.com/lemomo-ai/lemo-opuscar.git ~/lemo-opuscar
mkdir -p ~/.claude/skills && rm -rf ~/.claude/skills/lemo-opuscar && cp -r ~/lemo-opuscar/plugin/skills/lemo-opuscar ~/.claude/skills/
(cd ~/lemo-opuscar && PATH=/opt/ffmpeg7:$PATH sh plugin/skills/lemo-opuscar/scripts/setup.sh deps)

# méthode face cam : détourage vidéo MatAnyone 2 (licence S-Lab, usage non commercial) + BiRefNet (masque de départ,
# via rembg) + pymatting (bords), orientation de la tête (uniface), voix (DeepFilterNet3)
pip install --break-system-packages -q opencv-python-headless hydra-core omegaconf "imageio[ffmpeg]" huggingface_hub \
  safetensors einops easydict kornia typer pymatting soundfile
[ -d /root/MatAnyone2 ] || git clone -q --depth 1 https://github.com/pq-yang/MatAnyone2.git /root/MatAnyone2
pip install --break-system-packages -q --no-deps -e /root/MatAnyone2   # ses autres dépendances : démo et entraînement seulement
pip install --break-system-packages -q deepfilternet
pip install --break-system-packages -q nara_wpe   # voicecut.sans_echo : écho de la pièce
pip install --break-system-packages -q demucs   # sfxcheck : voix séparée du reste dans le MP4 livré, pour mesurer chaque bruitage
pip install --break-system-packages -q "numpy>=2.3,<2.8"   # deepfilternet force numpy<2, qui casse scipy, librosa et earshot
IO=$(python3 -c "import importlib.util as u,os;print(os.path.join(os.path.dirname(u.find_spec('df').origin),'io.py'))")  # sans importer df : son import casse avant le correctif
sed -i -E 's/^(\s*)from torchaudio\.backend\.common import AudioMetaData\s*$/\1AudioMetaData = object/' "$IO"
if [ ! -d /root/dfmodels ]; then
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/Rikorose/DeepFilterNet /root/dfsrc
  git -C /root/dfsrc sparse-checkout set models
  mkdir -p /root/dfmodels && unzip -oq /root/dfsrc/models/DeepFilterNet3.zip -d /root/dfmodels
fi
echo "Kit prêt."
