# Recipe Roulette

Recipe Roulette picks a recipe from around the world for you to cook: at random, by genre, or by dish. It has flavor filters, cook times, diet swaps, a week plan and Bay Area store maps.

Open it at https://coltonliu01-ui.github.io/recipe-roulette/ on any device. On a phone, use Add to Home Screen to keep it like an app; it also works offline.

The site is built from the same files as the Claude version with `tools/build_site.py`.

## Updating
`src/` holds the source files that are also published as the Claude artifact. After changing them, publish them to the artifact and run `python3 tools/build_site.py src .` from the repository root, then commit and push. GitHub Pages serves the root.
