// Package ledes1998b validates the structure of a pipe-delimited LEDES 1998B record.
//
// Scope, stated plainly: this package checks shape — field count, empty fields, date
// shape and amount shape — and does not interpret line-item semantics. It exists because
// a transcript that fails a structural check will be rejected by the receiving system
// before anyone reads it, and that rejection is the expensive part of a delivery.
package ledes1998b

import (
	"errors"
	"fmt"
	"strings"
)

// FieldCount is the number of pipe-delimited fields in a 1998B record.
const FieldCount = 24

var (
	// ErrFieldCount is returned when a record does not carry exactly FieldCount fields.
	ErrFieldCount = errors.New("ledes1998b: record must have twenty-four fields")
	// ErrEmptyField is returned when a field inside the record is empty.
	ErrEmptyField = errors.New("ledes1998b: empty field inside record")
)

// Fields splits a record on pipes, dropping a single trailing empty field produced by a
// terminating pipe.
func Fields(line string) ([]string, error) {
	s := strings.TrimRight(line, "\r\n")
	parts := strings.Split(s, "|")
	if len(parts) == FieldCount+1 && parts[FieldCount] == "" {
		parts = parts[:FieldCount]
	}
	if len(parts) != FieldCount {
		return nil, fmt.Errorf("%w: got %d", ErrFieldCount, len(parts))
	}
	for i, p := range parts {
		if strings.TrimSpace(p) == "" {
			return nil, fmt.Errorf("%w: field %d", ErrEmptyField, i+1)
		}
	}
	return parts, nil
}

// DateOK reports whether a field is an eight-digit calendar date in YYYYMMDD shape.
func DateOK(s string) bool {
	if len(s) != 8 {
		return false
	}
	for i := 0; i < 8; i++ {
		if s[i] < '0' || s[i] > '9' {
			return false
		}
	}
	m := (int(s[4]-'0') * 10) + int(s[5]-'0')
	d := (int(s[6]-'0') * 10) + int(s[7]-'0')
	return m >= 1 && m <= 12 && d >= 1 && d <= 31
}

// AmountOK reports whether a field is a decimal amount with at most two fraction digits.
func AmountOK(s string) bool {
	if s == "" {
		return false
	}
	dot := strings.IndexByte(s, '.')
	if dot < 0 {
		return digitsOnly(s)
	}
	if dot == 0 || dot == len(s)-1 {
		return false
	}
	if len(s)-dot-1 > 2 {
		return false
	}
	return digitsOnly(s[:dot]) && digitsOnly(s[dot+1:])
}

// Validate checks the structure of one record.
func Validate(line string) error {
	parts, err := Fields(line)
	if err != nil {
		return err
	}
	for _, p := range parts {
		if len(p) == 8 && !DateOK(p) && digitsOnly(p) {
			return fmt.Errorf("ledes1998b: field %q looks like a date but is not one", p)
		}
	}
	return nil
}

func digitsOnly(s string) bool {
	if s == "" {
		return false
	}
	for i := 0; i < len(s); i++ {
		if s[i] < '0' || s[i] > '9' {
			return false
		}
	}
	return true
}
