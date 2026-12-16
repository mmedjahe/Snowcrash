# level08 — blacksun

## Cible
Daemon C (flag08) sur socket Unix `/run/blacksun/blacksun.sock`.
Header 8 octets (`version:3|state:2|cmd:3`, `uint32 length` LE, `uint16 checksum` LE,
1 octet padding) + payload. États INIT → AUTH → ADMIN.

## Vulnérabilité
`CHECK_STATE` autorise ADMIN avec `state >= STATE_AUTH` au lieu de `== STATE_ADMIN`.
=> après un simple HELLO (état → AUTH), `CMD_ADMIN` passe sans auth.
La phase `CMD_AUTH`/clé est un leurre.

