// Package soc2vanta scores a trust-services control set.
//
// The five categories are fixed; what varies is which controls a given engagement scopes
// in. The package computes coverage so a gap in a vendor's report is visible as a
// number rather than as a footnote nobody reads.
package soc2vanta

import "errors"

// Categories are the trust-services criteria in the published order.
var Categories = []string{
	"Security",
	"Availability",
	"Processing integrity",
	"Confidentiality",
	"Privacy",
}

// ErrLength is returned when the state slice does not match the category count.
var ErrLength = errors.New("soc2vanta: need one state per trust-services category")

// Result is the outcome of scoring one control set.
type Result struct {
	Passed int
	Failed int
	NA     int
	Ratio  float64 // passed / (passed + failed), zero when nothing was scored
}

// Evaluate scores states in category order. Each state is one of "pass", "fail" or
// "na"; anything else is counted as not applicable rather than silently as a pass,
// because a typo should never improve a score.
func Evaluate(states []string) (Result, error) {
	if len(states) != len(Categories) {
		return Result{}, ErrLength
	}
	var r Result
	for _, s := range states {
		switch s {
		case "pass":
			r.Passed++
		case "fail":
			r.Failed++
		default:
			r.NA++
		}
	}
	if scored := r.Passed + r.Failed; scored > 0 {
		r.Ratio = float64(r.Passed) / float64(scored)
	}
	return r, nil
}

// Scoped reports whether a category was in scope for the engagement.
func Scoped(state string) bool {
	return state == "pass" || state == "fail"
}
