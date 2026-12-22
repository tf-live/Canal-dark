#!/usr/bin/env python3
"""Ponte de envio ao vidIQ (ver motor/PONTE_VIDIQ.md).

Deixa o video (em partes de ate 90 MB) e/ou a thumbnail no ramo privado "envios",
dispara o workflow "Enviar video ao vidIQ" e espera ele terminar.

Uso:
  python3 motor/enviar_vidiq.py --video final.mp4 --cmd comando.sh
  python3 motor/enviar_vidiq.py --thumb thumb.jpg --img-url "https://mcp.vidiq.com/mcp/uploads/images/..."
  (os dois juntos tambem funcionam)

--cmd: arquivo com o comando EXATO que o vidiq_video_upload(localFile) devolveu,
       pedido com path=/tmp/envio/<nome do video> e sizeBytes = tamanho do arquivo.
"""
import argparse, base64, glob, hashlib, json, os, shlex, shutil, subprocess, sys, tempfile, time

REPO = "tf-live/Canal-dark"
CLONE = "/home/claude/canal-dark"
PARTE = 90 * 1024 * 1024


def sh(*a, **kw):
    return subprocess.run(a, check=True, text=True, capture_output=True, **kw).stdout.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video")
    ap.add_argument("--cmd")
    ap.add_argument("--thumb")
    ap.add_argument("--img-url")
    ap.add_argument("--clone", default=CLONE)
    ap.add_argument("--seco", action="store_true", help="prepara e confere, sem enviar")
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
        "# Envios\n\nRamo privado usado pela automacao \"Enviar video ao vidIQ\". "
        "Guarda so os arquivos da vez e e substituido a cada envio.\n")

    if a.seco:
        print("teste seco ok:", sorted(os.listdir(tmp)))
        shutil.rmtree(tmp, ignore_errors=True)
        return
    remoto = sh("git", "-C", a.clone, "remote", "get-url", "origin")
    sh("git", "init", "-q", cwd=tmp)
    sh("git", "checkout", "-q", "--orphan", "envios", cwd=tmp)
    sh("git", "add", "-A", cwd=tmp)
    sh("git", "-c", "user.name=Claude", "-c", "user.email=noreply@anthropic.com",
       "commit", "-q", "-m", "Envio da vez", cwd=tmp)
    subprocess.run(["git", "-c", "push.negotiate=true", "push", "-q", "-f", remoto, "envios"],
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
    shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(0 if r["conclusion"] == "success" else 1)


if __name__ == "__main__":
    main()
