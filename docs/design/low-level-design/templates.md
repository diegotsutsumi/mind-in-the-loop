# Templates low-level design

*Living current understanding. Owned by the MITL team.*

## Implemented by

`plugin/mitl/domain.py`, `plugin/mitl/schema.py`.

## Why it exists

Encapsulates domain-specific work outcome definitions.

## Mental model

Versioned YAML definition with anchors and tests, validated on install.

## Notes

- Domain authors own templates, not MITL maintainers.
