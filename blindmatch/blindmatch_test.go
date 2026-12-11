package blindmatch

import (
	"strings"
	"testing"
)

func TestTokenIsLowerHexAndReversesToShard(t *testing.T) {
	tok, err := Token("12-3456789")
	if err != nil {
		t.Fatalf("Token: %v", err)
	}
	if len(tok) != TokenLen {
		t.Fatalf("length %d, want %d", len(tok), TokenLen)
	}
	if tok != strings.ToLower(tok) {
		t.Fatalf("token is not lower case: %q", tok)
	}
	shard, err := Shard(tok)
	if err != nil {
		t.Fatalf("Shard: %v", err)
	}
	if shard != tok[:2]+".json" {
		t.Fatalf("shard %q", shard)
	}
}

func TestSeparatorsDoNotChangeTheToken(t *testing.T) {
	a, err := Token("123456789")
	if err != nil {
		t.Fatal(err)
	}
	b, err := Token(" 12-345 6789 ")
	if err != nil {
		t.Fatal(err)
	}
	if a != b {
		t.Fatalf("token depends on separators: %q vs %q", a, b)
	}
}

func TestUpperShardNameIsRejected(t *testing.T) {
	if _, err := Shard(strings.ToUpper("abcdef0123456789abcd")); err == nil {
		t.Fatal("upper-case token accepted")
	}
}

func TestBadLengths(t *testing.T) {
	if _, err := Token("12345678"); err == nil {
		t.Fatal("eight digits accepted")
	}
	if _, err := Token("1234567890"); err == nil {
		t.Fatal("ten digits accepted")
	}
	if _, err := TokenPadded(1000000000); err == nil {
		t.Fatal("ten-digit integer accepted")
	}
}
