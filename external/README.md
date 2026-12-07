# External Vocabularies

This directory manages external vocabularies referenced by or pulled into HVDNet Vocabularies.

## Two Integration Options

1. **Reference-only (`mode: reference`)**
   - Declare the external `@prefix` in your vocabulary `.ttl` file.
   - Link concepts using SKOS mapping properties (`skos:exactMatch`, `skos:closeMatch`, `skos:broadMatch`, `skos:narrowMatch`, `skos:relatedMatch`) or `rdfs:seeAlso`.
   - Register the prefix and namespace in `external/sources.yaml` for documentation.

2. **Pull / Cache (`mode: pull`)**
   - Add the source URL and format to `external/sources.yaml` with `mode: pull`.
   - Run the fetch script to download and normalize the vocabulary to Turtle in `external/cache/`:

     ```bash
     uv run utils/fetch_external.py
     ```

   - Cached files in `external/cache/*.ttl` are gitignored so they do not pollute Git history, while remaining available locally for:
     - Crosswalk target verification
     - Loading into Apache Jena Fuseki / Skosmos so external concept labels resolve in the UI (see `skosmos-config.ttl`)

## Useful Commands

```bash
# List configured external vocabularies
uv run utils/fetch_external.py --list

# Pull all vocabularies configured with mode: pull
uv run utils/fetch_external.py

# Pull a specific vocabulary by id (even if mode is reference, if url is set)
uv run utils/fetch_external.py --name ddi-summary-statistic-type
```
