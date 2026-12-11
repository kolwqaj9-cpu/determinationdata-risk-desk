// Command v2probe is the Go side of the cross-language agreement test: it derives the key,
// names the shard, reads the downloaded shard file and prints one JSON row per case.
//
// It lives in the module rather than beside the probe script so that `go run ./cmd/v2probe`
// exercises the package a caller would actually import, with the module's own dependencies.
package main

import (
	"encoding/hex"
	"encoding/json"
	"fmt"
	"os"
	"path/filepath"

	"github.com/kolwqaj9-cpu/determinationdata-risk-desk/blindv2"
)

type row struct {
	Case            string  `json:"case"`
	Input           *input  `json:"input,omitempty"`
	Password        string  `json:"password,omitempty"`
	KeyHex          string  `json:"key_hex,omitempty"`
	KeyU64          uint64  `json:"key_u64,omitempty"`
	Shard           int     `json:"shard"`
	Found           bool    `json:"found"`
	DDR             *string `json:"ddr_id"`
	Agency          *int    `json:"agency_bits"`
	Bracket         *int    `json:"exposure_bracket"`
	Refused         bool    `json:"refused,omitempty"`
	Error           string  `json:"error,omitempty"`
}

type input struct {
	EIN  string `json:"ein"`
	ZIP5 string `json:"zip5"`
	Name string `json:"name2"`
}

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintln(os.Stderr, "usage: v2probe <bins-dir>")
		os.Exit(2)
	}
	bins := os.Args[1]
	cases := []struct {
		name, ein, zip5, nm string
	}{
		{"positive", "201305023", "75056", "GLOBAL MEDICAL"},
		{"negative_zip", "201305023", "75057", "GLOBAL MEDICAL"},
		{"negative_name", "201305023", "75056", ""},
	}

	rows := make([]row, 0, len(cases))
	for _, c := range cases {
		if c.nm == "" {
			_, err := blindv2.Key(c.ein, c.zip5, c.nm)
			r := row{Case: c.name, Found: false}
			if err != nil {
				r.Refused = true
				r.Error = err.Error()
			}
			rows = append(rows, r)
			continue
		}
		k, err := blindv2.Key(c.ein, c.zip5, c.nm)
		if err != nil {
			rows = append(rows, row{Case: c.name, Error: err.Error()})
			continue
		}
		s := blindv2.Shard(k)
		pw, _ := blindv2.Name2(c.nm)
		r := row{
			Case: c.name,
			Input: &input{EIN: c.ein, ZIP5: c.zip5, Name: pw},
			KeyHex: hex.EncodeToString(k),
			KeyU64: blindv2.KeyU64(k),
			Shard:  int(s),
		}
		file := filepath.Join(bins, fmt.Sprintf("v2_t_%x.bin", s))
		buf, err := os.ReadFile(file)
		if err == nil {
			if hit, ok := blindv2.Lookup(buf, k); ok {
				ddr, ag, br := hit.DDR, int(hit.Agency), int(hit.Bracket)
				r.Found, r.DDR, r.Agency, r.Bracket = true, &ddr, &ag, &br
			}
		}
		rows = append(rows, r)
	}

	b, err := json.Marshal(rows)
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
	os.Stdout.Write(b)
}
