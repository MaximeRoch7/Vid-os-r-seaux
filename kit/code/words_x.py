"""Transcription mot à mot de la voix off : remplaçant de words.py, même sortie [{'t0','t1','w'}].
Whisper large-v3-turbo (faster-whisper) + alignement forcé wav2vec2 français (WhisperX) : les
temps des mots viennent de l'alignement acoustique, pas des jetons de Whisper.
Usage : /root/asr/bin/python words_x.py voix.wav sortie.json ["prompt : noms propres, lieux"]
Modèles téléchargés depuis Hugging Face au premier lancement (~1,7 Go), puis en cache."""
import sys, json
import whisperx

MODEL = 'large-v3-turbo'   # 'large-v3' : un peu plus précis, ~2x plus lent sur CPU

wav, out = sys.argv[1], sys.argv[2]
prompt = sys.argv[3] if len(sys.argv) > 3 else None
audio = whisperx.load_audio(wav)
m = whisperx.load_model(MODEL, 'cpu', compute_type='int8', language='fr',
                        asr_options={'initial_prompt': prompt} if prompt else None)
res = m.transcribe(audio, batch_size=8, language='fr')
am, meta = whisperx.load_align_model(language_code='fr', device='cpu')
res = whisperx.align(res['segments'], am, meta, audio, 'cpu', return_char_alignments=False)

ws = []
for seg in res['segments']:
    for w in seg['words']:
        if 'start' not in w:   # chiffres et symboles non alignables : collés au mot précédent
            if ws: ws[-1]['w'] += ' ' + w['word'].strip()
            continue
        ws.append({'t0': round(w['start'], 3), 't1': round(w['end'], 3), 'w': w['word'].strip()})
json.dump(ws, open(out, 'w'), ensure_ascii=False)
print(' '.join(f"{o['w']}[{o['t0']:.1f}]" for o in ws))
