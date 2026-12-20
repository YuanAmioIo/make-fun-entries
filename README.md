# Fastest Bulk IBAN Checksum Validator in Node

[![make.fun bounty](https://make.fun/badge/u-bryanphan-fastest-bulk-iban-checksum-validator-in-689658c9.svg)](https://make.fun/bounty/u-bryanphan-fastest-bulk-iban-checksum-validator-in-689658c9)
[![rank](https://make.fun/badge/u-bryanphan-fastest-bulk-iban-checksum-validator-in-689658c9/YuanAmioIo/make-fun-entries/rank.svg)](https://make.fun/bounty/u-bryanphan-fastest-bulk-iban-checksum-validator-in-689658c9)
[![reward](https://make.fun/badge/u-bryanphan-fastest-bulk-iban-checksum-validator-in-689658c9/YuanAmioIo/make-fun-entries/reward.svg)](https://make.fun/bounty/u-bryanphan-fastest-bulk-iban-checksum-validator-in-689658c9)

Entered in the make.fun bounty: [https://make.fun/bounty/u-bryanphan-fastest-bulk-iban-checksum-validator-in-689658c9](https://make.fun/bounty/u-bryanphan-fastest-bulk-iban-checksum-validator-in-689658c9)

make.fun bounty: https://make.fun/bounty/u-bryanphan-fastest-bulk-iban-checksum-validator-in-689658c9

`main.ts` at the repo root is the bounty entry point (TypeScript, no
dependencies; `main.mjs` carries the identical logic). It validates one
candidate IBAN per line:
strip spaces, uppercase, length 15..34, format `^[A-Z]{2}\d{2}[A-Z0-9]+$`,
and ISO 13616 mod-97 == 1 after rotating the first 4 chars to the end.
Output per line: `<CC> VALID` / `<CC> INVALID`, or `XX INVALID` if fewer
than 2 leading ASCII letters.

I/O: `node main.ts < in.txt` (stdin->stdout), `node main.ts in.txt out.txt`,
or no args for batch `/input/*.in` -> `/output/*.out`.

Implementation: byte-level scan, spaces dropped and a-z uppercased in the same
pass, format checked by byte ranges (no regex), incremental mod-97 (no BigInt),
output into a growable Buffer.
