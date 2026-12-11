/**
 * Deno entry point for the blind-match primitive.
 *
 * Same rule as every other client in this repository: the identifier is reduced to nine
 * digits locally, salted with DDR-PD-2026, hashed with SHA-256, lower-cased and
 * truncated to twenty characters. The first two characters name one of 256 static shards.
 *
 * @module
 */

const SALT = "DDR-PD-2026";
const TOKEN_LEN = 20;
const SHARD_COUNT = 256;

/** Reduce an arbitrary identifier string to its nine digits. */
export function digits(raw: string): string {
  return raw.replace(/[^0-9]/g, "");
}

/** Return the twenty-character lower-case token for an identifier. */
export async function token(identifier: string): Promise<string> {
  const d = digits(identifier);
  if (d.length !== 9) {
    throw new Error("identifier must contain exactly nine digits");
  }
  const bytes = new TextEncoder().encode(`${SALT}:${d}`);
  const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes));
  let hex = "";
  for (const b of digest) hex += b.toString(16).padStart(2, "0");
  return hex.slice(0, TOKEN_LEN);
}

/** Return the static shard file name a token resolves to. */
export function shard(tok: string): string {
  if (!/^[0-9a-f]{20}$/.test(tok)) {
    throw new Error("token must be twenty lower-case hex characters");
  }
  return `${tok.slice(0, 2)}.json`;
}

export { SHARD_COUNT, TOKEN_LEN };
