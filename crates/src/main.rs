//! `ddr` — the suspense check, offline.
//!
//! `ddr verify 12-3456789` prints the one shard that answers the question and nothing
//! that costs money. `ddr verify 12-3456789 --shard shard.json` also reads the row.
//!
//! Deliberately no HTTP client: fetching a static file is `curl`'s job, and adding a
//! runtime handshake would put a dependency between the caller and a public record.

use std::env;
use std::fs;
use std::process::ExitCode;

use ddr_lattice::{digest, parse_shard, shard_path, verify_from_shard, BASE, WATERMARK};

fn usage() -> ExitCode {
    eprintln!(
        "ddr — Determination Data lattice, local blind match\n\
         \n\
         ddr verify <EIN> [--shard <file.json>]\n\
         ddr token <EIN>\n\
         \n\
         The EIN is hashed in this process. Nothing identifying is sent anywhere;\n\
         the only network call this tool tells you to make is a static GET.\n\
         {WATERMARK}"
    );
    ExitCode::from(2)
}

fn main() -> ExitCode {
    let args: Vec<String> = env::args().skip(1).collect();
    let head = args.first().map(String::as_str);

    match head {
        Some("token") if args.len() >= 2 => match digest(&args[1]) {
            Ok((token, _hex)) => {
                println!("{token}");
                ExitCode::SUCCESS
            }
            Err(err) => {
                eprintln!("ddr: {err}");
                ExitCode::from(2)
            }
        },
        Some("verify") if args.len() >= 2 => {
            let (token, hex) = match digest(&args[1]) {
                Ok(v) => v,
                Err(err) => {
                    eprintln!("ddr: {err}");
                    return ExitCode::from(2);
                }
            };
            let url = format!("{BASE}{}", shard_path(&hex));
            println!("token        {token}");
            println!("shard        {url}");
            println!("fetch        curl -s \"{url}\"");

            let shard_file = args
                .iter()
                .position(|a| a == "--shard")
                .and_then(|i| args.get(i + 1));

            match shard_file.and_then(|p| fs::read_to_string(p).ok()) {
                Some(body) => match verify_from_shard(&args[1], &body) {
                    Ok(Some(row)) => {
                        println!("filing state tier {} — {}", row.tier, row.tier_label());
                        println!("naics / state {} / {}", row.naics, row.state);
                        println!("amount       withheld by design");
                        println!("cfo link     {}", row.cfo_link());
                        println!("one record   {WATERMARK}");
                    }
                    Ok(None) => println!(
                        "filing state not in the lattice — a zero about the register, not about the entity"
                    ),
                    Err(err) => println!("filing state unreadable: {err}"),
                },
                None => {
                    println!("filing state add --shard <file.json> to read the row from the file you fetched");
                    let (token2, _) = digest(&args[1]).unwrap();
                    println!(
                        "cfo link     {BASE}/v1/invoice/ach?sku=DISBURSE_445&t={}&ch=crate",
                        &token2[..12]
                    );
                    println!("one record   {BASE}/checkout?sku=FLASH_79");
                }
            }
            ExitCode::SUCCESS
        }
        _ => usage(),
    }
}
