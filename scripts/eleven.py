"""Chamadas a API do ElevenLabs usando so a biblioteca padrao do Python.
A chave vem do Secret ELEVENLABS_API_KEY do GitHub (nunca fica no codigo)."""
import base64
import json
import os
import urllib.error
import urllib.parse
import urllib.request

API = "https://api.elevenlabs.io"


class FaltaChave(Exception):
    pass


class ErroAPI(Exception):
    def __init__(self, status, corpo):
        super().__init__(f"HTTP {status}: {corpo[:600]}")
        self.status = status
        self.corpo = corpo


# nome principal e variacoes comuns (inclusive se a chave foi salva em "Variables" em vez de "Secrets")
NOMES = [("ELEVENLABS_API_KEY", "secret ELEVENLABS_API_KEY"), ("ALT_ELEVENLABS_KEY", "secret ELEVENLABS_KEY"),
         ("ALT_ELEVEN_LABS_API_KEY", "secret ELEVEN_LABS_API_KEY"), ("ALT_ELEVENLABS", "secret ELEVENLABS"),
         ("ALT_API_KEY", "secret API_KEY"), ("VAR_ELEVENLABS_API_KEY", "variable ELEVENLABS_API_KEY")]
ORIGEM = None


def _chave():
    global ORIGEM
    for env, desc in NOMES:
        k = os.environ.get(env, "").strip().strip('"').strip("'").strip()
        if k:
            ORIGEM = desc
            return k
    raise FaltaChave("Falta o Secret ELEVENLABS_API_KEY no repositorio (Settings > Secrets and variables > Actions > aba Secrets).")


def req(metodo, caminho, corpo=None, params=None, timeout=240):
    url = API + caminho
    if params:
        url += "?" + urllib.parse.urlencode(params, doseq=True)
    dados = json.dumps(corpo).encode("utf-8") if corpo is not None else None
    r = urllib.request.Request(url, data=dados, method=metodo, headers={
        "xi-api-key": _chave(), "Content-Type": "application/json", "Accept": "*/*"})
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            bruto = resp.read()
            if "audio" in resp.headers.get("Content-Type", ""):
                return bruto
            return json.loads(bruto or b"{}")
    except urllib.error.HTTPError as e:
        raise ErroAPI(e.code, e.read().decode("utf-8", "replace"))


# Qualidade do arquivo da voz: 192 kbps e o melhor MP3 da ElevenLabs e vale a partir do plano Creator.
# Se um dia o plano nao permitir, cai sozinho para 128. Nao entra na marca das narracoes: nada e regravado por isso.
FORMATOS = ("mp3_44100_192", "mp3_44100_128")


def tts(texto, voz_id, cfg):
    """Gera a fala na melhor qualidade que o plano permite."""
    for formato in FORMATOS:
        try:
            return _tts(texto, voz_id, cfg, {"output_format": formato})
        except ErroAPI as e:
            if formato == FORMATOS[-1] or "format" not in str(e).lower():
                raise
            print(f"A ElevenLabs recusou {formato}; tentando {FORMATOS[-1]}.")


def _tts(texto, voz_id, cfg, params):
    """Tenta com marcacao de tempo por caractere; se o modelo nao aceitar, gera sem."""
    corpo = {
        "text": texto,
        "model_id": cfg.get("modelo", "eleven_v4"),
        "voice_settings": {"stability": cfg.get("estabilidade", 0.5),
                           "similarity_boost": cfg.get("similaridade", 0.8)},
    }
    try:
        r = req("POST", f"/v1/text-to-speech/{voz_id}/with-timestamps", corpo, params)
        audio = base64.b64decode(r["audio_base64"])
        return audio, {"alignment": r.get("alignment"), "normalized_alignment": r.get("normalized_alignment")}, "com-tempos"
    except ErroAPI as e:
        if e.status in (401, 402, 403, 429):
            raise
        audio = req("POST", f"/v1/text-to-speech/{voz_id}", corpo, params)
        return audio, None, f"sem-tempos (with-timestamps deu HTTP {e.status})"
