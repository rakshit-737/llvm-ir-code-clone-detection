# Research Website — LLVM IR-Based Code Clone Detection

Interactive technical publication built with **React 18 + TypeScript + Vite 6**, deployed automatically to GitHub Pages at:

**`https://rakshit-737.github.io/llvm-ir-code-clone-detection/`**

## Local Development

```bash
cd website
npm install
npm run dev
```

## Regenerating Data from Pipeline Outputs

Every C snippet, LLVM IR listing, CFG topology, similarity score, and ML metric displayed on the site is exported directly from the repository artifacts into `src/data/projectData.json`:

```bash
# From the repository root (after running python main.py --all --extended)
python website/scripts/export_data.py
```

## Production Build

```bash
cd website
npm run build
npm run preview
```

Vite outputs the static bundle to `website/dist/` with `base: '/llvm-ir-code-clone-detection/'`.

## Deployment (GitHub Pages)

The repository includes `.github/workflows/pages.yml`, which builds `website/` on every push to `main` touching `website/**` and deploys `website/dist/` via `actions/deploy-pages@v4`. Enable **Settings → Pages → Source: GitHub Actions** once on the repository.
