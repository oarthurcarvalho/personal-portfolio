"""Gera o site estático em build/ a partir do conteúdo publicado no Wagtail.

Uso: python manage.py exportar_site [--saida build]
"""
import re
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.test import Client, override_settings
from wagtail.models import Page, Site

MEDIA_RE = re.compile(r"/media/[^\"'\s,?#)]+")
LINK_RE = re.compile(r"""(?:href|src)=["'](/[^"'#?]*)""")


class Command(BaseCommand):
    help = "Gera o site estático em build/ a partir das páginas publicadas."

    def add_arguments(self, parser):
        parser.add_argument("--saida", default="build")

    def handle(self, *args, **options):
        out = Path(options["saida"]).resolve()
        shutil.rmtree(out, ignore_errors=True)
        out.mkdir(parents=True)

        site = Site.objects.get(is_default_site=True)
        client = Client(HTTP_HOST=site.hostname)

        with override_settings(DEBUG=False):
            urls = self.collect_urls()
            for url in sorted(urls):
                self.save(client, url, out, expected=200)
            # 404.html na raiz: o GitHub Pages usa esse arquivo sozinho
            self.save(client, "/__pagina-inexistente__/", out, expected=404,
                      dest=out / "404.html")

        (out / "robots.txt").write_text(
            f"User-agent: *\nAllow: /\nSitemap: {site.root_url}/sitemap.xml\n",
            encoding="utf-8",
        )
        self.copy_static(out)
        self.copy_media(out)
        self.check_links(out)
        self.stdout.write(self.style.SUCCESS(f"{len(urls)} páginas exportadas para {out}"))

    def collect_urls(self):
        urls = {"/sitemap.xml"}
        pages = Page.objects.live().public().filter(depth__gt=1).specific()
        for page in pages:
            url = page.get_url()
            if not url:
                continue
            urls.add(url)
            if hasattr(page, "num_pages"):  # listas paginadas (PaginatedIndexMixin)
                for n in range(2, page.num_pages() + 1):
                    urls.add(page.page_url(n))
        return urls

    def save(self, client, url, out, expected, dest=None):
        resp = client.get(url)
        if resp.status_code != expected:
            raise CommandError(f"{url} respondeu {resp.status_code} (esperado {expected})")
        if dest is None:
            dest = out / url.lstrip("/")
            if url.endswith("/"):
                dest = dest / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(resp.content)
        self.stdout.write(f"  {url}")

    def copy_static(self, out):
        for folder in settings.STATICFILES_DIRS:
            shutil.copytree(folder, out / "static", dirs_exist_ok=True)

    def copy_media(self, out):
        """Copia só os arquivos de /media/ citados nas páginas (versões geradas e PDFs)."""
        media_root = Path(settings.MEDIA_ROOT)
        used = set()
        for f in list(out.rglob("*.html")) + list(out.rglob("*.xml")):
            used.update(MEDIA_RE.findall(f.read_text(encoding="utf-8")))
        missing = []
        for url in sorted(used):
            src = media_root / url.removeprefix("/media/")
            if not src.exists():
                missing.append(url)
                continue
            dst = out / url.lstrip("/")
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
        if missing:
            raise CommandError("Arquivos de mídia não encontrados:\n" + "\n".join(missing))

    def check_links(self, out):
        """Falha se alguma página aponta para um caminho interno que não foi gerado."""
        broken = set()
        for f in out.rglob("*.html"):
            for link in LINK_RE.findall(f.read_text(encoding="utf-8")):
                if link.startswith("//"):
                    continue
                target = out / link.lstrip("/")
                if link.endswith("/"):
                    target = target / "index.html"
                if not target.exists():
                    broken.add(f"{f.relative_to(out)} -> {link}")
        if broken:
            raise CommandError("Links quebrados:\n" + "\n".join(sorted(broken)))
