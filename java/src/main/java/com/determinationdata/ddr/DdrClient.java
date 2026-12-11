package com.determinationdata.ddr;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.time.Duration;
import java.util.Locale;
import java.util.Optional;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Resolves a U.S. employer EIN to its row in the Determination Data hashed lattice
 * without ever putting the identifier on the wire.
 *
 * <p>The rule is fixed and public: {@code digest = upper(sha256("DDR-PD-2026:" + lpad(ein,9,'0')))},
 * the token is the first 20 characters of the lower-case digest, and the shard is the file named
 * after the first two characters of the same digest.</p>
 */
public final class DdrClient {

    public static final String SALT = "DDR-PD-2026";
    public static final String DEFAULT_BASE = "https://determinationdata.com";

    /** Matches one entry of a shard: "token":["2382",3,"TX"] */
    private static final Pattern ENTRY = Pattern.compile(
            "\"([0-9a-f]{20})\"\\s*:\\s*\\[\\s*\"([0-9]{4})\"\\s*,\\s*([0-9])\\s*,\\s*\"([A-Za-z]{2})\"\\s*\\]");

    private final String baseUrl;
    private final HttpClient http;

    public DdrClient() {
        this(DEFAULT_BASE);
    }

    public DdrClient(String baseUrl) {
        String trimmed = (baseUrl == null || baseUrl.isBlank()) ? DEFAULT_BASE : baseUrl.trim();
        this.baseUrl = trimmed.endsWith("/") ? trimmed.substring(0, trimmed.length() - 1) : trimmed;
        this.http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(10)).build();
    }

    /** Strips every non-digit and rejects anything that is not nine digits. */
    public static String normalise(String ein) {
        if (ein == null) {
            throw new IllegalArgumentException("ddr: e-in is null");
        }
        StringBuilder sb = new StringBuilder(9);
        for (int i = 0; i < ein.length(); i++) {
            char c = ein.charAt(i);
            if (c >= '0' && c <= '9') {
                sb.append(c);
            }
        }
        String digits = sb.toString();
        if (digits.length() != 9) {
            throw new IllegalArgumentException("ddr: need nine digits, got " + digits.length());
        }
        return digits;
    }

    /** Upper-case hex SHA-256 of the salted, zero-padded EIN. */
    public static String digest(String ein) {
        try {
            MessageDigest sha = MessageDigest.getInstance("SHA-256");
            byte[] out = sha.digest((SALT + ":" + normalise(ein)).getBytes(StandardCharsets.UTF_8));
            StringBuilder sb = new StringBuilder(out.length * 2);
            for (byte b : out) {
                sb.append(String.format("%02X", b));
            }
            return sb.toString();
        } catch (Exception e) {
            throw new IllegalStateException("ddr: sha-256 unavailable", e);
        }
    }

    /** The 20-character public token for a nine-digit EIN. */
    public static String token(String ein) {
        return digest(ein).substring(0, 20).toLowerCase(Locale.ROOT);
    }

    /** Shard path for a digest, e.g. {@code /blind-index/verify-index/a3.json}. */
    public static String shardPath(String digest) {
        return "/blind-index/verify-index/" + digest.substring(0, 2).toLowerCase(Locale.ROOT) + ".json";
    }

    /** Fetches the shard and returns the row, or empty when the token is not in the lattice. */
    public Optional<Row> lookup(String ein) throws Exception {
        String full = digest(ein);
        String token = full.substring(0, 20).toLowerCase(Locale.ROOT);
        HttpRequest req = HttpRequest.newBuilder(URI.create(baseUrl + shardPath(full)))
                .timeout(Duration.ofSeconds(15))
                .header("user-agent", "ddr-lattice-java/0.2.0")
                .GET()
                .build();
        HttpResponse<String> res = http.send(req, HttpResponse.BodyHandlers.ofString());
        if (res.statusCode() != 200) {
            throw new IllegalStateException("ddr: shard " + full.substring(0, 2).toLowerCase(Locale.ROOT)
                    + " returned " + res.statusCode());
        }
        Matcher m = ENTRY.matcher(res.body());
        while (m.find()) {
            if (m.group(1).equals(token)) {
                return Optional.of(new Row(token, m.group(2), Integer.parseInt(m.group(3)), m.group(4)));
            }
        }
        return Optional.empty();
    }

    /** One lattice record. Tier 3 = 2023 final return, 2 = no 2023 filing, 1 = still filing. */
    public static final class Row {
        public final String token;
        public final String naics;
        public final int tier;
        public final String state;

        Row(String token, String naics, int tier, String state) {
            this.token = token;
            this.naics = naics;
            this.tier = tier;
            this.state = state;
        }

        @Override
        public String toString() {
            return token + " sector=" + naics + " state=" + state + " tier=" + tier;
        }
    }

    /** CLI: {@code java -jar ddr-lattice.jar <nine-digit-ein>} */
    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            System.out.println("usage: ddr-lattice <nine-digit-ein>");
            System.exit(2);
        }
        DdrClient client = new DdrClient();
        Optional<Row> row = client.lookup(args[0]);
        System.out.println(row.map(Row::toString).orElse("not in lattice"));
    }
}
