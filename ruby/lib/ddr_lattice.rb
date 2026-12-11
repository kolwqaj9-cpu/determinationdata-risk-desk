# frozen_string_literal: true

require "digest"
require "json"
require "net/http"

# Hash a U.S. EIN locally and read its row out of the Determination Data lattice.
# The identifier never leaves the process: you compute the digest, fetch one static
# shard, and look up a 20-character token.
module DdrLattice
  SALT = "DDR-PD-2026"
  BASE = "https://determinationdata.com"

  # Returns [token, upper_hex_digest] or raises ArgumentError.
  def self.digest(ein)
    digits = ein.to_s.gsub(/\D/, "")
    raise ArgumentError, "ddr: need nine digits" unless digits.length == 9

    hex = Digest::SHA256.hexdigest("#{SALT}:#{digits}")
    [hex[0, 20], hex.upcase]
  end

  def self.shard_path(upper_hex)
    "/blind-index/verify-index/#{upper_hex[0, 2].downcase}.json"
  end

  # Returns { "token" => ..., "naics" => ..., "tier" => ..., "state" => ... } or nil.
  def self.lookup(ein, base = BASE)
    token, hex = digest(ein)
    uri = URI("#{base}#{shard_path(hex)}")
    body = Net::HTTP.get(uri)
    shard = JSON.parse(body)
    row = shard[token]
    return nil if row.nil? || row.length != 3

    { "token" => token, "naics" => row[0], "tier" => row[1], "state" => row[2] }
  end
end
