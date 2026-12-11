// Package txtax171 is the annual-report calendar for the Texas franchise tax: the report
// is due on the fifteenth of May, and a filing after that date is late regardless of
// whether any tax is owed.
//
// The package returns dates, not liability. Nothing here computes a tax.
package txtax171

import "time"

const (
	// ReportMonth is the month the annual report falls due.
	ReportMonth = time.May
	// ReportDay is the day of the month the annual report falls due.
	ReportDay = 15
)

// Due returns the annual-report date for a reporting year.
func Due(year int) time.Time {
	return time.Date(year, ReportMonth, ReportDay, 0, 0, 0, 0, time.UTC)
}

// Late reports whether a filing made at the given moment is past the deadline, and by
// how many days.
func Late(year int, filed time.Time) (bool, int) {
	d := int(filed.Sub(Due(year)).Hours() / 24)
	if d <= 0 {
		return false, 0
	}
	return true, d
}
