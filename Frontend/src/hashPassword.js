const APP_SALT = "user-login-api:v1";

export async function hashPassword(password) {
  const encoder = new TextEncoder();

  const key = await crypto.subtle.importKey(
    "raw",
    encoder.encode(password),
    "PBKDF2",
    false,
    ["deriveBits"]
  );

  const bits = await crypto.subtle.deriveBits(
    {
      name: "PBKDF2",
      salt: encoder.encode(APP_SALT),
      iterations: 100000,
      hash: "SHA-256",
    },
    key,
    256
  );

  // 32 bytes to 64 hex characters
  return Array.from(new Uint8Array(bits))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}