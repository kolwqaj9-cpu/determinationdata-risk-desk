//! Hash a U.S. EIN locally and read its row out of the Determination Data lattice.
//!
//! The identifier never leaves the process: you compute the digest, fetch one static
//! shard, and look up a 20-character token.

use sha2::{Digest, Sha256};

pub const SALT: &str = "DDR-PD-2026";
pub const BASE: &str = "https://determinationdata.com";

/// Digest a nine-digit EIN. Returns `(token, upper_hex_digest)`.
pub fn digest(ein: &str) -> Result<(String, String), String> {
    let digits: String = ein.chars().filter(|c| c.is_ascii_digit()).collect();
    if digits.len() != 9 {
        return Err(format!("need nine digits, got {}", digits.len()));
    }
    let mut hasher = Sha256::new();
    hasher.update(format!("{SALT}:{digits}").as_bytes());
    let out = hasher.finalize();
    let mut hex = String::with_capacity(64);
    for b in out.iter() {
        hex.push_str(&format!("{b:02x}"));
    }
    let token = hex[..20].to_string();
    Ok((token, hex.to_uppercase()))
}

/// The shard path for a digest, e.g. `/blind-index/verify-index/a3.json`.
pub fn shard_path(digest_upper: &str) -> String {
    format!("/blind-index/verify-index/{}.json", &digest_upper[..2].to_lowercase())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn digest_is_stable() {
        let (token, hex) = digest("123456789").unwrap();
        assert_eq!(token.len(), 20);
        assert_eq!(hex.len(), 64);
        assert_eq!(token, hex[..20].to_lowercase());
    }

    #[test]
    fn rejects_short_input() {
        assert!(digest("123").is_err());
    }
}
