# Recipe catalog

`recipes.json` is the machine-readable catalog: **48 original recipes,
8 categories × 6**.

Categories: `rhythm`, `pitch-harmony`, `timbre-spectrum`, `voice-qc`,
`structure-segmentation`, `mix-loudness`, `edit-cues`, `comparison`.

## Schema

Top level: `name`, `version`, `engine`, `recipe_count`, `categories`,
`recipes[]`.

Each recipe:

| Field | Meaning |
|---|---|
| `id` | Stable kebab-case identifier; cite it in reports |
| `name` | Human-readable title |
| `category` | One of the 8 categories |
| `question_it_answers` | The edit question this recipe settles |
| `librosa_api` | Real librosa functions used, e.g. `librosa.beat.beat_track` |
| `inputs` | What to feed it (note mono/stereo and sample rate) |
| `outputs` | What it returns |
| `agent_decision` | How the measurement changes the edit |
| `pitfalls` | How it misleads, and what to check |
| `cost` | `fast`, `medium` or `heavy` compute |

## Rules

- Recipes describe *decisions*, not just functions. If a measurement would
  not change the edit, do not run it.
- `librosa_api` names are the public librosa API (dependency, ISC licence,
  McFee et al. 2015, librosa.org). No librosa code or docs text is copied
  here; this pack is not affiliated with the librosa project.
- Tempo/key/pitch outputs are estimates. A recipe that returns one must be
  reported with method and likely error.
- Adding a recipe: keep 6 per category or bump `version`, keep ids unique,
  and regenerate `docs/recipe-catalog.md` + `docs/index.html` so counts match
  everywhere.
