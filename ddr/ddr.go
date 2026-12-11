// Package ddr resolves a U.S. employer EIN to its row in the Determination Data
// hashed lattice without ever putting the identifier on the wire.
//
// The rule is fixed and public: token = first 20 hex characters of
// lower(sha256("DDR-PD-2026:" + zero-padded nine-digit EIN)). Shards are static
// JSON served from https://determinationdata.com/blind-index/verify-index/<xx>.json
// where <xx> is the first two characters of the same digest.
package ddr

import (
	"crypto/sha256"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"net/http"
	"strings"
	"time"
)

// Salt is the fixed prefix used by every published lattice build.
const Salt = "DDR-PD-2026"

// DefaultBase is the production origin.
const DefaultBase = "https://determinationdata.com"

// Row is one lattice record. Tier 3 means a 2023 final return is on file,
// tier 2 means no 2023 filing, tier 1 means still filing.
type Row struct {
	NAICS string
	Tier  int
	State string
}

// Client talks to one lattice origin.
type Client struct {
	Base string
	HTTP *http.Client
}

// New returns a client with a 10 second timeout.
func New() *Client {
	return &Client{Base: DefaultBase, HTTP: &http.Client{Timeout: 10 * time.Second}}
}

// Normalise strips every non-digit and rejects anything that is not nine digits.
func Normalise(ein string) (string, error) {
	var b strings.Builder
	for _, r := range ein {
		if r >= '0' && r <= '9' {
			b.WriteRune(r)
		}
	}
	s := b.String()
	if len(s) != 9 {
		return "", fmt.Errorf("ddr: need nine digits, got %d", len(s))
	}
	return s, nil
}

// Digest returns the upper-case full digest for a nine-digit EIN.
func Digest(ein string) (string, error) {
	n, err := Normalise(ein)
	if err != nil {
		return "", err
	}
	sum := sha256.Sum256([]byte(Salt + ":" + n))
	return strings.ToUpper(hex.EncodeToString(sum[:])), nil
}

// Token returns the 20-character public token for a nine-digit EIN.
func Token(ein string) (string, error) {
	d, err := Digest(ein)
	if err != nil {
		return "", err
	}
	return strings.ToLower(d)[:20], nil
}

// Lookup fetches the shard and returns the row, or nil when the token is absent.
func (c *Client) Lookup(ein string) (*Row, error) {
	d, err := Digest(ein)
	if err != nil {
		return nil, err
	}
	token := strings.ToLower(d)[:20]
	url := fmt.Sprintf("%s/blind-index/verify-index/%s.json", strings.TrimRight(c.Base, "/"), d[:2])

	res, err := c.HTTP.Get(url)
	if err != nil {
		return nil, err
	}
	defer res.Body.Close()
	if res.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("ddr: shard %s returned %d", d[:2], res.StatusCode)
	}

	var shard map[string][]interface{}
	if err := json.NewDecoder(res.Body).Decode(&shard); err != nil {
		return nil, err
	}
	rec, ok := shard[token]
	if !ok || len(rec) != 3 {
		return nil, nil
	}

	naics, _ := rec[0].(string)
	state, _ := rec[2].(string)
	tier := 0
	if f, ok := rec[1].(float64); ok {
		tier = int(f)
	}
	return &Row{NAICS: naics, Tier: tier, State: state}, nil
}
