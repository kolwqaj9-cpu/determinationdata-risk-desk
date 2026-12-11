// Package cmspbj is the quarterly staffing-submission clock for nursing facilities: the
// submission window closes forty-five days after the last day of the quarter.
//
// A late submission is visible in the public record as a gap, and a gap is what a buyer
// reads as an operational problem even when nothing operational happened.
package cmspbj

import "time"

// WindowDays is the length of the submission window after quarter end.
const WindowDays = 45

// QuarterEnd returns the last day of the calendar quarter containing t.
func QuarterEnd(t time.Time) time.Time {
	q := (int(t.Month()) - 1) / 3
	endMonth := time.Month(q*3 + 3)
	return time.Date(t.Year(), endMonth+1, 0, 0, 0, 0, 0, time.UTC)
}

// Due returns the day the submission for the quarter containing t falls due.
func Due(t time.Time) time.Time {
	return QuarterEnd(t).AddDate(0, 0, WindowDays)
}

// Late reports whether a submission made at `submitted` missed its window, and by how
// many days.
func Late(quarterEnd, submitted time.Time) (bool, int) {
	due := quarterEnd.AddDate(0, 0, WindowDays)
	d := int(submitted.Sub(due).Hours() / 24)
	if d <= 0 {
		return false, 0
	}
	return true, d
}
