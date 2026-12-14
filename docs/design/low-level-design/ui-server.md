# UI Server low-level design

*Living current understanding. Owned by the MITL team.*

## Implemented by

`plugin/mitl/ui.py` (to be created).

## Why it exists

Serves local web UI for traces, readings and record.

## Mental model

Simple HTTP server on localhost, reads from Store via Runtime socket, renders static HTML.

## Notes

- No authentication needed for localhost.
- Data never leaves machine.
