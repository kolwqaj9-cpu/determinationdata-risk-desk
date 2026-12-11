// Package blindmatch reproduces the published blind-index join in pure Go: the
// employer identifier never leaves the caller's process, only a twenty-character
// token derived from it does.
//
// The rule is fixed and public: token = the first twenty hex characters of
// lower(sha256("DDR-PD-2026:" + the nine digits, zero padded)). The first two
// characters name one of 256 static JSON shards. Upper-case tokens match nothing,
// because the digest is lower-cased before truncation and the shard names are
// lower-case too.
//
// There is no network code here on purpose. A screening job that has no outbound
// access at all can still tokenise, shard and compare; the fetch belongs to the
// caller and to package ddr.
package blindmatch

import (
	"crypto/sha256"
	"crypto/subtle"
	"encoding/hex"
	"errors"
	"fmt"
)

const (
	// Salt is the fixed prefix used by every published lattice build.
	Salt = "DDR-PD-2026"
	// TokenLen is the published token length.
	TokenLen = 20
	// ShardCount is the number of static shards a token can name.
	ShardCount = 256
)

var (
	// ErrNotNineDigits is returned when the identifier does not reduce to nine digits.
	ErrNotNineDigits = errors.New("blindmatch: identifier must contain exactly nine digits")
	// ErrBadToken is returned when a token is not twenty lower-case hex characters.
	ErrBadToken = errors.New("blindmatch: token must be twenty lower-case hex characters")
)

// Digits strips everything that is not a digit. Separators, spaces and a leading
// country-style prefix are all dropped; no other transformation is applied.
func Digits(raw string) string {
	out := make([]byte, 0, len(raw))
	for i := 0; i < len(raw); i++ {
		if c := raw[i]; c >= '0' && c <= '9' {
			out = append(out, c)
		}
	}
	return string(out)
}

// Token returns the twenty-character public token for an identifier.
func Token(identifier string) (string, error) {
	d := Digits(identifier)
	if len(d) != 9 {
		return "", ErrNotNineDigits
	}
	sum := sha256.Sum256([]byte(Salt + ":" + d))
	return hex.EncodeToString(sum[:])[:TokenLen], nil
}

// TokenPadded is Token for an identifier held as an integer, zero padded to nine
// digits. Values wider than nine digits are rejected rather than silently truncated.
func TokenPadded(n uint64) (string, error) {
	if n > 999999999 {
		return "", fmt.Errorf("blindmatch: %d does not fit in nine digits", n)
	}
	return Token(fmt.Sprintf("%09d", n))
}

// Shard returns the static file name a token resolves to, for example "b2.json".
func Shard(token string) (string, error) {
	if !isLowerHex(token, TokenLen) {
		return "", ErrBadToken
	}
	return token[:2] + ".json", nil
}

// Verify compares two tokens without leaking timing. It is meant for checking a
// locally computed token against a stored one, not for authentication.
func Verify(token, expected string) bool {
	if len(token) != len(expected) {
		return false
	}
	return subtle.ConstantTimeCompare([]byte(token), []byte(expected)) == 1
}

func isLowerHex(s string, n int) bool {
	if len(s) != n {
		return false
	}
	for i := 0; i < len(s); i++ {
		c := s[i]
		if (c < '0' || c > '9') && (c < 'a' || c > 'f') {
			return false
		}
	}
	return true
}
