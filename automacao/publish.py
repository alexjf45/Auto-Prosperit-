#!/usr/bin/env python3
"""Publica um carrossel no Instagram da loja pela API oficial da Meta (Graph API).

Uso:
  python3 automacao/publish.py --check
      Só confere a chave e descobre a Página e o Instagram ligados a ela.
  python3 automacao/publish.py --recentes
      Lista legenda e data dos últimos 30 posts do perfil (para não repetir assunto).
  python3 automacao/publish.py automacao/posts/AAAA-MM-DD
      Publica slide-01.png ... slide-NN.png com a legenda de legenda.txt
      e grava o resultado em publicado.json na mesma pasta.

A chave (token de acesso da PÁGINA do Facebook ligada ao Instagram) não fica
no código: o proxy da sessão do Claude a coloca no cabeçalho Authorization de
toda requisição para graph.facebook.com. Fora do Claude, defina META_TOKEN.

Fluxo:
  1. Cada PNG sobe para a Página como foto NÃO publicada (não aparece no
     Facebook); a API devolve um link público da imagem.
  2. Cada link vira um item de carrossel no Instagram.
  3. Cria o contêiner do carrossel com a legenda, espera ficar pronto e publica.
  4. Apaga as fotos temporárias da Página.
"""
import glob
import json
import os
import sys
import time

import requests

VERSION = os.environ.get("GRAPH_VERSION", "v23.0")
API = f"https://graph.facebook.com/{VERSION}"
# Dentro do Claude o proxy troca este valor pela chave real salva no ambiente.
TOKEN = os.environ.get("META_TOKEN", "placeholder-substituido-pelo-proxy")
S = requests.Session()
S.headers["Authorization"] = f"Bearer {TOKEN}"


class GraphError(RuntimeError):
    pass


def call(method, path, **kw):
    r = S.request(method, f"{API}/{path}", timeout=120, **kw)
    try:
        data = r.json()
    except ValueError:
        raise GraphError(f"{method} {path}: HTTP {r.status_code} {r.text[:300]}")
    if r.status_code >= 400 or "error" in data:
        err = data.get("error", {})
        raise GraphError(f"{method} {path}: {err.get('message', data)} (code {err.get('code')}, subcode {err.get('error_subcode')})")
    return data


def discover():
    """Devolve (page_id, ig_user_id, ig_username) a partir da chave."""
    page_id = os.environ.get("FB_PAGE_ID")
    ig_id = os.environ.get("IG_USER_ID")
    if page_id and ig_id:
        return page_id, ig_id, None
    me = call("GET", "me", params={"fields": "id,name,instagram_business_account{id,username}"})
    iba = me.get("instagram_business_account")
    if not iba:
        raise GraphError(
            "A chave salva não é de uma Página com Instagram profissional ligado. "
            "Gere um token de acesso da PÁGINA (não do usuário) com as permissões "
            "pages_show_list, pages_read_engagement, pages_manage_posts, "
            "instagram_basic e instagram_content_publish."
        )
    return me["id"], iba["id"], iba.get("username")


def upload_temp_photo(page_id, png):
    with open(png, "rb") as f:
        ph = call("POST", f"{page_id}/photos", data={"published": "false", "temporary": "true"},
                  files={"source": (os.path.basename(png), f, "image/png")})
    info = call("GET", ph["id"], params={"fields": "images"})
    best = max(info["images"], key=lambda im: im.get("width", 0))
    return ph["id"], best["source"]


def wait_ready(container_id, label):
    for _ in range(60):
        st = call("GET", container_id, params={"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            raise GraphError(f"{label}: contêiner com status {code}: {st.get('status')}")
        time.sleep(5)
    raise GraphError(f"{label}: contêiner não ficou pronto em 5 minutos")


def publish(folder):
    slides = sorted(glob.glob(os.path.join(folder, "slide-*.png")))
    if not 2 <= len(slides) <= 10:
        raise SystemExit(f"Esperava de 2 a 10 slides em {folder}, achei {len(slides)}.")
    caption_path = os.path.join(folder, "legenda.txt")
    caption = open(caption_path, encoding="utf-8").read().strip()
    if len(caption) > 2200:
        raise SystemExit(f"Legenda com {len(caption)} caracteres; o Instagram aceita até 2.200.")
    if caption.count("#") > 30:
        raise SystemExit("Legenda com mais de 30 hashtags; o Instagram recusa.")
    done = os.path.join(folder, "publicado.json")
    if os.path.exists(done):
        raise SystemExit(f"Este post já foi publicado ({done}). Nada a fazer.")

    page_id, ig_id, user = discover()
    print(f"Página {page_id} -> Instagram {ig_id} (@{user})")
    temp = []
    try:
        children = []
        for png in slides:
            pid, url = upload_temp_photo(page_id, png)
            temp.append(pid)
            c = call("POST", f"{ig_id}/media", data={"image_url": url, "is_carousel_item": "true"})
            children.append(c["id"])
            print(f"  item pronto: {os.path.basename(png)}")
        for cid in children:
            wait_ready(cid, "item")
        car = call("POST", f"{ig_id}/media", data={
            "media_type": "CAROUSEL", "children": ",".join(children), "caption": caption})
        wait_ready(car["id"], "carrossel")
        pub = call("POST", f"{ig_id}/media_publish", data={"creation_id": car["id"]})
        media = call("GET", pub["id"], params={"fields": "permalink,timestamp"})
        result = {"media_id": pub["id"], "permalink": media.get("permalink"),
                  "timestamp": media.get("timestamp"), "instagram": user}
        with open(done, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print("PUBLICADO:", result.get("permalink"))
        return result
    finally:
        for pid in temp:
            try:
                call("DELETE", pid)
            except GraphError as e:
                print("aviso: não apaguei a foto temporária", pid, e, file=sys.stderr)


if __name__ == "__main__":
    try:
        if len(sys.argv) == 2 and sys.argv[1] == "--check":
            page_id, ig_id, user = discover()
            print(json.dumps({"page_id": page_id, "ig_user_id": ig_id, "instagram": user}, ensure_ascii=False))
            lim = call("GET", f"{ig_id}/content_publishing_limit", params={"fields": "quota_usage,config"})
            print("limite de publicação:", json.dumps(lim.get("data", lim), ensure_ascii=False))
        elif len(sys.argv) == 2 and sys.argv[1] == "--recentes":
            _, ig_id, _ = discover()
            media = call("GET", f"{ig_id}/media", params={"fields": "timestamp,caption,permalink", "limit": 30})
            for m in media.get("data", []):
                first = (m.get("caption") or "").strip().splitlines()[:1]
                print(m.get("timestamp", "")[:10], "|", first[0][:140] if first else "(sem legenda)")
        elif len(sys.argv) == 2:
            publish(sys.argv[1])
        else:
            raise SystemExit(__doc__)
    except GraphError as e:
        print("ERRO NA API DA META:", e, file=sys.stderr)
        sys.exit(3)
