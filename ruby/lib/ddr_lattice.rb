# frozen_string_literal: true

require "digest"
require "json"
require "net/http"
require "uri"

# Hash a U.S. EIN locally and read its row out of the Determination Data lattice.
# The identifier never leaves the process: you compute the digest, fetch one static
# shard, and look up a 20-character token.
module DdrLattice
  SALT = "DDR-PD-2026"
  BASE = "https://determinationdata.com"
  FLASH_SKU = "FLASH_79"
  DISBURSE_SKU = "DISBURSE_445"
  WATERMARK = "[NOT FOR AUDIT SIGN-OFF]"

  TIER_LABEL = {
    3 => "2023 final return on file",
    2 => "no 2023 final return in the register",
    1 => "still filing (2023 not final)"
  }.freeze

  # Returns [token, lower_hex_digest] or raises ArgumentError.
  #
  # The token is the first twenty characters of the *lower-case* digest: that is what
  # the shard keys use. Upper-casing it turns every lookup into a miss.
  def self.digest(ein)
    digits = ein.to_s.gsub(/\D/, "")
    raise ArgumentError, "ddr: need nine digits" unless digits.length == 9

    hex = Digest::SHA256.hexdigest("#{SALT}:#{digits}")
    [hex[0, 20], hex]
  end

  def self.shard_path(hex)
    "/blind-index/verify-index/#{hex[0, 2]}.json"
  end

  def self.cfo_link(token)
    "#{BASE}/v1/invoice/ach?sku=#{DISBURSE_SKU}&t=#{token[0, 12]}&ch=gem"
  end

  def self.one_record_link
    "#{BASE}/checkout?sku=#{FLASH_SKU}"
  end

  # Parse one row out of a shard body you already have. No network.
  # Returns a Hash or nil.
  def self.parse_shard(shard_json, token)
    shard = JSON.parse(shard_json)
    row = shard[token]
    return nil if row.nil? || row.length != 3

    {
      "token" => token,
      "naics" => row[0],
      "tier" => row[1],
      "tier_label" => TIER_LABEL.fetch(row[1], "unknown tier"),
      "state" => row[2],
      "amount" => "withheld by design",
      "cfo_link" => cfo_link(token),
      "watermark" => WATERMARK
    }
  end

  # Hash the EIN and read the row from a shard file on disk.
  def self.verify_from_shard(ein, path)
    token, = digest(ein)
    parse_shard(File.read(path), token)
  end

  # Hash the EIN and fetch the one static shard it needs.
  def self.lookup(ein, base = BASE)
    token, hex = digest(ein)
    uri = URI("#{base}#{shard_path(hex)}")
    parse_shard(Net::HTTP.get(uri), token)
  end
end
