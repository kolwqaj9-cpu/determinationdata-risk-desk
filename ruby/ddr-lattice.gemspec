Gem::Specification.new do |s|
  s.name        = "ddr-lattice"
  s.version     = "0.2.0"
  s.summary     = "Hash a U.S. EIN locally and read its row out of the Determination Data lattice."
  s.description = "The identifier never leaves the process: compute the digest, fetch one static " \
                  "shard, read a 20-character token."
  s.authors     = ["Strata Data LLC"]
  s.email       = ["records@determinationdata.com"]
  s.homepage    = "https://determinationdata.com"
  s.license     = "CC-BY-4.0"
  s.files       = ["lib/ddr_lattice.rb"]
  s.required_ruby_version = ">= 2.7"
  s.metadata = { "source_code_uri" => "https://github.com/kolwqaj9-cpu/determinationdata-risk-desk" }
end
