using System;
using System.Net.Http;
using System.Security.Cryptography;
using System.Text;
using System.Text.Json;
using System.Threading.Tasks;

namespace DeterminationData.DdrLattice
{
    /// <summary>
    /// Resolves a U.S. employer EIN to its row in the Determination Data hashed lattice
    /// without ever putting the identifier on the wire.
    /// </summary>
    /// <remarks>
    /// The rule is fixed and public:
    /// digest = upper(sha256("DDR-PD-2026:" + zero-padded nine-digit EIN)).
    /// The public token is the first 20 characters of the lower-case digest, and the shard is
    /// the file named after the first two characters of the same digest.
    /// </remarks>
    public sealed class DdrClient : IDisposable
    {
        public const string Salt = "DDR-PD-2026";
        public const string DefaultBaseUrl = "https://determinationdata.com";

        private readonly HttpClient _http;
        private readonly bool _ownsHttp;

        public string BaseUrl { get; }

        public DdrClient(string baseUrl = DefaultBaseUrl, HttpClient httpClient = null)
        {
            BaseUrl = string.IsNullOrWhiteSpace(baseUrl)
                ? DefaultBaseUrl
                : baseUrl.TrimEnd('/');
            _ownsHttp = httpClient == null;
            _http = httpClient ?? new HttpClient { Timeout = TimeSpan.FromSeconds(10) };
        }

        /// <summary>Strips every non-digit and rejects anything that is not nine digits.</summary>
        public static string Normalise(string ein)
        {
            if (ein == null) throw new ArgumentNullException(nameof(ein));
            var sb = new StringBuilder(9);
            foreach (var c in ein)
            {
                if (c >= '0' && c <= '9') sb.Append(c);
            }
            var digits = sb.ToString();
            if (digits.Length != 9)
                throw new ArgumentException($"ddr: need nine digits, got {digits.Length}", nameof(ein));
            return digits;
        }

        /// <summary>Upper-case hex SHA-256 of the salted, zero-padded EIN.</summary>
        public static string Digest(string ein)
        {
            var digits = Normalise(ein);
            using (var sha = SHA256.Create())
            {
                var bytes = sha.ComputeHash(Encoding.UTF8.GetBytes(Salt + ":" + digits));
                var sb = new StringBuilder(bytes.Length * 2);
                foreach (var b in bytes) sb.Append(b.ToString("X2"));
                return sb.ToString();
            }
        }

        /// <summary>The 20-character public token for a nine-digit EIN.</summary>
        public static string Token(string ein)
        {
            var digest = Digest(ein);
            return digest.Substring(0, 20).ToLowerInvariant();
        }

        /// <summary>Shard path for a digest, e.g. /blind-index/verify-index/a3.json.</summary>
        public static string ShardPath(string digest)
        {
            if (digest == null) throw new ArgumentNullException(nameof(digest));
            if (digest.Length < 2) throw new ArgumentException("ddr: digest too short", nameof(digest));
            return "/blind-index/verify-index/" + digest.Substring(0, 2).ToLowerInvariant() + ".json";
        }

        /// <summary>
        /// Fetches the shard and returns the row, or null when the token is not in the lattice.
        /// </summary>
        public async Task<LatticeRow> LookupAsync(string ein)
        {
            var digest = Digest(ein);
            return await LookupByDigestAsync(digest).ConfigureAwait(false);
        }

        private async Task<LatticeRow> LookupByDigestAsync(string digest)
        {
            var token = digest.Substring(0, 20).ToLowerInvariant();
            var url = BaseUrl + ShardPath(digest);

            using (var response = await _http.GetAsync(url).ConfigureAwait(false))
            {
                if (!response.IsSuccessStatusCode)
                    throw new HttpRequestException(
                        $"ddr: shard {digest.Substring(0, 2).ToLowerInvariant()} returned {(int)response.StatusCode}");

                using (var stream = await response.Content.ReadAsStreamAsync().ConfigureAwait(false))
                using (var doc = await JsonDocument.ParseAsync(stream).ConfigureAwait(false))
                {
                    if (!doc.RootElement.TryGetProperty(token, out var rec)) return null;
                    if (rec.ValueKind != JsonValueKind.Array || rec.GetArrayLength() != 3) return null;
                    return new LatticeRow
                    {
                        Naics = rec[0].GetString(),
                        Tier = rec[1].GetInt32(),
                        State = rec[2].GetString(),
                        Token = token
                    };
                }
            }
        }

        public void Dispose()
        {
            if (_ownsHttp) _http.Dispose();
        }
    }

    /// <summary>One lattice record. Tier 3 = 2023 final return, 2 = no 2023 filing, 1 = still filing.</summary>
    public sealed class LatticeRow
    {
        public string Token { get; set; }
        public string Naics { get; set; }
        public int Tier { get; set; }
        public string State { get; set; }

        public override string ToString() => $"{Token} sector={Naics} state={State} tier={Tier}";
    }
}
