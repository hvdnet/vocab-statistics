# HVDNet Vocabularies Directory

Each vocabulary is maintained in its own subdirectory under `vocabs/`:

```text
vocabs/
├── statistics/
│   ├── statistics.ttl        # Active/latest Descriptive Statistics vocabulary
│   └── versions/             # Optional frozen release snapshots (e.g. v0.1.0.ttl)
└── qsv-statistics/
    ├── qsv-statistics.ttl    # Active/latest QSV Statistics vocabulary
    └── versions/             # Optional frozen release snapshots (e.g. v0.1.0.ttl)
```

## Versioning Options

Vocabularies support three complementary versioning mechanisms:

1. **In-file RDF metadata (always required)**
   Each `skos:ConceptScheme` declares:
   - `owl:versionInfo` (SemVer string, e.g. `"0.1.0-draft"`, `"1.0.0"`)
   - `dct:created` and `dct:modified` (`xsd:date`)
   - Optionally `owl:versionIRI` when publishing an immutable versioned URI.

2. **Git tags (recommended for releases)**
   Tag releases per vocabulary, e.g.:
   - `statistics-v0.1.0`
   - `qsv-statistics-v0.1.0`

3. **Frozen snapshots in `versions/` (optional)**
   When you need side-by-side historical `.ttl` files (for example, to serve an older release in Skosmos alongside the latest version), save a snapshot as `vocabs/<name>/versions/vX.Y.Z.ttl` and give its `skos:ConceptScheme` a distinct `owl:versionIRI` / Skosmos graph URI so it does not collide with the active file.
