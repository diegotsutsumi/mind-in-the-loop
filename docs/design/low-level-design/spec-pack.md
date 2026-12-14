# Spec Pack low-level design

*Living current understanding. Owned by the MITL team.*

## Implemented by

`plugin/spec/`, `plugin/mitl/spec.py`.

## Why it exists

Versioned machine-readable form of Foundations and prompts.

## Mental model

Immutable directory per version with manifests and JSON schemas. Runtime loads spec by version.

## Notes

- Changes to Foundations require a new spec version.
