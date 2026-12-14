# Keep my secrets out of Mind in the Loop

*Living current understanding. Owned by the mind-in-the-loop team; agents never change it as part of a code task.*

Serves: Person

## Press release

### Credentials in a session are now removed before Mind in the Loop stores or reads them

Keys, tokens and credentials that appear in a session are replaced before anything is kept or sent to a model.

The person works as usual, pasting a key or reading a config file, and Mind in the Loop never keeps the secret itself.

Today, any tool that records a session records the secrets in it.

Now the person does not have to scrub their session for Mind in the Loop.

"A thinking coach has no business holding your keys." — owner, Mind in the Loop

To get started, nothing: secrets are removed from the first event.

"I pasted a token by mistake; the stored session shows a placeholder." — Person

## Acceptance criteria

### AC-1: Common secrets never stored

- **Given:** a session event contains a private key, cloud key, source-hosting token, model API key, chat token or signed web token
- **Then:** the stored event and every model call carry a placeholder instead

## Validation

| Criterion | Evidence it holds |
| --- | --- |
| AC-1 | Captured events seeded with each kind of secret are stored with placeholders only |

## Limits

- Only secrets with a recognisable shape are removed; a password in plain prose is not.
