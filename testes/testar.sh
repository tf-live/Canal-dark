#!/usr/bin/env bash
# Passa a fábrica inteira pelo servidor de mentirinha. Não gasta nada.
set -uo pipefail
AQUI="$(cd "$(dirname "$0")/.." && pwd)"; PY="${PY:-python3}"; T="$(mktemp -d)"; P=8099
ffmpeg -nostdin -loglevel error -y -f lavfi -i testsrc2=s=360x640:r=24:d=4 -f lavfi -i sine=440:d=4 -c:v libx264 -preset ultrafast -pix_fmt yuv420p -c:a aac "$T/v.mp4"
ffmpeg -nostdin -loglevel error -y -i "$T/v.mp4" -frames:v 1 "$T/i.png"; ffmpeg -nostdin -loglevel error -y -f lavfi -i sine=300:d=4 "$T/a.mp3"
"$PY" "$AQUI/testes/google_falso.py" $P "$T/v.mp4" "$T/i.png" "$T/a.mp3" "$T/reg.jsonl" & SRV=$!; trap 'kill $SRV 2>/dev/null; rm -rf "$T"' EXIT; sleep 1
export ZE_SERVIDOR_TESTE="http://127.0.0.1:$P" ZE_ELEVEN_TESTE="http://127.0.0.1:$P" ZE_ESPERA=0.1 ZE_PAUSA=0.1
falhou=0
ok(){ if [ "$2" = "$3" ]; then echo "PASSOU  $1"; else echo "FALHOU  $1 (esperado $2, veio $3)"; falhou=1; fi; }
novo(){ rm -rf "$T/r"; mkdir "$T/r"; (cd "$AQUI" && tar c --exclude=saida --exclude=.git .) | tar x -C "$T/r"; cp "$T/r/modelos/google-teste.json" "$T/r/pedidos/atual.json"; export ZE_RAIZ="$T/r"; : > "$T/reg.jsonl"; }
roda(){ "$PY" "$T/r/scripts/gerar.py" > "$T/log.txt" 2>&1; echo $?; }
chamadas(){ grep -c interactions "$T/reg.jsonl"; }
edita(){ "$PY" - "$T/r/pedidos/atual.json" "$1" <<'E'
import json,sys; p,c=sys.argv[1:]; d=json.load(open(p)); exec(c); json.dump(d,open(p,'w'),ensure_ascii=False)
E
}
novo; unset GEMINI_API_KEY; ok "sem chave: para antes de chamar" "4 0" "$(roda) $(chamadas)"
export GEMINI_API_KEY=chave-de-teste ELEVENLABS_API_KEY=chave-de-teste
ok "pedido normal: 1 imagem e 1 clipe" "0 2" "$(roda) $(chamadas)"
B="$T/r/saida/teste-de-ligacao"; ok "arquivos salvos inteiros" "sim" "$(cmp -s "$B/clipes/ze-oi.mp4" "$T/v.mp4" && cmp -s "$B/imagens/ze-1.png" "$T/i.png" && echo sim)"
ok "gasto anotado" "0.1264" "$("$PY" -c "import csv;print(f\"{sum(float(l['usd']) for l in csv.DictReader(open('$T/r/saida/gastos.csv'))):.4f}\")")"
cp "$T/reg.jsonl" /tmp/ze-chamadas.jsonl
ok "repetir não paga de novo" "0 2" "$(roda) $(chamadas)"
"$PY" "$T/r/scripts/voz.py" > "$T/voz.txt" 2>&1; ok "voz fixa trocada" "0 sim" "$? $(cmp -s "$B/vozes/ze-oi.mp3" "$T/a.mp3" && echo sim)"; grep speech "$T/reg.jsonl" >> /tmp/ze-chamadas.jsonl
"$PY" "$T/r/scripts/voz.py" > "$T/voz.txt" 2>&1; ok "voz pronta não refaz" "1" "$(grep -c speech "$T/reg.jsonl")"
edita "d['clipes'][0]['prompt']+=' Mais perto.'"; ok "mudou o clipe: refaz só ele" "0 3" "$(roda) $(chamadas)"
novo; edita "d['teto_usd']=0.05"; ok "teto do pedido segura" "3 0" "$(roda) $(chamadas)"
novo; mkdir -p "$T/r/saida"; printf 'data,pedido,item,tipo,usd\n%s 10:00,x,y,clipes,29.95\n' "$(date +%Y-%m-%d)" > "$T/r/saida/gastos.csv"; ok "teto do mês segura" "3 0" "$(roda) $(chamadas)"
novo; edita "d['clipes'][0]['prompt']+=' OCUPADO'"; ok "Google ocupado: espera e consegue" "0 4" "$(roda) $(chamadas)"
novo; edita "d['clipes'][0]['prompt']+=' BLOQUEADO'"; ok "clipe recusado: avisa e salva o resto" "1 2 sim" "$(roda) $(chamadas) $([ -f "$T/r/saida/teste-de-ligacao/imagens/ze-1.png" ] && [ ! -f "$T/r/saida/teste-de-ligacao/clipes/ze-oi.mp4" ] && echo sim)"
novo; edita "d['imagens'][0]['prompt']+=' ERRO_SALDO'"; ok "saldo acabou: para na hora" "5 1" "$(roda) $(chamadas)"; grep "PARADO" "$T/log.txt"
novo; edita "d['imagens'][0]['prompt']+=' ERRO_CHAVE'"; ok "chave errada: para na hora" "5 1" "$(roda) $(chamadas)"; grep "PARADO" "$T/log.txt"
novo; edita "d['clipes'][0]['segundos']=22"; ok "pedido errado: nem começa" "2 0" "$(roda) $(chamadas)"
novo; edita "d.pop('clipes');d.pop('imagens');d['buscar']=[{'arquivo':'T1.mp4','url':'http://127.0.0.1:$P/v1beta/files/abc:download'}]"; ( unset GEMINI_API_KEY; roda > "$T/cod" ); ok "vidIQ: busca de graça, sem chave do Google" "0 sim" "$(cat "$T/cod") $(cmp -s "$T/r/saida/teste-de-ligacao/clipes/T1.mp4" "$T/v.mp4" && echo sim)"
novo; edita "d['buscar']=[{'arquivo':'T1.mp4','url':'https://site-estranho.com/x.mp4'}]"; ok "endereço desconhecido: recusa" "2 0" "$(roda) $(chamadas)"
novo; export ZE_PRAZO_MIN=-1; ok "passou do prazo: para e continua depois" "6 0" "$(roda) $(chamadas)"; unset ZE_PRAZO_MIN
# guardar e trazer, com um repositório local fazendo o papel do GitHub
git init -q --bare "$T/gh.git"; novo; roda >/dev/null; cd "$T/r"; git init -q -b ze-banana; git remote add origin "$T/gh.git"; export ZE_REMOTO="$T/gh.git"
bash scripts/trazer.sh >/dev/null 2>&1; bash scripts/guardar.sh >/dev/null 2>&1; bash scripts/guardar.sh >/dev/null 2>&1
ok "produção guardada num registro só" "1" "$(git -C "$T/gh.git" rev-list --count ze-saida)"
rm -rf saida; bash scripts/trazer.sh >/dev/null 2>&1; ok "produção volta igual" "sim" "$(cmp -s saida/teste-de-ligacao/clipes/ze-oi.mp4 "$T/v.mp4" && echo sim)"
git remote set-url origin "$T/nao-existe.git"; rm -rf saida; bash scripts/trazer.sh >/dev/null 2>&1; ok "sem consulta, não segue (não apaga nada)" "1" "$?"
exit $falhou
