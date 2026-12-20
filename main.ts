// Fastest Bulk IBAN Checksum Validator (make.fun bounty)
// Spec: one candidate IBAN per line. Strip spaces, uppercase.
// Valid iff length 15..34, /^[A-Z]{2}\d{2}[A-Z0-9]+$/, and the
// rearranged (first 4 chars moved to end, A-Z -> 10-35) integer % 97 == 1.
// Output per line: "<CC> VALID" / "<CC> INVALID", or "XX INVALID" when
// fewer than 2 leading ASCII letters (after stripping spaces/uppercasing).
//
// I/O: the brief mentions /input/<id>.in -> /output/<id>.out, while the
// public sample uses stdin/stdout redirection. Support all three:
//   node main.ts < in.txt             (stdin -> stdout)
//   node main.ts in.txt out.txt       (explicit paths)
//   node main.ts                      (batch: every /input/*.in -> /output/*.out)
// No dependencies. Byte-level scan, incremental mod-97, no BigInt/regex.
// TypeScript entry (root main.ts per bounty form); logic identical to main.mjs.
import fs from 'node:fs';

const codes = new Uint8Array(40); // stripped+uppercased chars of current line (first 40)

const VALID_TAIL = Buffer.from(' VALID\n');
const INVALID_TAIL = Buffer.from(' INVALID\n');
const XX_LINE = Buffer.from('XX INVALID\n');

function processBuffer(buf: Buffer): Buffer {
  let out = Buffer.allocUnsafe(Math.max(1024, buf.length));
  let outLen = 0;
  const ensure = (extra: number): void => {
    if (outLen + extra > out.length) {
      const bigger = Buffer.allocUnsafe(Math.max(out.length * 2, outLen + extra));
      out.copy(bigger, 0, 0, outLen);
      out = bigger;
    }
  };
  const n = buf.length;
  let start = 0;
  while (start < n) {
    let end = buf.indexOf(10, start); // '\n'
    if (end === -1) end = n;
    let lineEnd = end;
    if (lineEnd > start && buf[lineEnd - 1] === 13) lineEnd--; // CR of CRLF

    // Collect non-space bytes, uppercased. Count full stripped length,
    // but only store the first 40 (anything > 34 is invalid anyway).
    let len = 0;
    for (let i = start; i < lineEnd; i++) {
      let c = buf[i];
      if (c === 32) continue; // space
      if (c >= 97 && c <= 122) c -= 32; // a-z -> A-Z
      if (len < 40) codes[len] = c;
      len++;
    }

    const c0 = len > 0 ? codes[0] : 0;
    const c1 = len > 1 ? codes[1] : 0;
    const leadLetters = c0 >= 65 && c0 <= 90 && c1 >= 65 && c1 <= 90;
    if (!leadLetters) {
      ensure(11);
      XX_LINE.copy(out, outLen); outLen += 11;
    } else {
      let valid = len >= 15 && len <= 34;
      if (valid) {
        // positions 2,3 must be digits; 4.. must be [A-Z0-9]
        const c2 = codes[2], c3 = codes[3];
        if (c2 < 48 || c2 > 57 || c3 < 48 || c3 > 57) {
          valid = false;
        } else {
          for (let i = 4; i < len; i++) {
            const c = codes[i];
            if (!((c >= 48 && c <= 57) || (c >= 65 && c <= 90))) { valid = false; break; }
          }
        }
      }
      if (valid) {
        // Incremental mod-97 over rearranged order: chars 4..len-1, then 0..3.
        let rem = 0;
        for (let k = 0; k < len; k++) {
          const c = codes[k < len - 4 ? k + 4 : k - (len - 4)];
          if (c <= 57) rem = (rem * 10 + (c - 48)) % 97;       // digit
          else rem = (rem * 100 + (c - 55)) % 97;              // letter: A=10..Z=35
        }
        valid = rem === 1;
      }
      const tail = valid ? VALID_TAIL : INVALID_TAIL;
      ensure(2 + tail.length);
      out[outLen++] = c0; out[outLen++] = c1;
      tail.copy(out, outLen); outLen += tail.length;
    }
    start = end + 1;
  }
  return out.subarray(0, outLen);
}

const [, , argIn, argOut] = process.argv;
if (argIn) {
  const res = processBuffer(fs.readFileSync(argIn));
  if (argOut) fs.writeFileSync(argOut, res);
  else process.stdout.write(res);
} else {
  // stdin redirected from a file/pipe (not a terminal / /dev/null char device)?
  let stdinIsData = false;
  try { stdinIsData = !fs.fstatSync(0).isCharacterDevice(); } catch { /* ignore */ }
  if (stdinIsData) {
    process.stdout.write(processBuffer(fs.readFileSync(0)));
  } else if (fs.existsSync('/input')) {
    fs.mkdirSync('/output', { recursive: true });
    for (const name of fs.readdirSync('/input')) {
      if (!name.endsWith('.in')) continue;
      const res = processBuffer(fs.readFileSync('/input/' + name));
      fs.writeFileSync('/output/' + name.slice(0, -3) + '.out', res);
    }
  } else {
    process.stdout.write(processBuffer(fs.readFileSync(0)));
  }
}
