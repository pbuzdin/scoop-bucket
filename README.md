# scoop-bucket

Scoop bucket for Velta tools. Currently provides `velta-cli` (Velta CLI and TUI
for Windows x86_64).

```powershell
scoop bucket add pbuzdin https://github.com/pbuzdin/scoop-bucket
scoop install velta-cli
```

The manifest in `bucket/velta-cli.json` is updated automatically from the
newest stable `cli-vX.Y.Z` GitHub Release of
[pbuzdin/velta](https://github.com/pbuzdin/velta) by
`.github/workflows/update.yml` (runs every 20 minutes and on manual dispatch).
