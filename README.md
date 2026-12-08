# Pixelloid — Chronicles in Shadow & Gold

Public archive of three illuminated, period interactive browser chronicles.

**GitHub:** https://github.com/avinashpeyyety/pixelloid  
**Live Archive:** https://avinashpeyyety.github.io/pixelloid/

> Kids interactive projects (`kids-grok`, `chocolate-dance`) and the DevBot/AnnaBot feature-build intake (including Chacha Chaudhary comic segments) have moved to [`avinashpeyyety/pixelloid-kids`](https://github.com/avinashpeyyety/pixelloid-kids).  
> Cosmos lives in [`avinashpeyyety/einstein-math`](https://avinashpeyyety.github.io/einstein-math/cosmos/).

## Chronicles

| Folio | Chronicle | Path | Live |
|-------|-----------|------|------|
| **I** | **Mahābhārata** | [`mahabharata/`](mahabharata/) | […/pixelloid/mahabharata/](https://avinashpeyyety.github.io/pixelloid/mahabharata/) |
| **II** | **Mārkaṇḍeya Purāṇa** | [`markandeya/`](markandeya/) | […/pixelloid/markandeya/](https://avinashpeyyety.github.io/pixelloid/markandeya/) |
| **III** | **Shivaji** | [`shivaji/`](shivaji/) | […/pixelloid/shivaji/](https://avinashpeyyety.github.io/pixelloid/shivaji/) |

Root [`index.html`](index.html) is the archive landing page.

## Local

```bash
cd pixelloid
python3 -m http.server 8767
# http://127.0.0.1:8767/
# http://127.0.0.1:8767/mahabharata/
# http://127.0.0.1:8767/markandeya/
# http://127.0.0.1:8767/shivaji/
```

## Deploy

Push `main` → GitHub Pages via [`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml).

## Desktop tooling (MacBook Air)

Production apps for asset pipelines — see [`TOOLING.md`](TOOLING.md).

## License

PolyForm Noncommercial 1.0.0 — see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
