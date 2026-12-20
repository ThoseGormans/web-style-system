# Build the 60-second explainer

This optional Remotion project authors the [Web Style System explainer](../../docs/video/README.md). It is separate from the installable skill and adds no dependency to its runtime helpers. The graphics and report example are fictional Cedar Studio material.

Use Node.js 24 and pnpm 11.25.0 (the tested versions). From this folder:

```sh
pnpm install --frozen-lockfile --ignore-scripts
pnpm dev
```

The Studio previews the narrated `WebStyleSystem` composition and the preserved `WebStyleSystemSilent` version: 1920 × 1080, 30 fps, 1800 frames. Scene timing and appearance are in [`src/Composition.tsx`](src/Composition.tsx); the narrated composition plays `public/audio/linkedin-mix.m4a`. The project uses a hoisted dependency layout and Webpack to avoid long Windows dependency paths. Rendering uses Remotion's own bundled browser; let the CLI obtain it from its official source.

```sh
pnpm lint
pnpm render
```

The render script writes `docs/video/web-style-system-linkedin-60s.mp4` from the repository root. `pnpm render:silent` targets the original silent master. Both request H.264/8-bit 4:2:0 for broad playback support; probe each finished export for its actual pixel/color-range metadata. Existing output is not overwritten by default: select a new output path or deliberately approve replacement when iterating. Keep the sidecar captions and storyboard aligned with timeline changes.

The LinkedIn version contains a local neural voice and an original instrumental score. [Audio sources and recreation steps](../../docs/video/AUDIO-SOURCES.md) document the model/runtime licenses, fixed music seed, verified model hashes and separate optional Python environment. Uncompressed WAVs, downloaded models and working reports stay outside the published package; the compact finished mix is included for normal video rendering.

To remake the audio, generate the eight measured narration clips, run `scripts/compose-music.py`, and use `scripts/finish-linkedin.py --script <voice-directory>/timing.json`. The finisher places speech in each scene, ducks music beneath it, normalizes the mix, creates matching SRT captions and copies the silent master's video stream into a new MP4 without re-encoding. It refuses existing video/audio/work outputs; select fresh `--output`, `--audio-output` and `--work-dir` paths when iterating. The reviewed delivery targets approximately −16 LUFS integrated loudness with peak headroom and 48 kHz stereo AAC.

The lock includes security overrides for `ws` 8.23.0 ([GHSA-37g9-w4hg-h9qr](https://github.com/advisories/GHSA-37g9-w4hg-h9qr)) and affected `semver` 7 versions at 7.8.6 ([GHSA-rfgr-cjwv-66j6](https://github.com/advisories/GHSA-rfgr-cjwv-66j6)). Remotion's CLI, Studio and Studio Server otherwise pin semver 7.5.3. The semver override preserves the separate, patched 6.3.2 consumers. Review both overrides when upgrading Remotion and regenerate the lockfile together with any override change.

Before merging a dependency change, run `pnpm audit`, `pnpm lint` and `pnpm build` against the frozen lockfile installation. The December 20, 2026 audit reported zero known vulnerabilities after the semver update.

Inspect settled scenes and transitions in the actual exported MP4. A successful render or TypeScript check alone does not verify typography, cropping, readability or playback. Do not replace fictional artwork with private application captures.

Authored project code and artwork use the repository's MIT license. Remotion and its dependencies retain their own licenses; consult [Remotion's licensing](https://www.remotion.dev/docs/license/pricing) before using its tools in another organization. No paid media service, hosted renderer or automatic deployment is configured here.
