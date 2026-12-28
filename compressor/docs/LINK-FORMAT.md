# PromptFortify format registry v1

All links use the URL fragment, excluding `#`. All lengths count ASCII characters in serialized fragment. Encoded binary is RFC 4648 base64url without padding, canonical (re-encoding must equal the input). Reject unknown versions and more than 7,000,000 fragment characters. UTF-8 is strict, preserves BOM (`ignoreBOM:true`), decoded byte cap 5,000,000. All public new links use checked formats. Prefix and codec mappings must never be changed.

| Format | Fields | Codec |
|---|---|---|
| b1- | legacy base64url | Original quality-11 Brotli; decode only |
| t1- | legacy 3-char checksum + arithmetic stream | Original frozen token implementation, decode only |
| b2- | 22-char digest + canonical b64 payload | Brotli quality 11 |
| t2- | 22-char digest + literal t1 inner payload (checksum and original arithmetic stream, no t1- prefix) | Frozen token codec |
| d1- | 22-char digest + canonical b64 payload | RFC 1950 zlib-wrapped Deflate (CompressionStream deflate) |
| e1- | base64url(salt \| IV \| ciphertext \| tag) | AES-256-GCM; inner codec ID + compressed data |

Modern digest: first 16 bytes of SHA-256 over UTF-8 concatenation of the three-character prefix (including hyphen) and exact payload string, encoded as 22 base64url chars. No separator. Validate digest before decode. Unkeyed digest is probabilistic corruption detection, not signature or malicious-tamper protection. Original token checksum remains inside t2. Token arithmetic alphabet is 6-bit groups, not a canonical byte base64 encoding; preserve it verbatim. Legacy b1 lacks an independent checksum, so some modifications are undetectable. The old token code, three data bundles and original provenance are preserved in the vendor directory with SHA-256 manifest.

## E1

Bytes 0–15 salt, 16–27 IV, remainder ciphertext and 16-byte GCM tag (standard Web Crypto concatenation). Derive 32-byte key via PBKDF2-HMAC-SHA256, exactly 600,000 iterations, salt from envelope, UTF-8 password (no normalization; 1–1024 UTF-16 units, valid Unicode). Associated data is exact UTF-8 ASCII `PromptFortify:e1:PBKDF2-SHA256:600000:AES-256-GCM`. Cleartext is one ASCII codec ID (`b`, `t`, `d`) followed by compressed representation: raw byte stream for b/d, ASCII t1 inner payload for t. Authenticated encryption, 96-bit random IV, 128-bit tag. The salt, IV and tag are never reused deliberately. Fixed parameters avoid trusting attacker-supplied work factors; future changes require e2. The app requires at least 8 characters for new passwords; that is a rule of the app, not of the format, so older links with shorter passwords still open. The decoder authenticates before decompressing. Salt/IV tampering affects derived key/tag verification. Never put passwords or raw keys in a link. Encrypted fragment length is 3 + ceil(4 * (45 + inner payload byte length) / 3). The selector uses this length, not the unencrypted format size. Encryption does not hide ciphertext length or prevent guesses of weak passwords.

Golden legacy vector: `Plan three days in Lisbon.` → `t1-rRh89vxCySQEd1LPu8W`. See tests for exact check; generate additional machine-readable modern vectors and independent cross-browser vectors before public release. Keep the legacy decoder and frozen data indefinitely.
