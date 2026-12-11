// Package cabpc7031 validates California contractor licence identifiers and
// classifications.
//
// Only structure is validated here. Whether a licence is active, bonded and in good
// standing is a live lookup, and a library that pretended otherwise would be handing out
// false reassurance. What this package does answer is whether a number and a
// classification are even well formed, which catches the transcription errors that
// populate most vendor masters.
package cabpc7031

import (
	"errors"
	"strings"
)

// ErrBadNumber is returned when a licence number is not six to nine digits.
var ErrBadNumber = errors.New("cabpc7031: licence number must be six to nine digits")

// Classes is the published set of contractor classifications.
var Classes = []string{
	"A", "B",
	"C-2", "C-4", "C-6", "C-8", "C-10", "C-16", "C-20", "C-21", "C-22",
	"C-27", "C-28", "C-31", "C-32", "C-33", "C-34", "C-35", "C-36", "C-38",
	"C-39", "C-42", "C-43", "C-45", "C-46", "C-47", "C-49", "C-50", "C-51",
	"C-53", "C-54", "C-55", "C-57", "C-60", "C-61",
}

// Normalise strips separators and returns the digits of a licence number.
func Normalise(s string) string {
	out := make([]byte, 0, len(s))
	for i := 0; i < len(s); i++ {
		if c := s[i]; c >= '0' && c <= '9' {
			out = append(out, c)
		}
	}
	return string(out)
}

// ValidNumber reports whether a licence number is structurally plausible.
func ValidNumber(s string) bool {
	d := Normalise(s)
	return len(d) >= 6 && len(d) <= 9
}

// Check returns nil when the number is well formed, ErrBadNumber otherwise.
func Check(s string) error {
	if !ValidNumber(s) {
		return ErrBadNumber
	}
	return nil
}

// KnownClass reports whether a classification is one of the published ones.
func KnownClass(s string) bool {
	c := strings.ToUpper(strings.TrimSpace(s))
	for _, k := range Classes {
		if k == c {
			return true
		}
	}
	return false
}

// General reports whether a classification is a general one, which covers work across
// trades rather than a single specialty.
func General(s string) bool {
	c := strings.ToUpper(strings.TrimSpace(s))
	return c == "A" || c == "B"
}
