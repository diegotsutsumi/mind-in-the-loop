# Document templates

*Living current understanding.*

The rules every document in this repository follows, and one template per kind of document. Read
this before writing or reviewing any document here.

## Contents

`doc-templates/` mirrors the repository tree: the templates for documents under `<folder>/` live in
`doc-templates/<folder>/`, with a README saying what each kind is for and what belongs in it.

| Folder | Kinds | Guide |
| --- | --- | --- |
| `design/` | HLD, LLD, feature | [doc-templates/design/](design/README.md) |
| `proposals/` | proposal | [doc-templates/proposals/](proposals/README.md) |

A folder of the repository with no row has no template yet; its template is written with its first
document. Until then, its documents follow the rules on this page.

## Metadata

Every document opens with its title, then one italic metadata line that says how to read it and
who may change it:

```markdown
# <Title>

*<Living current understanding | Point in time understanding, YYYY-MM-DD>. Owned by the <team>
team; <who may change it, when that is narrower than the owner>.*
```

- **Living current understanding:** kept true as the system changes; read it as the current
  state.
- **Point in time understanding:** true on the date given and never updated afterwards; read it
  as a record, not as the current state.

Every document under a folder is of one kind, and the folder's README says which, so a reader
knows how to read any document in it before opening it. Every document under `doc-templates/` is
a living current understanding.

## Structure

- A template fixes a document's sections and their order. Keep every section the template does
  not mark optional, and add none at the top level.
- Every template says, in its guide, what the kind of document answers, what belongs in it and
  what does not.
- Diagrams are Mermaid.
- No document restates what the code owns: API specifications, signatures, field lists, enum
  members, config values. Name the file or symbol that owns the fact instead.

## Writing a document

1. Read the guide of the folder the document goes in.
2. Copy the template to the path the guide gives. File names are lower-case-hyphenated.
3. Replace every `<placeholder>`. Links in a template are relative to the path the document
   lives at, not to `doc-templates/`, so they resolve only once copied.

## Adding a kind of document

Add the template under `doc-templates/<folder>/`, add or extend that folder's guide, and add the
folder's row to [Contents](#contents), in the same PR as the first document of that kind.
