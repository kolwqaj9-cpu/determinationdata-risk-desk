package blindv2

import (
	"encoding/hex"
	"os"
	"testing"
)

// The three constants below are not derived in the test: they were read off the live build
// (the /mcp ddr_blind_hash tool and the bytes of v2_t_0.bin). A refactor that changes any of
// them has changed the protocol, not the code, and must fail here.
const (
	wantKeyHex = "0ba15da2a6bf3fad"
	wantKeyU64 = uint64(838053958831259565)
	wantShard  = byte(0)
	wantDDR    = "DDR-7574B6BAD7362E3B9494"
)

func TestKeyMatchesLiveBuild(t *testing.T) {
	k, err := Key("20-1305023", "75056-1200", "Global Medical Holdings, Inc.")
	if err != nil {
		t.Fatalf("Key: %v", err)
	}
	if got := hex.EncodeToString(k); got != wantKeyHex {
		t.Fatalf("key %s, want %s", got, wantKeyHex)
	}
	if got := KeyU64(k); got != wantKeyU64 {
		t.Fatalf("key u64 %d, want %d", got, wantKeyU64)
	}
	if got := Shard(k); got != wantShard {
		t.Fatalf("shard %d, want %d", got, wantShard)
	}
}

func TestWrongPostalCodeIsADifferentKeyAndMisses(t *testing.T) {
	good, err := Key("201305023", "75056", "GLOBAL MEDICAL")
	if err != nil {
		t.Fatalf("Key good: %v", err)
	}
	bad, err := Key("201305023", "75057", "GLOBAL MEDICAL")
	if err != nil {
		t.Fatalf("Key bad: %v", err)
	}
	if hex.EncodeToString(bad) == hex.EncodeToString(good) {
		t.Fatal("a one-digit postal change produced the same key")
	}
	shard := loadShard(t)
	if _, ok := Lookup(shard, good); !ok {
		t.Fatal("the positive case did not resolve")
	}
	if _, ok := Lookup(shard, bad); ok {
		t.Fatal("the wrong-postal negative case resolved; the index would be broken")
	}
}

func TestEmptyNameIsAnErrorNotAnEmptyComponent(t *testing.T) {
	if _, err := Key("201305023", "75056", "  , . "); err == nil {
		t.Fatal("an empty name was accepted; hashing it would produce a key that matches nothing")
	}
}

func TestLookupFindsTheLiveRecord(t *testing.T) {
	shard := loadShard(t)
	k, err := Key("201305023", "75056", "GLOBAL MEDICAL")
	if err != nil {
		t.Fatalf("Key: %v", err)
	}
	hit, ok := Lookup(shard, k)
	if !ok {
		t.Fatalf("record not found in shard %d", Shard(k))
	}
	if hit.DDR != wantDDR {
		t.Fatalf("ddr %s, want %s", hit.DDR, wantDDR)
	}
	if hit.Agency != 3 || hit.Bracket != 3 {
		t.Fatalf("agency/bracket %d/%d, want 3/3", hit.Agency, hit.Bracket)
	}
}

func TestRecordRoundTrips(t *testing.T) {
	rec, err := Record("7574b6bad7362e3b9494", 3, 3)
	if err != nil {
		t.Fatalf("Record: %v", err)
	}
	if len(rec) != RecordLen {
		t.Fatalf("record length %d, want %d", len(rec), RecordLen)
	}
	buf := make([]byte, RecordLen)
	k, _ := Key("201305023", "75056", "GLOBAL MEDICAL")
	copy(buf, k)
	copy(buf[8:], rec[8:])
	hit, ok := Lookup(buf, k)
	if !ok || hit.DDR != wantDDR {
		t.Fatalf("round trip failed: %v %v", hit, ok)
	}
}

// loadShard reads the shard file named by DDR_V2_SHARD, or skips the test. The file is a
// downloaded copy of the live v2_t_*.bin, so the test stays hermetic in CI while proving the
// layout against the real bytes when the file is present.
func loadShard(t *testing.T) []byte {
	t.Helper()
	p := os.Getenv("DDR_V2_SHARD")
	if p == "" {
		t.Skip("DDR_V2_SHARD not set; skipping the on-disk shard assertion")
	}
	b, err := os.ReadFile(p)
	if err != nil {
		t.Fatalf("read shard: %v", err)
	}
	if len(b)%RecordLen != 0 {
		t.Fatalf("shard length %d is not a multiple of %d", len(b), RecordLen)
	}
	return b
}
