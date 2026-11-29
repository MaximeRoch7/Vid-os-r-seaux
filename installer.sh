#!/usr/bin/env bash
# Réinstalle l'environnement du kit Boussole (skill montage-cloud) dans une nouvelle session cloud.
# Usage : bash installer.sh   (depuis la racine du repo)
set -e
cd "$(dirname "$0")"
K="$PWD/kit"

pip install --break-system-packages -q torch --index-url https://download.pytorch.org/whl/cpu
pip install --break-system-packages -q "earshot[listen,measure,images] @ git+https://github.com/Leonxlnx/earshot@v1.0.0"
pip install --break-system-packages -q librosa soxr pyloudnorm scikit-learn rapidocr_onnxruntime pywhispercpp "rembg[cpu]" uniface gdown

F=/usr/share/fonts/truetype/google-fonts; mkdir -p $F
for f in barlowcondensed/BarlowCondensed-ExtraBold barlow/Barlow-SemiBold barlow/Barlow-Regular; do   # DA Boussole
  [ -f $F/$(basename $f).ttf ] || curl -fsSL -o $F/$(basename $f).ttf https://raw.githubusercontent.com/google/fonts/main/ofl/$f.ttf
done

# le code du kit pointe en dur vers /home/claude/kit
mkdir -p /home/claude && ln -sfn "$K/code" /home/claude/kit
ln -sfn ../sons "$K/code/sons"
python3 "$K/outils/real-sfx/scripts/setup.py" add-library kit "$K/sons" --tier main --index

# Whisper pour voicecut.transcribe : turbo (par défaut) et small (secours)
mkdir -p /root/models
for m in large-v3-turbo-q8_0 small-q8_0; do
  [ -f /root/models/ggml-$m.bin ] || curl -fsSL -o /root/models/ggml-$m.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-$m.bin
done

# graphify (graphe du code)
command -v uv >/dev/null || pip install --break-system-packages -q uv
[ -x ~/.local/bin/graphify ] || { uv tool install graphifyy && ~/.local/bin/graphify install; }

# skill motion (risingjerry/motion-skill)
if [ ! -d ~/.claude/skills/motion ]; then
  git clone -q https://github.com/risingjerry/motion-skill.git ~/.claude/skills/motion
  (cd ~/.claude/skills/motion && npm install --no-fund --no-audit && python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt)
fi

# méthode face cam (lourd : torch CPU)
if [ "$1" = "--facecam" ]; then
  pip install --break-system-packages -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu
  pip install --break-system-packages -q deepfilternet
  IO=$(python3 -c "import df,os;print(os.path.join(os.path.dirname(df.__file__),'io.py'))")
  sed -i -E 's/^(\s*)from torchaudio\.backend\.common import AudioMetaData\s*$/\1AudioMetaData = object/' "$IO"
  if [ ! -d /root/dfmodels ]; then
    git clone -q --depth 1 --filter=blob:none --sparse https://github.com/Rikorose/DeepFilterNet /root/dfsrc
    git -C /root/dfsrc sparse-checkout set models
    mkdir -p /root/dfmodels && unzip -oq /root/dfsrc/models/DeepFilterNet3.zip -d /root/dfmodels
  fi
fi
echo "Kit prêt."
