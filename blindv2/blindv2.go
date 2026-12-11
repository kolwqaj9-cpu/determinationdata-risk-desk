// Package blindv2 implements the second blind index: a key derived with PBKDF2 rather than
// a single SHA-256 pass, because the v2 build has to survive a dictionary attack on a
// nine-digit identifier space and a v1 token does not.
//
// The rule, fixed and public:
//
//	password = EIN9 | "|" | ZIP5 | "|" | NAME2      (ASCII, uppercase)
//	salt     = openddr.blind.v2
//	iter     = 4096
//	dkLen    = 8
//	key      = PBKDF2-HMAC-SHA256(password, salt, iter, dkLen)   // 8 bytes, big-endian u64
//	shard    = high nibble of key[0]                             // 16 static files
//	record   = key(8) | ddr-hex-ascii(20) | agency(1) | bracket(1) | reserved(1) = 31 bytes
//
// NAME2 is the first two whitespace-separated tokens of the legal name, uppercased, with
// punctuation dropped. That is what the publisher uses, and a caller who sends initials
// instead of two tokens gets a different key and an honest miss: the index has no way to
// tell a wrong guess from an absent record, so the caller must normalise the same way.
//
// There is no network code here. The caller fetches the shard; this package only derives the
// key, names the shard and searches a buffer.
package blindv2

import (
	"bytes"
	"crypto/hmac"
	"crypto/sha256"
	"encoding/binary"
	"errors"
	"sort"
	"strings"
	"unicode"
)

const (
	// Salt is the published v2 salt.
	Salt = "openddr.blind.v2"
	// Iterations is the published PBKDF2 work factor.
	Iterations = 4096
	// KeyLen is the derived key length in bytes.
	KeyLen = 8
	// ShardCount is the number of static shard files.
	ShardCount = 16
	// RecordLen is the fixed record size in a shard.
	RecordLen = 31
	// DDRHexLen is the length of the record id without its DDR- prefix.
	DDRHexLen = 20
)

var (
	// ErrNotNineDigits is returned when the identifier does not reduce to nine digits.
	ErrNotNineDigits = errors.New("blindv2: identifier must contain exactly nine digits")
	// ErrNotFiveDigits is returned when the postal code does not reduce to five digits.
	ErrNotFiveDigits = errors.New("blindv2: postal code must contain at least five digits")
	// ErrEmptyName is returned when the name yields no token.
	ErrEmptyName = errors.New("blindv2: name must contain at least one letter")
)

// Digits keeps only ASCII digits.
func Digits(raw string) string {
	out := make([]byte, 0, len(raw))
	for i := 0; i < len(raw); i++ {
		if c := raw[i]; c >= '0' && c <= '9' {
			out = append(out, c)
		}
	}
	return string(out)
}

// EIN9 normalises an employer identifier to nine digits.
func EIN9(raw string) (string, error) {
	d := Digits(raw)
	if len(d) != 9 {
		return "", ErrNotNineDigits
	}
	return d, nil
}

// ZIP5 normalises a postal code to its first five digits; a ZIP+4 is accepted and truncated.
func ZIP5(raw string) (string, error) {
	d := Digits(raw)
	if len(d) < 5 {
		return "", ErrNotFiveDigits
	}
	return d[:5], nil
}

// Name2 is the first two whitespace-separated tokens of the legal name, uppercased, with
// punctuation removed. An empty result is an error rather than an empty key part, because
// hashing an empty component silently produces a valid-looking key that matches nothing.
func Name2(raw string) (string, error) {
	fields := strings.FieldsFunc(strings.ToUpper(raw), func(r rune) bool {
		return unicode.IsSpace(r) || r == ',' || r == '.' || r == ';' || r == '/'
	})
	if len(fields) == 0 {
		return "", ErrEmptyName
	}
	if len(fields) == 1 {
		return fields[0], nil
	}
	return fields[0] + " " + fields[1], nil
}

// Password builds the PBKDF2 password string from already-normalised parts.
func Password(ein9, zip5, name2 string) string {
	return ein9 + "|" + zip5 + "|" + name2
}

// Key derives the eight-byte blind key. All three parts are normalised here, so a caller may
// pass "12-3456789", "75056-1234" and "Global Medical Holdings, Inc." unmodified.
func Key(ein, zip5, name string) ([]byte, error) {
	e, err := EIN9(ein)
	if err != nil {
		return nil, err
	}
	z, err := ZIP5(zip5)
	if err != nil {
		return nil, err
	}
	n, err := Name2(name)
	if err != nil {
		return nil, err
	}
	return pbkdf2SHA256([]byte(Password(e, z, n)), []byte(Salt), Iterations, KeyLen), nil
}

// KeyU64 is the key read as a big-endian unsigned 64-bit integer.
func KeyU64(key []byte) uint64 {
	var b [8]byte
	copy(b[:], key)
	return binary.BigEndian.Uint64(b[:])
}

// Shard names the shard file a key belongs to: the high nibble of the first key byte, which
// is the first hex character of the key. The published build places every record this way,
// and a record found in another shard means the key or the shard rule is wrong.
func Shard(key []byte) byte {
	if len(key) == 0 {
		return 0
	}
	return key[0] >> 4
}

// Record encodes one 31-byte shard record.
func Record(ddrHex string, agency, bracket byte) ([]byte, error) {
	h := strings.ToUpper(strings.TrimPrefix(strings.ToUpper(ddrHex), "DDR-"))
	if len(h) != DDRHexLen {
		return nil, errors.New("blindv2: record id must be 20 hex characters")
	}
	out := make([]byte, RecordLen)
	copy(out[8:28], []byte(h))
	out[28] = agency
	out[29] = bracket
	return out, nil
}

// Hit is one match returned by Lookup.
type Hit struct {
	DDR     string
	Agency  byte
	Bracket byte
}

// Lookup binary-searches a shard buffer for the key. The buffer must be the raw bytes of the
// corresponding v2_t_*.bin file, records contiguous and sorted by key.
func Lookup(shard []byte, key []byte) (Hit, bool) {
	if len(key) != KeyLen || len(shard) < RecordLen {
		return Hit{}, false
	}
	n := len(shard) / RecordLen
	i := sort.Search(n, func(i int) bool {
		return bytes.Compare(shard[i*RecordLen:i*RecordLen+KeyLen], key) >= 0
	})
	if i >= n {
		return Hit{}, false
	}
	off := i * RecordLen
	if !bytes.Equal(shard[off:off+KeyLen], key) {
		return Hit{}, false
	}
	rec := shard[off : off+RecordLen]
	return Hit{DDR: "DDR-" + string(rec[8:28]), Agency: rec[28], Bracket: rec[29]}, true
}

// pbkdf2SHA256 is RFC 2898 with HMAC-SHA256 as the PRF. It is inlined rather than imported
// so the package stays standard-library only on Go 1.21, where crypto/pbkdf2 does not exist.
func pbkdf2SHA256(password, salt []byte, iter, keyLen int) []byte {
	prf := hmac.New(sha256.New, password)
	hashLen := prf.Size()
	numBlocks := (keyLen + hashLen - 1) / hashLen
	var buf [4]byte
	dk := make([]byte, 0, numBlocks*hashLen)
	u := make([]byte, hashLen)
	for block := 1; block <= numBlocks; block++ {
		prf.Reset()
		prf.Write(salt)
		buf[0] = byte(block >> 24)
		buf[1] = byte(block >> 16)
		buf[2] = byte(block >> 8)
		buf[3] = byte(block)
		prf.Write(buf[:4])
		dk = prf.Sum(dk)
		t := dk[len(dk)-hashLen:]
		copy(u, t)
		for n := 2; n <= iter; n++ {
			prf.Reset()
			prf.Write(u)
			u = u[:0]
			u = prf.Sum(u)
			for x := range u {
				t[x] ^= u[x]
			}
		}
	}
	return dk[:keyLen]
}
