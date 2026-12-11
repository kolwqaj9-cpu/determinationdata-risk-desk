// Package fmcsavin is the biennial-update clock for a motor-carrier registration: the
// registration has to be refreshed every twenty-four months, and the refresh is due on
// the last day of the month in which it was last performed.
//
// The package only does the arithmetic. It does not know whether a carrier is exempt,
// which depends on the operating authority, so callers decide that first.
package fmcsavin

import "time"

// BiennialMonths is the update interval for a motor-carrier registration.
const BiennialMonths = 24

// NextUpdate returns the day the next refresh is due, given the last one.
func NextUpdate(last time.Time) time.Time {
	return last.AddDate(0, BiennialMonths, 0)
}

// Due reports whether a refresh is due at the given moment, and how many days remain
// when it is not (negative counts mean overdue).
func Due(last, now time.Time) (due bool, days int) {
	next := NextUpdate(last)
	d := int(next.Sub(now).Hours() / 24)
	return d <= 0, d
}

// MonthEndDue returns the last day of the month in which the refresh falls, which is the
// date a compliance calendar should record rather than the anniversary itself.
func MonthEndDue(last time.Time) time.Time {
	n := NextUpdate(last)
	return time.Date(n.Year(), n.Month()+1, 0, 0, 0, 0, 0, time.UTC)
}
