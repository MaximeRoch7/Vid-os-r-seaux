#!/usr/bin/env bash
# Réinstalle l'environnement du Kit montage voyage dans une nouvelle session cloud.
# Usage : bash installer.sh   (depuis la racine du repo)
set -e
cd "$(dirname "$0")"
K="$PWD/kit"

pip install --break-system-packages -q torch --index-url https://download.pytorch.org/whl/cpu
pip install --break-system-packages -q "earshot[listen,measure,images] @ git+https://github.com/Leonxlnx/earshot@v1.0.0"
pip install --break-system-packages -q librosa soxr pyloudnorm scikit-learn rapidocr_onnxruntime pywhispercpp "rembg[cpu]" uniface gdown

F=/usr/share/fonts/truetype/google-fonts; mkdir -p $F
for s in Bold Medium Regular; do
  [ -f $F/Poppins-$s.ttf ] || curl -fsSL -o $F/Poppins-$s.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-$s.ttf
done

# le code du kit pointe en dur vers /home/claude/kit
mkdir -p /home/claude && ln -sfn "$K/code" /home/claude/kit
ln -sfn ../sons "$K/code/sons"
python3 "$K/outils/real-sfx/scripts/setup.py" add-library kit "$K/sons" --tier main --index

# Whisper small (modèle actuel de words.py), téléchargé ici au lieu d'être joint
mkdir -p /root/models
[ -f /root/models/ggml-small-q8_0.bin ] || curl -fsSL -o /root/models/ggml-small-q8_0.bin https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-small-q8_0.bin

# WhisperX (words_x.py), dans son propre venv pour ne pas toucher au torch de DeepFilterNet
if [ ! -x /root/asr/bin/python ]; then
  python3 -m venv /root/asr && /root/asr/bin/pip install -q whisperx
fi
# le téléchargeur NLTK refuse le proxy de la session : fichier récupéré à la main
if [ ! -d /root/nltk_data/tokenizers/punkt_tab ]; then
  mkdir -p /root/nltk_data/tokenizers
  curl -fsSL -o /tmp/punkt_tab.zip https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/tokenizers/punkt_tab.zip
  unzip -oq /tmp/punkt_tab.zip -d /root/nltk_data/tokenizers
fi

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
