//! Hash a U.S. EIN locally and read its row out of the Determination Data lattice.
//!
//! The identifier never leaves the process: you compute the digest, fetch one static
//! shard, and look up a 20-character token.
//!
//! A tier is a filing state, not a credit opinion. The dollar figure is deliberately
//! not in the lattice; [`WATERMARK`] marks every number that is not signed off.

use sha2::{Digest, Sha256};

pub const SALT: &str = "DDR-PD-2026";
pub const BASE: &str = "https://determinationdata.com";
pub const FLASH_SKU: &str = "FLASH_79";
pub const DISBURSE_SKU: &str = "DISBURSE_445";
pub const WATERMARK: &str = "[NOT FOR AUDIT SIGN-OFF]";

/// Filing standing for one counterparty, as read out of a shard.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Standing {
    pub token: String,
    pub naics: String,
    pub tier: u8,
    pub state: String,
}

impl Standing {
    /// Plain-English tier, because "1" on its own reads like a score.
    pub fn tier_label(&self) -> &'static str {
        match self.tier {
            3 => "2023 final return on file",
            2 => "no 2023 final return in the register",
            1 => "still filing (2023 not final)",
            _ => "unknown tier",
        }
    }

    /// The `$445` LEDES 1998B / E112 disbursement route for this token.
    pub fn cfo_link(&self) -> String {
        format!(
            "{BASE}/v1/invoice/ach?sku={DISBURSE_SKU}&t={}&ch=crate",
            &self.token[..12]
        )
    }

    /// The `$79` single-record route.
    pub fn one_record_link(&self) -> String {
        format!("{BASE}/checkout?sku={FLASH_SKU}")
    }
}

/// Digest a nine-digit EIN. Returns `(token, lower_hex_digest)`.
///
/// The token is the first twenty characters of the **lower-case** hex digest, which
/// is what the shard keys use. Upper-casing it turns every lookup into a miss.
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
    Ok((token, hex))
}

/// The shard path for a digest, e.g. `/blind-index/verify-index/a3.json`.
pub fn shard_path(hex: &str) -> String {
    format!("/blind-index/verify-index/{}.json", &hex[..2])
}

/// Parse one row out of a shard body without pulling in a JSON dependency.
///
/// A shard is a flat object of `"<20 hex>":["<naics>",<tier>,"<ST>"]`; searching for
/// the quoted token is enough, and it keeps this crate at one dependency.
pub fn parse_shard(shard_json: &str, token: &str) -> Option<Standing> {
    let needle = format!("\"{token}\":[");
    let at = shard_json.find(&needle)? + needle.len();
    let rest = &shard_json[at..];
    let close = rest.find(']')?;
    let fields: Vec<&str> = rest[..close].split(',').collect();
    if fields.len() != 3 {
        return None;
    }
    Some(Standing {
        token: token.to_string(),
        naics: fields[0].trim_matches('"').to_string(),
        tier: fields[1].trim().parse().ok()?,
        state: fields[2].trim_matches('"').to_string(),
    })
}

/// The whole check, offline: hash the EIN, read the shard body you already have.
pub fn verify_from_shard(ein: &str, shard_json: &str) -> Result<Option<Standing>, String> {
    let (token, _hex) = digest(ein)?;
    Ok(parse_shard(shard_json, &token))
}

#[cfg(test)]
mod tests {
    use super::*;

    const DEMO: &str = r#"{"13096ad8bea28db206ba":["2381",1,"CA"]}"#;

    #[test]
    fn digest_is_stable_and_lower_case() {
        let (token, hex) = digest("123456789").unwrap();
        assert_eq!(token.len(), 20);
        assert_eq!(hex.len(), 64);
        assert_eq!(token, hex[..20]);
        assert_eq!(token, "13096ad8bea28db206ba");
    }

    #[test]
    fn dashes_and_spaces_are_ignored() {
        assert_eq!(digest("12-345 6789").unwrap().0, digest("123456789").unwrap().0);
    }

    #[test]
    fn rejects_short_input() {
        assert!(digest("123").is_err());
    }

    #[test]
    fn parses_a_shard_row() {
        let s = verify_from_shard("12-3456789", DEMO).unwrap().unwrap();
        assert_eq!(s.tier, 1);
        assert_eq!(s.naics, "2381");
        assert_eq!(s.state, "CA");
        assert_eq!(s.tier_label(), "still filing (2023 not final)");
    }

    #[test]
    fn missing_token_is_none_not_error() {
        assert!(verify_from_shard("98-7654321", DEMO).unwrap().is_none());
    }
}
