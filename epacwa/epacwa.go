// Package epacwa does the inflation adjustment on a Clean Water Act statutory maximum
// and nothing else.
//
// The statutory figures in the Act are written in 1990 dollars; the operative maximum
// each year is the statutory figure scaled by the ratio of the current CPI-U to the
// 1990 CPI-U, rounded to the nearest dollar. This package deliberately does not carry a
// table of published maxima, because that table is republished every year and a stale
// copy of it inside a library is worse than no copy at all: callers pass the two index
// values they took from the current notice.
package epacwa

import "math"

// BaseMaximum is the per-violation statutory maximum in 1990 dollars.
const BaseMaximum int64 = 25000

// PerDayMaximum is the per-day statutory maximum in 1990 dollars.
const PerDayMaximum int64 = 25000

// Adjusted scales a statutory figure by the CPI-U ratio and rounds half away from zero.
func Adjusted(base int64, cpiBase, cpiNow float64) int64 {
	if base <= 0 || cpiBase <= 0 || cpiNow <= 0 {
		return 0
	}
	return RoundToDollar(float64(base) * cpiNow / cpiBase)
}

// RoundToDollar rounds half away from zero.
func RoundToDollar(x float64) int64 {
	return int64(math.Round(x))
}

// BelowMaximum reports whether a proposed penalty is inside the adjusted ceiling. It is
// the check an assessment letter actually needs.
func BelowMaximum(proposed int64, cpiBase, cpiNow float64) bool {
	return proposed <= Adjusted(BaseMaximum, cpiBase, cpiNow)
}
