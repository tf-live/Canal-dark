#!/usr/bin/env python3
"""Ponte de envio ao vidIQ (ver motor/PONTE_VIDIQ.md).

Deixa o video (em partes de ate 90 MB) e/ou a thumbnail no ramo "envios",
dispara o workflow "Enviar video ao vidIQ", espera ele terminar e esvazia o ramo:
o repositorio e publico, e video que ainda nao estreou nao pode ficar exposto la.

Uso:
  python3 motor/enviar_vidiq.py --video final.mp4 --cmd comando.sh --laudo saida/<video>/laudo.json
  python3 motor/enviar_vidiq.py --thumb thumb.jpg --img-url "https://mcp.vidiq.com/mcp/uploads/images/..."
  (os dois juntos tambem funcionam)

--cmd: arquivo com o comando EXATO que o vidiq_video_upload(localFile) devolveu,
       pedido com path=/tmp/envio/<nome do video> e sizeBytes = tamanho do arquivo.
--laudo: laudo de som do VanHalen (vanhalen/laudo.py) deste mesmo arquivo. Sem LIBERADO o video nao sai.
--pronto-antes: so para video que ja estava pronto em 25/12/2026, antes da mesa de som. Diga qual.
"""
import argparse, base64, glob, hashlib, json, os, shlex, shutil, subprocess, sys, tempfile, time

REPO = "tf-live/Canal-dark"
CLONE = "/home/claude/canal-dark"
PARTE = 90 * 1024 * 1024


def sh(*a, **kw):
    return subprocess.run(a, check=True, text=True, capture_output=True, **kw).stdout.strip()


def confere_som(a, nome, sha):
    """regra do Tiago (25/12/2026): todo video novo passa pelo VanHalen; os que ja estavam prontos ficam como estao"""
    if a.pronto_antes:
        print(f"som: {nome} ja estava pronto antes da mesa ({a.pronto_antes})")
        return
    if not a.laudo:
        sys.exit("Falta o laudo de som: rode vanhalen/laudo.py neste arquivo e passe --laudo. "
                 "Se o video ja estava pronto em 25/12/2026, use --pronto-antes.")
    d = json.load(open(a.laudo, encoding="utf-8"))
    if d.get("veredito") != "LIBERADO":
        sys.exit(f"O laudo de som diz {d.get('veredito')}. Veja {a.laudo} e volte para a mesa.")
    if d.get("sha256") != sha:
        sys.exit(f"O laudo e de outro arquivo ({d.get('arquivo')}). Rode o laudo no video que vai ser enviado.")
    print("som: LIBERADO pelo laudo,", ", ".join(f"{k} {v}" for k, v in list(d["medidas"].items())[:3]))


def esvazia(tmp, remoto):
    """o repositorio e publico desde 30/12/2026: depois de entregue, o video sai do ramo. Se falhar, o envio continua valendo"""
    try:
        for f in os.listdir(tmp):
            if f not in (".git", "LEIA-ME.md"):
                os.remove(os.path.join(tmp, f))
        sh("git", "add", "-A", cwd=tmp)
        sh("git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com",
           "commit", "-q", "--amend", "-m", "Envio entregue", cwd=tmp)
        sh("git", "push", "-q", "-f", remoto, "envios", cwd=tmp)
        print("ramo envios esvaziado")
    except (OSError, subprocess.CalledProcessError) as erro:
        print("AVISO: o ramo envios continua com os arquivos:", getattr(erro, "stderr", "") or erro)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video")
    ap.add_argument("--cmd")
    ap.add_argument("--thumb")
    ap.add_argument("--img-url")
    ap.add_argument("--clone", default=CLONE)
    ap.add_argument("--seco", action="store_true", help="prepara e confere, sem enviar")
    ap.add_argument("--laudo", help="laudo.json do som, feito em cima deste mesmo arquivo")
    ap.add_argument("--pronto-antes", help="video que ja estava pronto em 25/12/2026: diga qual")
    a = ap.parse_args()
    if not (a.video and a.cmd) and not (a.thumb and a.img_url):
        sys.exit("Passe --video com --cmd, e/ou --thumb com --img-url")

    entradas = {"ramo": "envios"}
    tmp = tempfile.mkdtemp(prefix="envios-")
    if a.video:
        nome = os.path.basename(a.video)
        tam = os.path.getsize(a.video)
        cmd = open(a.cmd, encoding="utf-8").read().strip()
        args = shlex.split(cmd)
        if args[4] != f"/tmp/envio/{nome}" or args[5] != str(tam):
            sys.exit(f"O comando do vidIQ nao bate: pede {args[4]} com {args[5]} bytes; "
                     f"o arquivo e /tmp/envio/{nome} com {tam} bytes. Peca outro comando.")
        h = hashlib.sha256()
        partes = []
        with open(a.video, "rb") as f:
            n = 0
            while True:
                bloco = f.read(PARTE)
                if not bloco:
                    break
                h.update(bloco)
                p = f"{nome}.part-{n:02d}"
                open(os.path.join(tmp, p), "wb").write(bloco)
                partes.append(p)
                n += 1
        confere_som(a, nome, h.hexdigest())
        json.dump({"arquivo": nome, "tamanho": tam, "sha256": h.hexdigest(), "partes": partes},
                  open(os.path.join(tmp, "manifesto.json"), "w"), indent=1)
        entradas.update(arquivo=nome, cmd_b64=base64.b64encode(cmd.encode()).decode())
        print(f"video: {nome} ({tam / 1e6:.1f} MB, {len(partes)} parte(s))")
    if a.thumb:
        shutil.copy(a.thumb, os.path.join(tmp, os.path.basename(a.thumb)))
        entradas.update(imagem=os.path.basename(a.thumb),
                        img_url_b64=base64.b64encode(a.img_url.encode()).decode())
        print(f"thumbnail: {os.path.basename(a.thumb)}")
    open(os.path.join(tmp, "LEIA-ME.md"), "w").write(
        "# Envios\n\nRamo de passagem da automacao \"Enviar video ao vidIQ\". "
        "So tem arquivo durante um envio; no fim ele e esvaziado.\n")

    if a.seco:
        print("teste seco ok:", sorted(os.listdir(tmp)))
        shutil.rmtree(tmp, ignore_errors=True)
        return
    remoto = sh("git", "-C", a.clone, "remote", "get-url", "origin")
    sh("git", "init", "-q", cwd=tmp)
    sh("git", "checkout", "-q", "--orphan", "envios", cwd=tmp)
    for k, v in (("core.compression", "0"), ("pack.compression", "0"), ("core.bigFileThreshold", "1m"), ("pack.window", "0"), ("http.postBuffer", "524288000")):
        sh("git", "config", k, v, cwd=tmp)  # video ja e comprimido: sem isso o git perde minutos tentando apertar
    sh("git", "add", "-A", cwd=tmp)
    sh("git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com",
       "commit", "-q", "-m", "Envio da vez", cwd=tmp)
    subprocess.run(["git", "push", "-q", "-f", remoto, "envios"],
                   cwd=tmp, check=True, capture_output=True, text=True)
    print("ramo envios atualizado")

    antes = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 5))
    campos = ["-X", "POST", "-f", "ref=main"] + sum((["-f", f"inputs[{k}]={v}"] for k, v in entradas.items()), [])
    sh("gh", "api", f"repos/{REPO}/actions/workflows/enviar_vidiq.yml/dispatches", *campos)
    rid = None
    for _ in range(30):
        time.sleep(4)
        runs = json.loads(sh("gh", "api", f"repos/{REPO}/actions/workflows/enviar_vidiq.yml/runs?per_page=5"))
        novos = [r for r in runs["workflow_runs"] if r["created_at"] >= antes]
        if novos:
            rid = novos[0]["id"]
            break
    if not rid:
        sys.exit("O workflow nao apareceu")
    print("workflow:", rid)
    while True:
        r = json.loads(sh("gh", "api", f"repos/{REPO}/actions/runs/{rid}"))
        if r["status"] == "completed":
            break
        time.sleep(8)
    jobs = json.loads(sh("gh", "api", f"repos/{REPO}/actions/runs/{rid}/jobs"))
    for s in jobs["jobs"][0]["steps"]:
        print(f"  {s['name']}: {s['conclusion']}")
    print("resultado:", r["conclusion"])
    esvazia(tmp, remoto)
    shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(0 if r["conclusion"] == "success" else 1)


if __name__ == "__main__":
    main()
